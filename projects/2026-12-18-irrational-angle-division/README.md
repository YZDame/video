# 如果把一个角除以无理数，会发生什么？

**副标题**：从高中三角函数到黎曼面  
**英文标题**：*From Angle Division to Riemann Surfaces*

本片以高中三角函数中的经典问题——“已知 $\alpha$ 是第一象限角，那么 $\alpha/2$、$\alpha/3$、$\alpha/n$ 分别落在哪个象限？”为起点，通过连续、精确的 2D/3D 数学动画，串联展示**任意角与同终边角 → 圆周万有覆盖 → 去心复平面的平面剪开、粘合与螺旋面构造（$\log z$ 黎曼面） → 黎曼面上的角度压缩 → 单位根与多值根式闭合覆盖 → 有理旋转周期性 → 无理旋转的非重复性、抽屉原理稠密性与第一象限扇形全覆盖**。

---

## 一、成品规格与验收指标

| 项目 | 实测规格（已通过 `ffprobe` / `loudnorm` / 14 帧抽检） |
| --- | --- |
| 主视频 | `out/2026-12-18-irrational-angle-division.mp4`（`38.80 MB` / `38,801,016` bytes） |
| 编码与封装 | MP4 (`H.264`, `yuv420p`) + `AAC` Stereo `48000 Hz` |
| 分辨率与帧率 | `1920 × 1080`，恒定帧率 `30 fps`（`r_frame_rate=30/1`, `avg_frame_rate=30/1`, `16,047` 视频帧） |
| 总时长 | `534.93 s`（`8 分 54.93 秒`，在 8–10 分钟目标区间内） |
| 音频响度 | 实测集成响度 `-15.04 LUFS`，峰值 `-1.24 dBTP`（`edge-tts` `zh-CN-YunyangNeural` 旁白 + 轻柔闪避 BGM + 提示音） |
| 简体中文字幕 | `out/2026-12-18-irrational-angle-division.srt`（`157` 条对白，含逐字卡拉 OK 内嵌字幕，`0` 处 `||` 泄漏） |
| 视频封面 | `out/cover.png`（`1920 × 1080` PNG，`431 KB`） |
| 质量检查 | 数学审查（`MATH_REVIEW.md`）+ 8/8 单元测试（`test_math_models.py`）+ 9/9 `./studio inspect` 零布局/安全线告警 + 14 关键帧人工视觉检查 |

---

## 二、章节结构与时间轴

| 时间 | 章节 / 片段 | 核心数学内容与视觉实现 |
| --- | --- | --- |
| `00:00.00–00:04.97` | 开场片头 (`open`) | Remotion Flexoki Dark 主/副标题卡与渐隐过渡 |
| `00:04.97–00:43.57` | `Ch01HighSchoolProblem` | 高中分角问题：$\alpha = 30^\circ, 390^\circ, 750^\circ$ 同终边与 $\alpha/2$ 分裂对照 |
| `00:43.57–01:20.30` | `Ch02HelixCovering` | $\theta = 0 \to 6\pi$ 旋转历史丢失与三维螺旋线 $\gamma(t) = (\cos t, \sin t, ct)$ 正交投影、俯视重合及 $S^1$ 万有覆盖 |
| `01:20.30–02:33.40` | `Ch03RiemannSurface` | 去心复平面 $\mathbb{C}\setminus\{0\}$ 堆叠、沿正实轴剪开（$\theta = 0^+$ 与 $2\pi^-$ 分离）、同伦粘合 $H_k(r, 2\pi^-) = H_{k+1}(r, 0^+)$ 成螺旋面、绕原点旋转与 $\log z$ 黎曼面 |
| `02:33.40–03:42.97` | `Ch04AngleDivision` | 螺旋面上第 I 象限扇形高亮、三联动视图与保半径角度压缩 $\mathbf X_n(r,\theta) = (r\cos\frac{\theta}{n}, r\sin\frac{\theta}{n}, c\frac{\theta}{n})$（$n=2,3,4,6$ 及一般公式） |
| `03:42.97–04:52.20` | `Ch05MultivaluedRoots` | 复数极坐标与 $e^{i\theta} = e^{i(\theta+2k\pi)}$、$x^n=1$ 正 $n$ 边形单位根（$n=2$ 为对径点）、$w^n=z$ 闭合双叶/三叶有限重覆盖黎曼面与 $w$ 平面同步分支切换 |
| `04:52.20–05:39.97` | `Ch06RationalDivision` | 有理数除数 $\lambda = 3, 3/2$ 步长与顺序对比，既约分数 $\lambda = p/q$ 最小正周期为 $p$（非 $q$）及 $\lambda = 5/3$ 五角星闭合 |
| `05:39.97–06:33.20` | `Ch07aIrrationalPoints` | $\lambda = \sqrt{2}$ 真实迭代点列（$N = 1 \to 5 \to 10 \to 30 \to 100 \to 500$）与最大圆周间隙 $G_N$ 收缩、对比 $\sqrt{2}, \pi, \varphi$、反证法证明无重复性 |
| `06:33.20–07:42.13` | `Ch07bDensityAndSectors` | 明确区分无重复性与稠密性：抽屉原理构造微小有效旋转 $|(k_2 - k_1)\rho \bmod 1| < 1/M$；可数稠密点集 $\neq S^1$；$\lambda = \sqrt{2}$ 与 $5\sqrt{2}$ 扇形叠合与无穷次全圆覆盖 |
| `07:42.13–08:47.93` | `Ch08GrandSynthesis` | 整数 / 有理数 / 无理数三类除数对比总表、统一复幂 $z^{1/\lambda}$ 分支与覆盖投影总结、俯视回到 $k \in \mathbb Z$ 与单位圆 |
| `08:47.93–08:54.93` | 结束片尾 (`close`) | Remotion 结束片尾卡 |

