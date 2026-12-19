// 和 scripts/timeline.py 生成的 build/timeline.json 一一对应
export type Line = { text: string; start: number; end: number };
export type Section = {
  id: string;
  title: string;
  kind: "manim" | "card" | "remotion" | "bullets";
  start: number; // 配音开始（秒）
  dur: number; // 配音时长
  vstart: number; // 画面开始
  vend: number; // 画面结束
  manim: string | null;
  remotion: string | null;
  card: { main: string; sub: string } | null;
  lines: Line[];
};
export type Clip = { scene: string; src: string; start: number; dur: number; sections: string[] };
export type Cue = { text: string; start: number; end: number; chars: number[] | null };
export type Chapter = { title: string; start: number; end: number };
export type Timeline = {
  name: string;
  title: string;
  fps: number;
  width: number;
  height: number;
  total: number;
  total_frames: number;
  caption: "karaoke" | "plain" | "none";
  theme?: "light" | "dark" | "3b1b";
  chapter_bar?: boolean;
  chapters?: Chapter[];
  audio: string | null;
  sections: Section[];
  clips: Clip[];
  captions: Cue[];
};
/** 每个段落组件拿到的参数：sec = 段落数据，at(秒) = 绝对时间 → 段内帧号 */
export type SectionProps = { sec: Section; at: (abs: number) => number; theme?: "light" | "dark" | "3b1b" };
