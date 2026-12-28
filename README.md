# 本地讲解视频工作室（ManimGX × Remotion × MiniMax）

一个文件夹搞定数学 / 讲解视频：**写稿 → 配音 → Manim 动画 → 合成 → 导出 MP4 + SRT 字幕**。
面向数学与技术讲解的视频制作工具：ManimGX 负责数学动画，项目可使用 Python/FFmpeg 自定义合成，Remotion 用于预览、草稿和旧版项目的合成。

| 部分 | 负责什么 | 位置 |
|---|---|---|
| **ManimGX**（Rust + GPU，兼容 ManimCE 写法） | 公式变形、几何构造、函数图像等数学动画 | `.venv/`、`manim_scenes/studio_style.py`、各项目的 `scenes.py` |
| **ManimCE**（Anaconda 里已有的 0.19.1） | GX 遇到不兼容时的兜底 | `/opt/anaconda3/bin/manim` |
| **Remotion**（React） | 整条片子：标题卡、版式、逐字字幕、转场、背景音乐、导出 | `remotion/` |
| **MiniMax TTS** | 配音（温润男声 `Chinese (Mandarin)_Gentleman`，speech-2.8-hd，1.03 倍速），带逐字时间戳 | `scripts/tts.py` |
| **edge-tts** | 免费兜底配音（晓晓） | 同上 |

画面风格统一：奶油色底 `#F5F0E8`、珊瑚色强调 `#D97757`、深暖灰文字。Manim 片段用同一个底色，放进 Remotion 后看不出接缝。成片响度 −15 LUFS。

---

## 目录

```
video/
├── studio                 ← 唯一要记的命令：./studio …
├── README.md
├── pyproject.toml / uv.lock / .venv/   Python 环境（ManimGX、edge-tts）
├── scripts/               配音、时间线、Manim 渲染、混音的脚本
├── manim_scenes/
│   └── studio_style.py    Manim 统一风格 + 按配音对时的 TimedScene
├── remotion/              Remotion 合成模板（主题、字幕、Manim 槽位、标题卡）
│   └── src/custom/        自己写的 Remotion 画面放这里
├── assets/                背景音乐、音效（sfx/ 里的内置音效第一次使用时自动生成）
└── projects/
    ├── _template/         新项目模板（script.md + scenes.py，里面有写法说明）
    ├── 2026-11-18-missing-998/
    │   ├── v1/            各版独立保存稿件、场景、build/ 和 out/
    │   ├── v2/
    │   ├── v3/
    │   ├── v4/
    │   └── v5/
    ├── 2026-12-18-irrational-angle-division/
    │   ├── v1/
    │   └── v2/
    └── 2026-10-25-geometric-series-demo/  示例：1/4 + 1/16 + 1/64 + … = 1/3
        ├── script.md      稿子
        ├── scenes.py      Manim 场景
        ├── build/         中间产物（配音、片段、混音、时间线；可以随时删掉重建）
        └── out/           成片 <项目名>.mp4 + <项目名>.srt
```

## 一次性设置

```bash
git clone https://github.com/YZDame/video.git
cd video
uv sync                                   # Python 环境（ManimGX 0.1.1 + edge-tts）
(cd remotion && npm install)              # 预览、草稿、旧项目需要 Remotion
./studio check                            # 检查环境，全部 ✓ 就可以开工
```

> 在运行环境中设置 `MINIMAX_API_KEY`（MiniMax 国内站），例如由终端配置或密钥管理器注入；无需创建项目 `.env`。没有 API Key 也能使用 `voice: edge` 或 `--edge`。可选环境变量：`MANIM_CE`（ManimCE 可执行文件路径）。不要将真实密钥写入仓库。

## 做一条新视频

目录用 `YYYY-MM-DD-short-topic`，日期取开始制作的本地日期，主题用小写英文字母、数字和连字符。单版项目直接在该目录下保存源文件。需要独立渲染的不同版本放在同一项目的 `v1/`、`v2/` 等子目录里。

Git 同步脚本、动画代码和小型源素材。`build/` 和 `out/` 中的配音、缓存、字幕和成片留在本地。

```bash
cd ~/Documents/video
./studio new 2026-11-21-quadratic-vertex        # ① 从模板新建 projects/2026-11-21-quadratic-vertex/
```

**② 写稿**：编辑 `projects/2026-11-21-quadratic-vertex/script.md`。格式（模板里有完整说明）：

```markdown
---
title: 抛物线的顶点
voice: minimax
bgm: auto
---

## card 开场
@card 抛物线的顶点 | y = x² − 2x
这条抛物线的最低点在哪里？

## s1 配方
@manim Example
把它配方，写成 x 减一的平方，再减一。 || 配方：y = (x − 1)² − 1
所以顶点就是一，负一。 || 所以顶点是 (1, −1)
```

