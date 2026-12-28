---
title: 抛物线的顶点
composer: compose.py  # 正式出片前编写该项目的合成脚本；草稿仍走 Remotion
composer_4k: true
brand_intro: true
voice: minimax        # minimax = MiniMax 温润男声（需要环境变量 MINIMAX_API_KEY）；edge = 免费的 edge-tts 晓晓
speed: 1.02           # 语速
theme: 3b1b           # 默认 3Blue1Brown 纯黑风格（可选兼容：light / dark）
caption: plain        # plain = 无框衬线整句；karaoke = 逐字点亮；none = 不要字幕
chapter_bar: true     # 底部全宽章节进度条
bgm: auto             # auto = 自动合成柔和背景音乐；none = 不要；或写 assets/ 里的文件名
bgm_db: -25           # 背景音乐音量（相对人声 dB，越小越轻）
gap: 0.55             # 段间停顿秒数
lead: 0.5             # 片头留白秒数
tail: 1.8             # 片尾留白秒数
engine: gx            # gx = ManimGX（默认）；ce = ManimCE 兜底
---

# 写稿规则（# 开头的一级标题和 > 开头的行都只是备注，不会被读出来）
#
# 1. 每个 “## 段落id 段落标题” 开始一段。id 只用字母数字，例如 ch1、s2。
# 2. 段落里的每一行是一句口播，同时也是一条字幕。
# 3. 读法和屏幕字幕不一样时（数学里很常见），写成：  读法 || 字幕
#       例：二分之 pie || π/2
#    两边标点（逗号句号）数量一样时，长句会在标点处自动拆成几条字幕。
#    读法侧保留英文字母、函数名和多数希腊字母的英文拼写，禁用中文音译；π 写小写 pie 且避免紧跟 )。
# 4. 默认不写开场/结尾 @card 标题卡（已有 6.50s LeyuDame 品牌片头；Remotion 留作备用）。
# 5. 常用指令：
#       @chapter 章节标题      标记底部章节进度条起点
#       @manim 场景类名        用 scenes.py 里的 Manim 场景；连续几段写同一个名字 = 一个连贯的动画
#       @manim 场景类名 ce     这个场景改用 ManimCE 渲染（GX 不兼容时的兜底）
#       @hold 3                这一段至少 3 秒（没有口播的段落就是 3 秒静音画面）
#       @pause 1.2             这一段结束后停 1.2 秒（默认取 gap）
#       @mark beat           标记下一句口播起点；@sfx pop 0.1 at=beat 跟随口播
#       @sfx pop 1.5           本段开始后 1.5 秒放一个音效（内置 pop / whoosh / chime / click）
#       @card 主标题 | 副标题  （可选备用）Remotion 标题卡
#       @remotion 组件名       （可选备用）remotion/src/custom/ 里自己写的画面

## ch1 配方
@chapter 配方求顶点
@manim Example
把它配方，写成 x 减一的平方，再减一。 || 配方：y = (x − 1)² − 1
所以顶点就是一，负一。 || 所以顶点是 (1, −1)
