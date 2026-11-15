"""本项目的 Manim 场景。script.md 里 “@manim Example” 会渲染下面的 Example。

单独预览（不经过配音时间轴，用假时间）：
    cd ~/Documents/video && source .venv/bin/activate
    PYTHONPATH=manim_scenes manimgx preview projects/项目名/scenes.py Example
"""
from studio_style import *


class Example(TimedScene):
    def construct(self) -> None:
        axes = m.Axes(x_range=[-1, 3, 1], y_range=[-1.5, 3, 1], x_length=6, y_length=4.5,
                      axis_config={"color": DIM}).move_to([-2.6, 0.3, 0])
        curve = axes.plot(lambda x: (x - 1) ** 2 - 1, x_range=[-0.7, 2.7], color=CORAL, stroke_width=6)
        f1 = M(r"y = x^2 - 2x", size=60).move_to([3.4, 1.3, 0])
        f2 = M(r"y = (x-1)^2 - 1", size=60).move_to([3.4, 1.3, 0])
        vertex = m.Dot(axes.c2p(1, -1), color=TERRA, radius=0.11)
        label = M(r"(1,\,-1)", size=44, color=TERRA).next_to(vertex, m.DOWN + m.RIGHT, buff=0.15)

        # 第 0 句：画坐标轴和曲线，同时写出原式
        self.play_line(0, m.Create(axes), m.Create(curve), m.Write(f1), frac=0.6)
        self.play_until(self.line(0).end, m.TransformMatchingTex(f1, f2))
        # 第 1 句：标出顶点
        self.play_line(1, m.GrowFromCenter(vertex), m.Write(label), frac=0.6)
        self.play(m.Indicate(vertex, color=TERRA), run_time=0.8)
        self.finish()   # 补齐到这段配音的长度
