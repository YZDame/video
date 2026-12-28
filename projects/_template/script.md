---
title: 视频标题（会显示在 Remotion Studio 里）
voice: minimax        # minimax = MiniMax 温润男声（需要环境变量 MINIMAX_API_KEY）；edge = 免费的 edge-tts 晓晓
speed: 1.03           # 语速
bgm: auto             # auto = 自动合成柔和背景音乐；none = 不要；或写 assets/ 里的文件名，如 bgm: mybgm.mp3
caption: karaoke      # karaoke = 逐字点亮；plain = 整句；none = 不要字幕
# 其他可选：gap: 0.6（段间停顿秒数） lufs: -15（成片响度） engine: gx（或 ce）
---

# 写稿规则（# 开头的一级标题和 > 开头的行都只是备注，不会被读出来）
#
# 1. 每个 “## 段落id 段落标题” 开始一段。id 只用字母数字，例如 s1、s2、card。
# 2. 段落里的每一行是一句口播，也是一条字幕。
# 3. 读法和屏幕字幕不一样时（数学里很常见），写成：  读法 || 字幕
#       例：二分之一加三分之一 || 1/2 + 1/3
#    两边标点（逗号句号）数量一样时，长句会在标点处自动拆成几条字幕。
# 4. 画面指令（每段选一个，不写就是默认的“要点卡片”版式）：
#       @manim 场景类名        用 scenes.py 里的 Manim 场景；连续几段写同一个名字 = 一个连贯的动画
#       @manim 场景类名 ce     这个场景改用 ManimCE 渲染（GX 不兼容时的兜底）
#       @card 主标题 | 副标题   标题卡
#       @remotion 组件名        remotion/src/custom/ 里自己写的画面
# 5. 其他指令：
#       @hold 3        这一段至少 3 秒（没有口播的段落就是 3 秒静音画面）
#       @pause 1.2     这一段结束后停 1.2 秒（默认 0.6）
#       @sfx pop 1.5   本段开始后 1.5 秒放一个音效（内置 pop / whoosh / chime / click）

## card 开场
@card 抛物线的顶点 | y = x² − 2x
这条抛物线的最低点在哪里？

## s1 配方
@manim Example
把它配方，写成 x 减一的平方，再减一。 || 配方：y = (x − 1)² − 1
所以顶点就是一，负一。 || 所以顶点是 (1, −1)

## s2 小结
记住：配方之后，顶点一眼就能看出来。
