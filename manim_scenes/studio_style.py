"""Manim 场景的统一风格 + 和配音对时的工具。场景文件开头写：

    from studio_style import *

就会得到：m（ManimGX，或者设置 STUDIO_ENGINE=ce 时的 ManimCE）、np、暖色调色板、
奶油色背景、默认中文字体，以及 TimedScene（按配音时间安排动画）。

画面约定（和 Remotion 合成对齐）：
  * 背景 BG = #F5F0E8，和 Remotion 的底色完全一样，片段放进去看不出边界；
  * 底部留给字幕：主要内容放在 y > SAFE_BOTTOM（约 -2.6）以上；
  * 每段动画的时长由配音决定，场景最后调用 self.finish() 补齐到配音长度。
"""
from __future__ import annotations

import json
import os
from types import SimpleNamespace

import numpy as np

ENGINE = os.environ.get("STUDIO_ENGINE", "gx")
if ENGINE == "ce":
    import manim as m  # ManimCE 兜底（Anaconda 里的 0.19.1）
else:
    import manimgx as m

THEME = os.environ.get("STUDIO_THEME", "light")

if THEME == "dark":
    # ---------- Flexoki Dark 配色（数学可视化深底主题） ----------
    BG = "#100F0F"      # 暖黑底色（和 Remotion dark 主题一致）
    PAPER = "#1C1B1A"   # 深炭纸色
    INK = "#CECDC3"     # 主文字（暖灰白）
    INK2 = "#878580"    # 次要文字
    DIM = "#575653"     # 辅助线、坐标轴
    SAND = "#282726"    # 深卡片填充
    CORAL = "#D14D41"   # 支割线 / 橙红强调
    TERRA = "#F28D35"   # 明亮橙色
    TEAL = "#3AA99F"    # 青绿色
    SAGE = "#879A39"    # 橄榄绿
    BERRY = "#D14D41"   # 警示红
    GOLD = "#D0A215"    # 黄色（原始角 α）
else:
    # ---------- 暖色调色板（Anthropic / Claude 风格，浅底暖色） ----------
    BG = "#F5F0E8"      # 奶油底色（和 Remotion 一致）
    PAPER = "#FAF9F5"   # 更亮的纸色，适合卡片/格子底
    INK = "#141413"     # 正文
    INK2 = "#3D3A33"    # 次要文字
    DIM = "#8A8478"     # 辅助线、坐标轴
    SAND = "#E3DACC"    # 浅沙色填充
    CORAL = "#D97757"   # 主强调色（珊瑚）
    TERRA = "#C15F3C"   # 深一点的赤陶
    TEAL = "#3F7F92"    # 冷色对比（少量用）
    SAGE = "#5E7D4E"    # 绿色（正确/通过）
    BERRY = "#B4453A"   # 红色（错误/警示）
    GOLD = "#C8963E"    # 金棕（不要用亮黄）

PALETTE = [CORAL, TEAL, SAGE, GOLD, BERRY, TERRA]

# 中文字体：GX 自带 Noto Sans CJK；CE 在 Mac 上用系统的苹方
FONT = "Noto Sans CJK SC" if ENGINE == "gx" else os.environ.get("CE_FONT", "PingFang SC")
SAFE_BOTTOM = -2.6   # 这条线以下留给 Remotion 字幕

m.config.background_color = BG
m.config.frame_rate = 30
m.config.pixel_width, m.config.pixel_height = 1920, 1080

m.Text.set_default(color=INK, font=FONT)
m.MathTex.set_default(color=INK)
m.Tex.set_default(color=INK)


def T(text: str, size: float = 40, color: str = INK, **kw):
    """中文文字。"""
    return m.Text(text, font=FONT, font_size=size, color=color, **kw)


def M(*tex: str, size: float = 56, color: str = INK, **kw):
    """公式（LaTeX 写法；GX 内部转 Typst，不用装 LaTeX）。"""
    return m.MathTex(*tex, font_size=size, color=color, **kw)