- 每行一句口播，同时也是一条字幕。
- **数学里读法和写法不同**：`读法 || 字幕`，比如 `二分之一 || 1/2`。MiniMax 读左边，屏幕显示右边。
- 画面：`@manim 场景名`（Manim 动画；连续几段写同一个场景名 = 一个连贯动画）、`@card 主标题 | 副标题`（标题卡）、`@remotion 组件名`（自定义），都不写就是默认的要点卡片。
- 其他：`@hold 3`（至少 3 秒）、`@pause 1.2`（段后停顿）、`@sfx pop 1.5`（音效）。

```bash
./studio voice 2026-11-21-quadratic-vertex      # ③ 配音 + 时间线 + 字幕（文字没改的段落不会重复扣额度）
```

**④ 写 Manim 动画**：编辑 `projects/2026-11-21-quadratic-vertex/scenes.py`。场景继承 `TimedScene`，就能按配音时间安排动画：

```python
from studio_style import *          # 得到 m（ManimGX）、暖色常量 CORAL/TEAL/INK…、T() 中文、M() 公式

class Example(TimedScene):
    def construct(self):
        self.play_line(0, m.Create(axes), m.Write(f1))   # 在第 0 句话期间播放
        self.wait_until(self.line(1).start)               # 等到第 1 句开始
        self.play_until(self.line(1).end, m.Write(f2))    # 刚好在第 1 句结束时写完
        self.finish()                                     # 最后一定要写：补齐到配音长度
```

```bash
./studio inspect 2026-11-21-quadratic-vertex  # ④.5 快速检查排版与分镜图（不编视频），看 build/clips/*.storyboard.png
./studio manim 2026-11-21-quadratic-vertex --draft    # 720p 草稿，几秒钟出片
./studio manim 2026-11-21-quadratic-vertex            # 正式 1080p
```

```bash
./studio preview 2026-11-21-quadratic-vertex   # ⑤ 打开 Remotion Studio（浏览器）边看边调，需要先跑过 mix
./studio mix 2026-11-21-quadratic-vertex       #    混音：人声 + 背景音乐（自动避让人声）+ 音效，−15 LUFS
./studio render 2026-11-21-quadratic-vertex    # ⑥ 导出 out/2026-11-21-quadratic-vertex.mp4 和 .srt
```

或者一条命令从头到尾：`./studio all 2026-11-21-quadratic-vertex`（配音和动画可复用缓存）。

## 同一项目的多个版本

用 `项目名/vN` 选择版本。下面的命令分别检查第五版的排版、生成第二版封面。

```bash
./studio inspect 2026-11-18-missing-998/v5
./studio cover 2026-12-18-irrational-angle-division/v2
```

- 第一次运行 `./studio new 项目名/v2` 时，已有的单版项目会整体移入 `v1/`，包括缓存和成片。新版本从 `_template` 创建。后续可用 `./studio new 项目名/v3` 继续增加版本。
- 只传项目名时仍使用首版。旧命令的 `项目名-v2` 等写法继续有效。直接运行 Python 脚本时请使用新目录路径。
- 成片和字幕的文件名保持不变。首版为 `v1/out/项目名.mp4`，第二版为 `v2/out/项目名-v2.mp4`。日常修改由 Git 记录。

## 项目列表与成片导出

更新已有环境时运行 `uv sync`。角度等分第一版使用 `imageio-ffmpeg` 提供的 FFmpeg 烧录 ASS 字幕，其他步骤仍使用系统 FFmpeg。

`./studio list` 只读扫描有 `script.md` 的项目，列出磁盘上已有的产物。文件存在不代表内容已更新。

- 默认使用 Remotion。需要专用合成时，在稿件头部填写 `composer: compose.py` 或 `composer: compose_final.py`。脚本放在项目根目录，需支持 `--force`。正式执行 `render` 和 `all` 时会刷新专用合成缓存，避免沿用旧片头、字幕和无字幕视频。
- `--draft` 统一走 Remotion。支持 `--4k` 的专用脚本可声明 `composer_4k: true`，其余项目使用 Remotion 放大导出。角度等分第二版在 1080p 下同时输出有声版和无声无字幕版，4K 模式仅输出 `*_4k.mp4`。
- 项目包含 `render_cover.py` 时，正式执行 `all` 会在合成成功后生成封面。单独运行 `./studio cover 项目名` 可只更新封面。
- 共享的逐帧分段、字幕格式、卡片和封面工具位于 `scripts/video_studio/`。运行 `.venv/bin/python -m unittest discover -s tests` 检查公共逻辑。

## 常用小技巧

