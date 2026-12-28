# Video Production Guide

一个仓库完成数学教学 / 讲解视频的全流程：**写稿 → 配音与时间线 → Manim 动画 → 混合合成（片头 / 章节进度条 / 字幕）→ 导出 1080p / 4K MP4 + SRT + 封面**。

| 部分 | 负责什么 | 位置 |
|---|---|---|
| **ManimGX**（Rust + GPU，兼容 ManimCE 写法） | 公式变形、几何构造、函数图像等数学动画（默认渲染引擎） | `.venv/`、`manim_scenes/studio_style.py`、各项目的 `scenes.py` |
| **ManimCE**（Anaconda 0.19.1） | GX 遇到不兼容特性时的兜底引擎 | `/opt/anaconda3/bin/manim` |
| **`compose.py`（混合合成器）** | 正式版 1080p / 4K 合成：前置 6.50s 品牌片头、底部章节进度条、无框衬线字幕、无字幕无声版输出 | 各项目的 `compose.py`、共享工具 `scripts/video_studio/` |
| **Remotion**（React，**备用**） | 保留环境用于 `--draft` 草稿合成、`./studio preview` 预览、旧项目及可选 `@card` / 自定义组件（默认正式教学视频不再使用开场/结尾标题卡） | `remotion/` |
| **MiniMax TTS** | 配音（温润男声 `Chinese (Mandarin)_Gentleman`，`speech-2.8-hd`，教学视频推荐 `1.02` 倍速），带逐字时间戳 | `scripts/tts.py` |
| **edge-tts** | 免费兜底配音（晓晓） | 同上 |

### 默认视觉规范（`theme: 3b1b`）

新制作的数学教学视频统一采用 **3Blue1Brown 深色风格**（成片响度 `−15 LUFS`）：

- **纯黑画布与语义色**：背景 `#000000`，主蓝 `#58C4DD`、黄 `#F7D154`、青 `#5CD0B3`、红 `#FC6255`、橙 `#FF862F`、绿 `#83C167`、紫 `#9A72AC`、金 `#F0AC5F`；中性文字 `#ECECEC` / `#FFFFFF`，次要标注 `#A0A8B8`，坐标轴 `#555A66`。
- **衬线浮动排版**：通过 `studio_style.py` 的 `T()`、`TX()`、`M()` 自动加载 `New Computer Modern` + `Songti SC`；文字与公式**不加圆角矩形背景框**，场景内**不画左上角章节标签**。
- **底部章节进度条**：`chapter_bar: true` 配合 `@chapter <章节名>`，由 `compose.py` 绘制全宽 YouTube 风格进度条（1080p 高 `48px`，4K 高 `96px`）。
- **无框衬线字幕**：`caption: plain`，带柔和黑阴影（1080p `CAP_Y = 916`，4K `CAP_Y = 1832`）。Manim 主要画面需严格保持在 `y > SAFE_BOTTOM`（`-2.6`，建议 `-2.5`）以上。
- **固定品牌片头**：`brand_intro: true` 时自动在开头拼接 6.50s（195 帧 @ 30fps）的 `LeyuDame` 09:43 手表倒计时片头（母版缓存于 `assets/brand/`），片头期间不显示字幕与章节条，最终 `.srt` 时间戳自动整体后移 `+6.50s`。

> 为兼容旧项目，`scripts/common.py` 中的代码默认值仍保留 `theme: light`（奶油浅底 `#F5F0E8`）、`caption: karaoke`、`brand_intro: "false"`；因此新建教学视频需在 `script.md` 头部显式声明上述 `3b1b` 配置。`light` 与 `dark`（Flexoki `#100F0F`）仍可作为旧版/可选主题使用。

---

## 目录

```
video/
├── studio                        ← 唯一要记的命令：./studio …
├── AGENTS.md                     ← 完整的仓库约定、发音规范与验收清单
├── README.md
├── pyproject.toml / uv.lock / .venv/   Python 环境（ManimGX、edge-tts）
├── scripts/
│   ├── studio.py                 ← CLI 入口
│   ├── common.py                 ← 路径、script.md 解析、兼容默认值
│   ├── tts.py / timeline.py / mix.py / manim_render.py / sound_search.py
│   └── video_studio/             ← 共享的 brand / composition / cover 工具
├── tests/                        ← 公共逻辑单元测试
├── manim_scenes/
│   ├── studio_style.py           ← 统一视觉令牌 + TimedScene / TimedThreeDScene
│   └── brand_intro.py            ← 永久 LeyuDame 6.50s 品牌片头场景
├── remotion/                     ← Remotion 合成模板（标题卡、草稿预览、字幕）
│   └── src/custom/               ← 自定义 Remotion 组件
├── assets/
│   ├── brand/                    ← 缓存的品牌片头音视频母版（1080p / 4K）
│   └── sfx/                      ← 音效与外部 Freesound CC0 来源记录 JSON
└── projects/
    ├── _template/                ← 新项目模板（script.md + scenes.py）
    ├── 2026-10-25-geometric-series-demo/
    ├── 2026-11-18-missing-998/   ← 多版本示例：v1/ … v5/
    ├── 2026-11-29-cmo-2026-p4-miquel/
    ├── 2026-12-18-irrational-angle-division/  ← 3b1b + 4K + 封面参考（v2/）
    └── 2026-12-23-trig-graph-transform/       ← 最新多版本项目（v1/、v2/）
```