class _TimedMixin:
    """按配音时间轴安排动画的通用逻辑。

    self.lines        这个片段里的每一句口播：.text .start .end（秒，相对片段开头）
    self.line(i)      第 i 句（从 0 开始）
    self.section(id)  某一段：.start .end
    self.clip_len     片段总长（= 配音长度 + 段间停顿）
    self.wait_until(t)               等到第 t 秒
    self.play_until(t, *anims)       动画刚好在第 t 秒结束
    self.play_line(i, *anims, frac)  在第 i 句说话期间播放（默认占这句话的 0.9）
    self.finish()                    补齐到片段总长（场景最后一定要调用）

    不经过 ./studio 单独预览时（manimgx preview scenes.py X），用 PREVIEW 里的假时间。
    """

    PREVIEW = {"duration": 10.0, "lines": [{"text": "", "start": 3.0 * i, "end": 3.0 * i + 2.5} for i in range(6)],
               "sections": []}

    def _timing(self) -> dict:
        if not hasattr(self, "_t"):
            p = os.environ.get("STUDIO_TIMING")
            self._t = json.load(open(p, encoding="utf-8")) if p and os.path.exists(p) else self.PREVIEW
        return self._t

    @property
    def clip_len(self) -> float:
        return float(self._timing()["duration"])

    @property
    def lines(self) -> list:
        return [SimpleNamespace(**l) for l in self._timing()["lines"]]

    def line(self, i: int):
        ls = self.lines
        if i < 0 or i >= len(ls):
            raise IndexError(f"片段只有 {len(ls)} 句口播（有效下标 0..{len(ls) - 1}），但请求了 self.line({i})")
        return ls[i]

    def section(self, sid: str):
        for s in self._timing()["sections"]:
            if s["id"] == sid:
                return SimpleNamespace(**s)
        raise KeyError(f"片段里没有段落 {sid}")

    def now(self) -> float:
        if ENGINE == "ce":
            return float(self.renderer.time)
        return float(self.time)

    def wait_until(self, t: float) -> None:
        dt = t - self.now()
        if dt > 1 / 30:
            self.wait(dt)

    def play_until(self, t: float, *anims, min_time: float = 0.3, **kw) -> None:
        self.play(*anims, run_time=max(min_time, t - self.now()), **kw)

    def play_line(self, i: int, *anims, frac: float = 0.9, lag: float = 0.0, max_dur: float | None = None, **kw) -> None:
        ln = self.line(i)
        self.wait_until(ln.start + lag)
        dur = max(0.3, (ln.end - ln.start) * frac - lag)
        if max_dur is not None:
            dur = min(dur, max_dur)
        self.play(*anims, run_time=dur, **kw)

    def _safe_bottom_targets(self):
        return getattr(self, "mobjects", [])

    def _check_safe_bottom(self) -> None:
        for mob in self._safe_bottom_targets():
            try:
                w = float(getattr(mob, "width", 0.0) or 0.0)
                h = float(getattr(mob, "height", 0.0) or 0.0)
                if w <= 0.0 and h <= 0.0:
                    continue
                bottom_y = float(mob.get_bottom()[1])
                if bottom_y < SAFE_BOTTOM - 0.15:
                    print(f"⚠ [SAFE_BOTTOM] 物体 {mob} 底部 y={bottom_y:.2f} 低于字幕安全线 {SAFE_BOTTOM}，可能与字幕重叠")
            except Exception:
                pass

    def finish(self) -> None:
        self._check_safe_bottom()
        self.wait_until(self.clip_len - 1 / 30)
        dt = self.clip_len - self.now()
        if dt > 1e-3:
            self.wait(dt)


class TimedScene(_TimedMixin, m.Scene):
    """按配音时间轴安排动画的 2D 场景。"""


class TimedThreeDScene(_TimedMixin, m.ThreeDScene):
    """按配音时间轴安排动画的 3D 场景。"""

    def _safe_bottom_targets(self):
        return list(getattr(self.camera, "fixed_in_frame_mobjects", []) or [])
