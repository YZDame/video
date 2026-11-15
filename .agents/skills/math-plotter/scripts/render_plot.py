#!/usr/bin/env python3
"""Zero-MCP Matplotlib render runner.

Distilled from ManimCat's matplotlib-executor.ts:
  - Uses an isolated MPLCONFIGDIR inside the workspace/output cache.
  - Executes the target Python plotting script in --output-dir.
  - Captures ALL open Matplotlib figures (`plt.get_fignums()`) or falls back to
    user-saved files matching the target format in --output-dir.
  - Supports png, pdf (vector for LaTeX), and svg without dumping base64 bloat.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import traceback
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Execute a Matplotlib script and save figures cleanly.")
    parser.add_argument("script", type=Path, help="Path to the Python plotting script")
    parser.add_argument("--output-dir", "-o", type=Path, default=None, help="Directory for output figures")
    parser.add_argument("--format", "-f", choices=("png", "pdf", "svg"), default="png")
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument("--transparent", action="store_true", help="Save figures with transparent background")
    parser.add_argument("--prefix", default="plot", help="Output filename prefix when saving open figures")
    args = parser.parse_args(argv)

    script_path = args.script.resolve()
    if not script_path.is_file():
        print(json.dumps({"success": False, "error": f"Script not found: {script_path}"}), file=sys.stderr)
        return 1

    output_dir = (args.output_dir or (script_path.parent / "renders")).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    mpl_config_dir = (output_dir / ".mplconfig").resolve()
    mpl_config_dir.mkdir(parents=True, exist_ok=True)
    os.environ["MPLCONFIGDIR"] = str(mpl_config_dir)

    try:
        import matplotlib
    except Exception:
        alt = Path("/opt/anaconda3/bin/python")
        if alt.exists() and Path(sys.executable).resolve() != alt.resolve():
            os.execv(str(alt), [str(alt), str(Path(__file__).resolve()), *sys.argv[1:]])
        raise
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.close("all")
    old_cwd = Path.cwd()
    os.chdir(output_dir)
    if str(script_path.parent) not in sys.path:
        sys.path.insert(0, str(script_path.parent))

    namespace = {
        "plt": plt,
        "__name__": "__main__",
        "__file__": str(script_path),
    }

    before_files = {p.name: p.stat().st_mtime_ns for p in output_dir.iterdir() if p.is_file()}

    try:
        source = script_path.read_text(encoding="utf-8")
        exec(compile(source, str(script_path), "exec"), namespace)
    except Exception:
        os.chdir(old_cwd)
        print(traceback.format_exc(), file=sys.stderr)
        return 1

    outputs: list[str] = []
    fig_nums = plt.get_fignums()
    if fig_nums:
        for idx, num in enumerate(fig_nums, start=1):
            fig = plt.figure(num)
            stem = args.prefix if len(fig_nums) == 1 else f"{args.prefix}_{idx}"
            out_path = output_dir / f"{stem}.{args.format}"
            fig.savefig(
                out_path,
                format=args.format,
                dpi=args.dpi,
                bbox_inches="tight",
                transparent=args.transparent,
            )
            outputs.append(str(out_path))
        plt.close("all")
    else:
        ext = f".{args.format.lower()}"
        created_or_updated = [
            p for p in sorted(output_dir.iterdir())
            if p.is_file()
            and p.suffix.lower() == ext
            and (p.name not in before_files or p.stat().st_mtime_ns > before_files[p.name])
        ]
        outputs = [str(p) for p in created_or_updated]

    os.chdir(old_cwd)

    if not outputs:
        print(
            json.dumps(
                {
                    "success": False,
                    "error": f"No Matplotlib figures or .{args.format} files produced in {output_dir}",
                },
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        return 1

    print(
        json.dumps(
            {
                "success": True,
                "format": args.format,
                "dpi": args.dpi,
                "outputDir": str(output_dir),
                "outputs": outputs,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