每个项目目录下保存源文件（`script.md`、`scenes.py`，按需附 `compose.py`、`render_cover.py`），`build/` 与 `out/` 存放本地生成的中间缓存和最终产物（已被 `.gitignore` 忽略）。

---

## 一次性设置（换电脑时才需要）

```bash
cd ~/Documents/video
uv sync                                   # Python 环境（ManimGX + edge-tts + imageio-ffmpeg 等）
(cd remotion && npm install)              # Remotion 依赖

./studio check                            # 检查环境，全部 ✓ 就可以开工
./studio brand --4k                       # （可选）预生成 1080p / 4K 品牌片头母版
```

> 在运行环境中设置 `MINIMAX_API_KEY`（MiniMax 国内站），例如由终端配置或密钥管理器注入；无需创建项目 `.env`。没有 API Key 也能使用 `voice: edge` 或 `--edge`。可选环境变量：`MANIM_CE`（ManimCE 可执行文件路径）。不要将真实密钥写入仓库。

---

## 做一条新视频

目录命名格式为 **`YYYYMMDD-中文标题`**（本地开工日期不带短横杠 + 简洁中文标题，避免空格、特殊标点和末尾 `-vN`，例如 `20261224-三角函数图像变换`）。已有历史目录保持原名不动。Git 只同步源码、脚本和允许分发的小型素材；`build/`、`out/`、凭证和大体积原始素材不入库。

### ① 新建项目

```bash
cd ~/Documents/video
./studio new 20261224-抛物线的顶点
```

### ② 编写 `script.md`

新教学视频默认**不加开场/结尾 `@card` 标题卡**（已有 6.50s `LeyuDame` 品牌片头；Remotion 留作备用），片头结束后直接进入正文 `@manim` + `@chapter` 段落：

```markdown
---
title: 抛物线的顶点
composer: compose.py
composer_4k: true
brand_intro: true
voice: minimax
speed: 1.02
theme: 3b1b
caption: plain
chapter_bar: true
bgm: auto
bgm_db: -25
gap: 0.55
lead: 0.5
tail: 1.8
engine: gx
---

## ch1_complete 配方
@chapter 配方求顶点
@manim Example
把它配方，写成 x 减一的平方，再减一。 || 配方：y = (x − 1)² − 1
当 x 等于一时，y 取到最小值负一。 || 当 x = 1 时，y 取最小值 −1
```

**常用指令**：
- `@manim <SceneName>`：Manim 动画（连续几段写同一个场景名 = 一个连贯片段）；末尾加 `ce` 强制该场景走 ManimCE。
- `@chapter <章节名>`：标记底部章节进度条的分段起点。
- `@hold <秒>`：该段最小时长；`@pause <秒>`：段后停顿；`@sfx <名称> [偏移秒]`：播放音效。
- `@card <主标题> | <副标题>` / `@remotion <ComponentName>`：可选备用指令（需用到 Remotion 标题卡或自定义组件时再写）。

**MiniMax TTS 发音约定（必须遵守）**：
- 数学读法与字幕写法不同时使用 `读法 || 字幕`（左边给 TTS 朗读，右边上字幕），两边标点数量保持一致。
- 读法侧保留英文字母、函数名和多数希腊字母的**英文/拉丁拼写**（如 `x`、`y`、`f(x)`、`sin`、`cos`、`lambda`、`mu`、`omega`、`phi`、`alpha`、`theta`），**不要**写中文音译（`兰姆达`、`欧米伽`、`阿尔法`、`西塔`、`派`、`缪`）。
- **`π` 的例外处理**：在读法侧写成小写 **`pie`**（例如 `二分之 pie || π/2`、`二 pie || 2π`），字幕侧仍写 `π`；同时避免让 `)` 紧跟在 `pie` 后面。

### ③ 配音与时间线

```bash
./studio voice 20261224-抛物线的顶点
```