- **只换配音**：`./studio voice 项目 --force` 重新生成全部；或者改 script.md 里的那一句，只有那段会重新请求。
- **换音色**：script.md 头部加 `minimax_voice: 音色ID`；改用免费配音写 `voice: edge`（或 `edge_voice: zh-CN-YunxiNeural` 换男声）。
- **自己的背景音乐**：放到 `assets/` 或项目文件夹里，头部写 `bgm: 文件名.mp3`；音量 `bgm_db: -21`（越小越轻）。
- **单独调 Manim**（不配音，用假时间预览窗口，保存文件自动刷新）：
  ```bash
  cd ~/Documents/video && source .venv/bin/activate
  PYTHONPATH=manim_scenes manimgx preview projects/2026-10-25-geometric-series-demo/scenes.py Squares
  ```
- **查询 ManimGX / ManimCE / Matplotlib API**：`./studio api Axes.c2p` 或 `./studio api --engine ce -q "tangent"`。
- **字幕位置**：Manim 画面主要内容放在 `y > SAFE_BOTTOM`（约 −2.6）以上，底部留给字幕。
- **上传**：成片 `out/项目名.mp4`，字幕 `out/项目名.srt`（B 站、YouTube 都能直接传）。

## ManimGX 不兼容时怎么办（退回 ManimCE）

GX 是 0.1 版，绝大多数 ManimCE 写法都能直接跑，但遇到不支持的功能会报错（报错会指出是哪一行）。

1. **只让出问题的那个场景走 CE**：script.md 里写 `@manim 场景名 ce`，然后 `./studio manim 项目`。
2. **整个项目都用 CE**：头部写 `engine: ce`，或者临时 `./studio manim 项目 --ce`。

`studio_style.py` 会自动切换：`m` 变成 `manim`，中文字体换成苹方。注意 CE 的 `MathTex` 需要电脑上有 LaTeX（GX 不需要，它内部用 Typst 排公式）。
GX 和 CE 的差别详见官方文档 <https://manimgx.academa.ai/user-guide/coming-from-manim-ce/>，常见的：
`from manimgx import *` 不会自带 `np`（studio_style 已经帮你 import 了）；`ShowCreation` → `Create`；`get_width()` → `.width`。

## 费用和额度

- MiniMax 配音按字符计费，中文 1 字算 2 字符；20 秒的示例约 220 字符。你的 Token Plan 额度够用。
- 文字没改的段落不会重复请求；`build/tts/` 里的配音可以一直复用。
- edge-tts 免费，但音质和语气不如 MiniMax，适合打草稿。

## 浏览器说明
Remotion 渲染直接用本机的 Google Chrome（见 `remotion/remotion.config.ts` 里的 `setBrowserExecutable`），不再额外下载 Chrome Headless Shell。如果以后卸载或挪动了 Chrome，把那一行删掉，Remotion 会自动下载自带浏览器（约 580 MB）。

## 用同一个口播标记安排动画与音效

在需要对齐的口播行之前添加全片唯一的标记。下面的标记取“探针”这行第一个有时间戳的非标点语音片段的起点。

```markdown
## scan 动态标尺
@manim Scan
先观察标尺。
@mark probe
@sfx pop at=probe
探针回到旧位置。
```

同一场景中用 `self.wait_until_mark("probe")` 等待，或用 `self.mark("probe")` 取得片段内秒数。独立预览时在 PREVIEW 中提供 `"marks": {"probe": 2.0}`。若动画已越过标记，等待不会倒退。

- `@sfx click 0.15 at=probe` 在标记之后 0.15 秒播放。允许负数，但起点需在本段内。标记和音效必须同段。
- `@sfx click 0.15` 始终从段首计时，指令写在讲稿中间也一样。旧项目不会自动迁移。
- 改稿后运行 `./studio voice <项目名>` 更新标记，再按需要重新生成动画与混音。

### 检查已有时间线

`./studio verify <项目名>` 读取 script.md 和 build/timeline.json，不调用配音、不渲染。JSON 报告列出时长、字幕、音效和标记统计。段落、显示文本、标记或音效不一致，字幕重叠、越界或残留双竖线，均返回非零退出码。缺文件或讲稿语法错误会在标准错误流说明原因。

同段前 650 毫秒出现多个未绑定音效仅提示复核。这个经验阈值来自历史项目，不代表听觉标准。检查器无法判断画面实际动作、音效尾音或只改读音未改显示文本的情况。完整验收见 `.agents/skills/video-verify/SKILL.md`。

## License

原创程序代码以 [MIT](LICENSE) 发布。视频脚本、数学题目、品牌或第三方素材的权利各自保留；不因代码许可而自动获得第三方素材授权。ManimGX、ManimCE、FFmpeg 等依赖遵守各自的许可证。Remotion 是独立依赖，本仓库未重新许可 Remotion；使用时请遵守 [Remotion 4.0.538 License](https://github.com/remotion-dev/remotion/blob/v4.0.538/LICENSE.md)。
