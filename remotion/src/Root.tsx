import React from "react";
import { Composition } from "remotion";
import { Main } from "./Main";
import type { Timeline } from "./types";

// 没传 --props 时 Studio 里显示的占位内容；正常用 ./studio preview 项目名 打开
const placeholder: Timeline = {
  name: "placeholder",
  title: "讲解视频模板",
  fps: 30,
  width: 1920,
  height: 1080,
  total: 4,
  total_frames: 120,
  caption: "plain",
  audio: null,
  clips: [],
  captions: [{ text: "运行 ./studio preview 项目名 载入真实项目", start: 0.5, end: 3.8, chars: null }],
  sections: [
    { id: "card", title: "", kind: "card", start: 0, dur: 4, vstart: 0, vend: 4, manim: null, remotion: null, card: { main: "讲解视频模板", sub: "ManimGX × Remotion × MiniMax" }, lines: [] },
  ],
};

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Explainer"
    component={Main as unknown as React.FC<Record<string, unknown>>}
    durationInFrames={120}
    fps={30}
    width={1920}
    height={1080}
    defaultProps={placeholder as unknown as Record<string, unknown>}
    calculateMetadata={({ props }) => {
      const p = props as unknown as Timeline;
      return { durationInFrames: Math.max(1, p.total_frames), fps: p.fps, width: p.width, height: p.height };
    }}
  />
);