生成语音、−16 LUFS 响度归一、`build/timeline.json` 与原始字幕。未修改文本的段落会直接复用缓存，不重复消耗额度。

### ④ 编写 `scenes.py` 并做排版巡检

场景继承 `TimedScene`（3D 场景用 `TimedThreeDScene`），直接按配音时间戳同步动画，末尾必须调用 `self.finish()`：

```python
from studio_style import *

class Example(TimedScene):
    def construct(self):
        self.play_line(0, m.Create(axes), m.Write(f1))   # 在第 0 句话期间播放
        self.wait_until(self.line(1).start)               # 等到第 1 句开始
        self.play_until(self.line(1).end, m.Write(f2))    # 在第 1 句结束时写完
        self.finish()                                     # 补齐到片段时长并检查 SAFE_BOTTOM
```

```bash
./studio inspect 20261224-抛物线的顶点          # 快速排版检查与分镜图（不编视频）
```

查看 `projects/<project>/build/clips/<Scene>.storyboard*.png`，确认无元素遮挡、无多余圆角框、无左上角章节标签，且主要内容位于 `y > SAFE_BOTTOM`（`-2.6`，建议 `-2.5`）以上。

### ⑤ 渲染、混音、合成与封面

```bash
./studio manim 20261224-抛物线的顶点 --draft    # 720p 草稿
./studio manim 20261224-抛物线的顶点            # 正式 1080p
./studio manim 20261224-抛物线的顶点 --4k -j 2  # 原生 4K（3840×2160）并发渲染

./studio mix 20261224-抛物线的顶点              # 人声 + 闪避 BGM + 音效（-15 LUFS）
./studio preview 20261224-抛物线的顶点          # （可选）打开 Remotion Studio 预览

./studio render 20261224-抛物线的顶点 --draft   # 半分辨率草稿（统一走 Remotion）
./studio render 20261224-抛物线的顶点           # 正式 1080p
./studio render 20261224-抛物线的顶点 --4k      # 正式 4K（需 composer_4k: true）
./studio cover 20261224-抛物线的顶点            # 运行 render_cover.py 生成封面
```

或使用一条命令跑完非草稿全流程（若项目包含 `render_cover.py` 会一并生成封面）：

```bash
./studio all 20261224-抛物线的顶点
```

---

## 同一项目的多个版本

用 `项目名/vN` 选择独立版本。**源码与 `build/` 缓存按版本分开存放，成片统一输出到 `projects/<topic>/out/`**，方便在同一目录里直接对照：

```bash
./studio inspect 2026-11-18-missing-998/v5
./studio cover 2026-12-18-irrational-angle-division/v2
```

- 首次运行 `./studio new 项目名/v2` 时，已有的单版项目会自动移入 `v1/`（保留 `build/` 缓存，并把 `out/` 提升为共用的 `projects/<topic>/out/`），再从 `_template` 创建 `v2/`。
- 只传项目名默认选中首版；旧版 `项目名-v2` 别名仍受支持。直接调用 Python 脚本时请使用 `projects/<topic>/vN` 路径。
- 共用 `out/` 内通过文件名前缀区分版本：首版为 `<topic>.*`（含 `<topic>_cover.png`），第二版为 `<topic>-v2.*`（含 `<topic>-v2_cover.png`）。

---

## 合成脚本与输出产物

- **默认与专用合成器**：未指定 `composer` 时走 Remotion；在 `script.md` 中声明 `composer: compose.py`（或 `compose_final.py`，需位于项目根目录且支持 `--force`）时，正式 `render` 和 `all` 会强制刷新专用合成缓存。`partition_segments()` 已支持无 `open` / `close` 卡片的时间线（仅在显式写了 `kind: "card"` 的 `open`/`close` 段时调用 Remotion）。`--draft` 始终走 Remotion；声明 `composer_4k: true` 时 `--4k` 交由项目脚本原生导出 4K，否则由 Remotion 放大。
- **可复用参考实现**：新项目可参考 `projects/2026-12-18-irrational-angle-division/v2/` 的 `compose.py` 与 `render_cover.py`，并复用 `scripts/video_studio/` 中的 `brand.py`、`composition.py` 与 `cover.py`。
- **标准产物（`projects/<topic>/out/`）**：
  - `out/<name>_clean.mp4`：1080p 无字幕无声画面（含品牌片头、Manim 片段、章节进度条，方便后期真人配音）。
  - `out/<name>.mp4`：1080p 带无框衬线字幕与 `−15 LUFS` 混音的成片。
  - `out/<name>_4k.mp4`：3840×2160 原生 4K 成片（章节条与字幕 2× 缩放）。
  - `out/<name>.srt`：已按品牌片头偏移 `+6.50s` 且清理了 `||` 分隔符的最终字幕。
  - `out/<name>_cover.png`：1920×1080 深色风格封面（各版本独立命名，不互相覆盖）。
