// 暖色浅底主题（Anthropic / Claude 风格）。和 manim_scenes/studio_style.py 保持一致。
export const C = {
  bg: "#F5F0E8", // 奶油底色（Manim 片段同色）
  paper: "#FAF9F5",
  card: "#FFFDF8",
  ink: "#141413",
  inkBright: "#141413",
  ink2: "#3D3A33",
  dim: "#8A8478",
  sand: "#E3DACC",
  coral: "#D97757",
  terra: "#C15F3C",
  teal: "#3F7F92",
  sage: "#5E7D4E",
  berry: "#B4453A",
  gold: "#C8963E",
  border: "rgba(20,20,19,0.12)",
};

// Flexoki Dark 深底主题，与 studio_style.py dark 模式保持一致
export const DARK_C: typeof C = {
  bg: "#100F0F",
  paper: "#1C1B1A",
  card: "#282726",
  ink: "#CECDC3",
  inkBright: "#F2F0E5",
  ink2: "#878580",
  dim: "#575653",
  sand: "#282726",
  coral: "#D14D41",
  terra: "#F28D35",
  teal: "#3AA99F",
  sage: "#879A39",
  berry: "#D14D41",
  gold: "#D0A215",
  border: "rgba(206,205,195,0.14)",
};

export const palette = (theme?: "light" | "dark") => (theme === "dark" ? DARK_C : C);

// Mac 上优先用苹方 / 宋体，其他机器退回 Noto CJK
export const SANS = "'Noto Sans CJK SC','PingFang SC','Noto Sans SC','Hiragino Sans GB',sans-serif";
export const SERIF = "'Noto Serif CJK SC','Songti SC','Noto Serif SC','STSong',serif";
export const MONO = "'SF Mono','Menlo','DejaVu Sans Mono',monospace";