---

## 三、Flexoki Dark 语义配色规范

| 数学对象 | 颜色名称与 Hex |
| --- | --- |
| 背景画布 | Flexoki Warm Black `#100F0F` |
| 悬浮信息卡背景 | `#181716` |
| 主文字与坐标圆周 | `#CECDC3`（高对比标题 `#FFFCF0`，辅助标注 `#878580`） |
| 原始角 $\alpha$ | 黄色 `#D0A215` |
| 分角后 $\beta$ 与第 I 象限扇形 | 青绿色 `#3AA99F`（半透明扇区填充与高光描边 `#5EC4BA`） |
| 正实轴与支割线 / 挖去原点 | 橙红色 `#D14D41` |
| 不同旋转层 $k \in \mathbb Z$ | 紫-蓝-青渐变层色 `#5E409D` → `#8B7EC8` → `#4E5BB5` → `#205EA6` → `#24837B` → `#3AA99F` → `#5CA9C7` |
| 投影辅助虚线 | 低透明度灰白 `#B7B5AC` |
| 最新投影点 | 明亮橙色 `#F28D35` |

---

## 四、目录结构与核心组件

```text
projects/2026-12-18-irrational-angle-division/
├── script.md               # 25 段分镜脚本、读法||字幕切分、配音与时长配置
├── math_models.py          # 共享数学引擎 (AngleCovering) 与 10+ 复用几何/曲面组件
├── test_math_models.py     # 8 项核心数学不变量与几何同伦单元测试
├── MATH_REVIEW.md          # 覆盖 13 项数学严谨性约束的独立审查记录
├── scenes.py               # 9 个与音频严格同步的 ManimGX 场景 (TimedScene / TimedThreeDScene)
├── compose_final.py        # 混合管线合成脚本（Remotion 片头片尾 + FFmpeg CFR + 双层无接缝 ASS 字幕）
├── render_cover.py         # 1920x1080 封面渲染脚本
├── README.md               # 本说明文档
├── build/                  # 中间产物（TTS 音频、timeline.json、Manim 片段、captions.ass；Git 忽略）
└── out/
    ├── 2026-12-18-irrational-angle-division.mp4
    ├── 2026-12-18-irrational-angle-division.srt
    └── cover.png
```

共享仓库扩展（默认 `light` 主题与原工作流完全向后兼容）：
- `manim_scenes/studio_style.py`：支持 `STUDIO_THEME=dark`、`TimedThreeDScene`（检查 `fixed_in_frame_mobjects` 的 `SAFE_BOTTOM`），以及 `play_line(..., max_dur=...)` 节奏上限控制。
- `remotion/`：支持 `theme: "dark"` 的片头卡与深色字幕样式。
- `scripts/studio.py` & `scripts/manim_render.py`：支持 `-j/--jobs` 并发 `inspect` / `manim` 渲染及 `math_models.py` 缓存哈希追踪。

---

## 五、完整复现步骤

在仓库根目录下依次执行：

```bash
# 1. 验证环境与依赖
./studio check

# 2. 运行数学模型与几何同伦单元测试（应全部通过 8/8）
.venv/bin/python projects/2026-12-18-irrational-angle-division/test_math_models.py

# 3. 合成旁白、时间轴 (build/timeline.json) 与混音 (-15 LUFS build/mix.wav)
./studio voice 2026-12-18-irrational-angle-division
./studio mix 2026-12-18-irrational-angle-division

# 4. 巡检全部 9 个 ManimGX 场景排版与安全线
./studio inspect 2026-12-18-irrational-angle-division -j 4

# 5. 渲染全部 9 个 1080p@30fps Manim 片段（4 核 CPU 建议 2 路并发）
./studio manim 2026-12-18-irrational-angle-division --force -j 2

# 6. 合成最终 1080p CFR MP4（含 Remotion 片头片尾、8 帧淡入淡出及卡拉 OK 字幕）
#    注：本机无头 Chrome 解码 <Video> 实测约 7.55 fps，故采用混合合成脚本 (~4.5 分钟)；
#    在配备硬件加速的桌面端也可直接运行 ./studio render 2026-12-18-irrational-angle-division
.venv/bin/python projects/2026-12-18-irrational-angle-division/compose_final.py

# 7. 生成 1920x1080 封面图
.venv/bin/python projects/2026-12-18-irrational-angle-division/render_cover.py
```
