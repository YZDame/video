#!/usr/bin/env python3
"""Zero-dependency ManimGX / ManimCE / Matplotlib API catalog lookup with MRO resolution.

Distilled from ManimCat's BaselineResolver (src/knowledge/api-rag/baseline-resolver.ts).
Supports:
  - Exact symbol and alias verification (FOUND / NOT_FOUND / AMBIGUOUS)
  - MRO (Method Resolution Order) inheritance lookup for Class.method (e.g. Axes.c2p)
  - Bare method suggestions when queried without owner class (e.g. set_color)
  - Keyword search with per-owner diversity capping (max 2 hits per owner class)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
DATA_DIRS = [
    SKILL_ROOT / "data",
    SKILL_ROOT.parent / "math-plotter" / "data",
]

VARIANTS_PER_OWNER = 2


def _find_data_file(filename: str) -> Path:
    for d in DATA_DIRS:
        p = d / filename
        if p.exists():
            return p
    raise FileNotFoundError(f"Cannot locate catalog data file {filename} in {DATA_DIRS}")


def _normalize(ref: str) -> str:
    return re.sub(r"\(.*$", "", ref.strip()).strip().lower()


class BaselineResolver:
    def __init__(self, catalog: dict[str, Any]) -> None:
        self.catalog = catalog
        self.package_name: str = catalog.get("packageName", "manimgx")
        self.symbols: dict[str, dict[str, Any]] = catalog.get("symbols", {})
        self.alias_index: dict[str, str] = catalog.get("aliasIndex", {})

        self.exact_index: dict[str, str] = {}
        self.path_index: dict[str, list[str]] = {}
        self.short_name_index: dict[str, list[str]] = {}
        self.member_key_index: dict[str, dict[str, str]] = {}
        self.member_name_index: dict[str, list[str]] = {}

        self._build_indices()

    def _is_module(self, canonical: str) -> bool:
        return self.symbols.get(canonical, {}).get("kind") == "module"

    def _rank_level(self, canonical: str) -> str:
        mod_rank = "1" if self._is_module(canonical) else "0"
        return f"{mod_rank}:{len(canonical.split('.')):03d}"

    def _pick_order(self, canonical: str) -> str:
        return f"{self._rank_level(canonical)}:{canonical}"

    def _index_path(self, key: str, canonical: str) -> None:
        norm = _normalize(key)
        if not norm:
            return
        bucket = self.path_index.setdefault(norm, [])
        if canonical not in bucket:
            bucket.append(canonical)
            bucket.sort(key=self._pick_order)

    def _build_indices(self) -> None:
        for alias, canonical in self.alias_index.items():
            self._index_path(alias, canonical)

        for canonical, symbol in self.symbols.items():
            self.exact_index[canonical] = canonical
            self._index_path(canonical, canonical)
            for alias in symbol.get("aliases", []):
                self.exact_index[alias] = canonical
                self._index_path(alias, canonical)

            short = _normalize(symbol.get("name", ""))
            if short:
                bucket = self.short_name_index.setdefault(short, [])
                if canonical not in bucket:
                    bucket.append(canonical)
                    bucket.sort(key=self._pick_order)

            members = symbol.get("members") or {}
            if members:
                by_lower: dict[str, str] = {}
                for member_name in members:
                    lower = _normalize(member_name)
                    by_lower.setdefault(lower, member_name)
                    self.member_name_index.setdefault(lower, []).append(f"{canonical}.{member_name}")
                self.member_key_index[canonical] = by_lower

    def _match_of(self, candidates: list[str]) -> tuple[str, list[str]] | None:
        unique = sorted(set(candidates), key=self._pick_order)
        if not unique:
            return None
        top = unique[0]
        level = self._rank_level(top)
        tied = [c for c in unique if self._rank_level(c) == level]
        return top, tied

    def _symbol_match(self, ref: str) -> tuple[str, list[str]] | None:
        trimmed = ref.strip()
        clean = _normalize(trimmed)
        if not clean:
            return None
        exact = self.exact_index.get(trimmed) or self.exact_index.get(re.sub(r"\(.*$", "", trimmed).strip())
        if exact:
            return exact, [exact]

        pkg_prefix = f"{self.package_name}."
        candidates = (
            self.path_index.get(pkg_prefix + clean, [])
            + self.path_index.get(clean, [])
            + self.short_name_index.get(clean, [])
        )
        return self._match_of(candidates)

    def _symbol_for(self, ref: str) -> dict[str, Any] | None:
        m = self._symbol_match(ref)
        return self.symbols.get(m[0]) if m else None

    def _class_for(self, ref: str) -> dict[str, Any] | None:
        clean = _normalize(ref)
        candidates = self.path_index.get(clean, []) + self.short_name_index.get(clean, [])
        for canonical in candidates:
            sym = self.symbols.get(canonical)
            if sym and sym.get("kind") == "class":
                return sym
        sym = self._symbol_for(ref)
        return sym if sym and sym.get("kind") == "class" else None

    def _member_named(self, owner: dict[str, Any], member_name: str) -> tuple[str, dict[str, Any]] | None:
        members = owner.get("members") or {}
        if member_name in members:
            return member_name, members[member_name]
        actual = self.member_key_index.get(owner["path"], {}).get(_normalize(member_name))
        if actual and actual in members:
            return actual, members[actual]
        return None

    def _member_for(self, ref: str) -> tuple[dict[str, Any], str, dict[str, Any]] | None:
        parts = _normalize(ref).split(".")
        for split in range(len(parts) - 1, 0, -1):
            owner = self._class_for(".".join(parts[:split]))
            if not owner:
                continue
            member_name = ".".join(parts[split:])
            own = self._member_named(owner, member_name)
            if own:
                return owner, own[0], own[1]
            for mro_path in owner.get("mro", [])[1:]:
                resolved_path = (self.path_index.get(_normalize(mro_path)) or [mro_path])[0]
                inherited_cls = self.symbols.get(resolved_path)
                if not inherited_cls:
                    continue
                inh = self._member_named(inherited_cls, member_name)
                if inh:
                    return owner, inh[0], inh[1]
        return None

    def _suggest_members(self, ref: str) -> list[str]:
        clean = _normalize(ref)
        if not clean or "." in clean:
            return []
        paths = self.member_name_index.get(clean, [])
        return sorted(set(paths), key=self._pick_order)[:5]

    def resolve(self, ref: str) -> dict[str, Any] | None:
        sym = self._symbol_for(ref)
        if sym:
            out: dict[str, Any] = {"path": sym["path"], "kind": sym.get("kind", "symbol")}
            if sym.get("signature"):
                out["signature"] = sym["signature"]
            if sym.get("doc"):
                out["doc"] = sym["doc"]
            if sym.get("members"):
                out["memberCount"] = len(sym["members"])
            return out

        mem = self._member_for(ref)
        if not mem:
            return None
        owner, member_name, member = mem
        out = {
            "path": f"{owner['path']}.{member_name}",
            "kind": member.get("kind", "method"),
            "declaredOn": member.get("owner") or owner["path"],
        }
        if member.get("signature"):
            out["signature"] = member["signature"]
        if member.get("doc"):
            out["doc"] = member["doc"]
        return out

    def verify(self, ref: str) -> dict[str, Any]:
        requested = ref.strip()
        match = self._symbol_match(requested)
        if match and len(match[1]) > 1:
            return {"requested": requested, "verdict": "AMBIGUOUS", "candidates": match[1][:8]}

        resolved = self.resolve(requested)
        if not resolved:
            suggestions = self._suggest_members(requested)
            res: dict[str, Any] = {"requested": requested, "verdict": "NOT_FOUND"}
            if suggestions:
                res["suggestions"] = suggestions
            return res

        entry: dict[str, Any] = {
            "requested": requested,
            "verdict": "FOUND",
            "canonicalSymbol": resolved["path"],
            "kind": resolved["kind"],
        }
        if "declaredOn" in resolved:
            entry["declaredOn"] = resolved["declaredOn"]
        if "signature" in resolved:
            entry["signature"] = resolved["signature"]
        if "doc" in resolved:
            entry["doc"] = resolved["doc"][:320]
        return entry


def search_catalog(
    resolver: BaselineResolver,
    search_index: dict[str, str],
    query: str,
    limit: int = 10,
) -> list[dict[str, Any]]:
    terms = [t for t in re.split(r"\s+", query.lower().strip()) if t]
    if not terms:
        return []

    scored: list[tuple[int, str, str]] = []
    for sym_path, desc in search_index.items():
        lower_sym = sym_path.lower()
        lower_desc = desc.lower()
        short = lower_sym.rsplit(".", 1)[-1]
        score = 0
        for term in terms:
            if short == term:
                score += 12
            elif term in short:
                score += 6
            elif term in lower_sym:
                score += 4
            if term in lower_desc:
                score += 2
        if score > 0:
            scored.append((score, sym_path, desc))

    scored.sort(key=lambda item: (-item[0], len(item[1]), item[1]))

    results: list[dict[str, Any]] = []
    owner_counts: dict[str, int] = {}
    for _, sym_path, desc in scored:
        parts = sym_path.split(".")
        owner_key = ".".join(parts[:-1]) if len(parts) > 2 else sym_path
        if owner_counts.get(owner_key, 0) >= VARIANTS_PER_OWNER:
            continue
        owner_counts[owner_key] = owner_counts.get(owner_key, 0) + 1
        resolved = resolver.resolve(sym_path)
        item: dict[str, Any] = {"symbol": sym_path, "description": desc}
        if resolved and "signature" in resolved:
            item["signature"] = resolved["signature"]
        if resolved and "declaredOn" in resolved:
            item["declaredOn"] = resolved["declaredOn"]
        results.append(item)
        if len(results) >= limit:
            break
    return results


def load_engine(engine: str) -> tuple[BaselineResolver, dict[str, str]]:
    prefix = {"gx": "gx", "ce": "ce", "matplotlib": "mpl", "mpl": "mpl"}[engine]
    baseline = json.loads(_find_data_file(f"{prefix}_baseline.json").read_text(encoding="utf-8"))
    search_idx = json.loads(_find_data_file(f"{prefix}_search.json").read_text(encoding="utf-8"))
    return BaselineResolver(baseline), search_idx


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Search and verify ManimGX / ManimCE / Matplotlib APIs")
    parser.add_argument("positional", nargs="*", help="Optional query or symbol if flags are omitted")
    parser.add_argument("--engine", choices=("gx", "ce", "matplotlib", "mpl"), default="gx")
    parser.add_argument("--query", "-q", help="Keyword query (e.g. 'tangent line axes')")
    parser.add_argument("--symbol", "-s", action="append", default=[], help="Exact symbol or Class.method to verify")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--json", action="store_true", help="Print raw JSON output")
    args = parser.parse_args(argv)

    symbols = list(args.symbol)
    query = args.query or ""

    if args.positional:
        if not symbols and not query:
            for token in args.positional:
                if "." in token or token[:1].isupper():
                    symbols.append(token)
            query = " ".join(args.positional)
        elif not query:
            query = " ".join(args.positional)

    resolver, search_idx = load_engine(args.engine)
    out: dict[str, Any] = {
        "engine": args.engine,
        "package": resolver.package_name,
    }
    if symbols:
        out["symbols"] = [resolver.verify(sym) for sym in symbols]
    if query.strip():
        out["recommendations"] = search_catalog(resolver, search_idx, query, limit=args.limit)

    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    print(f"[{out['engine']} -> {out['package']}]")
    for entry in out.get("symbols", []):
        verdict = entry["verdict"]
        if verdict == "FOUND":
            sig = entry.get("signature", "")
            decl = f" (declared on {entry['declaredOn']})" if entry.get("declaredOn") else ""
            print(f"  FOUND: {entry['canonicalSymbol']}{sig}{decl}")
            if entry.get("doc"):
                first_line = entry["doc"].strip().splitlines()[0]
                print(f"         {first_line}")
        elif verdict == "AMBIGUOUS":
            print(f"  AMBIGUOUS: {entry['requested']} -> candidates: {', '.join(entry['candidates'])}")
        else:
            sugg = entry.get("suggestions")
            extra = f" -> did you mean: {', '.join(sugg)}" if sugg else ""
            print(f"  NOT_FOUND: {entry['requested']}{extra}")

    recs = out.get("recommendations", [])
    if recs:
        print("  Recommendations:")
        for rec in recs:
            sig = rec.get("signature", "")
            print(f"    - {rec['symbol']}{sig}: {rec['description']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