- **只读查看与自检**：
  - `./studio list` 扫描所有含 `script.md` 的项目及其磁盘产物。
  - `./studio brand [--4k] [--force]` 生成或重建 `assets/brand/` 品牌片头母版。
  - `.venv/bin/python -m unittest discover -s tests` 运行公共逻辑单元测试。
  - 出片前核对：`script.md` 无禁用中文音译与 `pie)` 相邻、`out/<name>.srt` 不含 `||`、抽帧检查 `out/<name>_cover.png` 与 `out/<name>_4k.mp4`（片头、各章节、底部章节条、字幕），并用 `ffprobe` / `ffmpeg` 核对分辨率、帧率、音轨与响度。

---

## 常用小技巧

- **只重配部分句子**：改 `script.md` 对应行后重新 `./studio voice 项目`，仅改动段会重新请求；加 `--force` 全部重生成。
- **换音色 / 配音引擎**：头部加 `minimax_voice: <音色ID>`；免费兜底写 `voice: edge`（可选 `edge_voice: zh-CN-YunxiNeural`）。
- **自定义背景音乐**：放入 `assets/` 或项目目录，头部写 `bgm: 文件名.mp3` 与 `bgm_db: -25`（越小越轻）。
- **实时预览单个 Manim 场景**：
  ```bash
  cd ~/Documents/video && source .venv/bin/activate
  PYTHONPATH=manim_scenes manimgx preview projects/2026-10-25-geometric-series-demo/scenes.py Squares
  ```
- **查询 ManimGX / ManimCE / Matplotlib API**：`./studio api Axes.c2p` 或 `./studio api --engine ce -q "tangent"`。
- **依赖更新**：同步仓库后运行 `uv sync`（角度等分第一版依赖 `imageio-ffmpeg` 烧录 ASS 字幕）。

## ManimGX 不兼容时怎么办（退回 ManimCE）

GX 是 0.1 版，大多数 ManimCE 写法可直接运行，遇到不支持的特性时：

1. **单个场景切回 CE**：在 `script.md` 中写 `@manim 场景名 ce`，然后重新 `./studio manim 项目`。
2. **整个项目切回 CE**：头部写 `engine: ce`，或临时加 `--ce`。

`studio_style.py` 会自动切换 `m` 为 `manim` 并适配中文字体。CE 的 `MathTex` 依赖本地 LaTeX（GX 内部使用 Typst，无需 LaTeX）。GX 与 CE 的差异见官方文档 <https://manimgx.academa.ai/user-guide/coming-from-manim-ce/>，常见差别包括：`from manimgx import *` 不自带 `np`（`studio_style` 已导入）、`ShowCreation` → `Create`、`get_width()` → `.width`。

## 费用和额度

- MiniMax 配音按字符计费，中文 1 字算 2 字符；20 秒示例约 220 字符。
- 未改动的段落直接命中 `build/tts/` 缓存，不重复计费。
- `edge-tts` 免费，适合打草稿，但自然度不如 MiniMax。

## 浏览器说明

Remotion 渲染直接使用本机 Google Chrome（见 `remotion/remotion.config.ts` 的 `setBrowserExecutable`），不额外下载 Chrome Headless Shell。如卸载或移动了 Chrome，删除该行即可让 Remotion 自动下载自带浏览器（约 580 MB）。

## 外部短音效

在分镜确定后，用英文描述动作，试听候选并选择非音乐音效。搜索使用 [vibe-motion/sound](https://github.com/vibe-motion/sound) 的公开脚本，首次搜索自动下载并核对固定版本，缓存位于本地 `.sound/`。只检索 CC0，导入时再次检查缓存的许可标记。

```bash
./studio sfx search "soft click" -n 5
./studio sfx get fs:478197
```

在 script.md 对应段落写 `@sfx fs_478197 0.35`，表示本段开始 0.35 秒后播放。导入的是 Freesound 高质量 MP3 预览，保存在 assets/sfx/。同名 JSON 记录作者、来源、许可和摘要。MP3 留在本机，换电脑时先按记录搜索并重新导入。已有素材可离线混音。此命令不处理音乐或修改代理。

## 时间线验证

使用 `./studio verify <项目名>` 检查已经生成的时间线、字幕和音效。口播标记 `@mark`、带锚点音效及验收规则见 [video-optimization.md](video-optimization.md)。
