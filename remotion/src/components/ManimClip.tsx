import React from "react";
import { staticFile, useCurrentFrame } from "remotion";
import { Video } from "@remotion/media";
import { appear } from "../lib";

/** Manim 片段槽位：全屏铺满（背景色和 Remotion 一致），首尾淡入淡出 */
export const ManimClip: React.FC<{ src: string; frames: number; fade?: number }> = ({ src, frames, fade = 8 }) => {
  const f = useCurrentFrame();
  const o = Math.min(appear(f, 0, fade), 1 - appear(f, frames - fade, fade));
  return (
    <div style={{ position: "absolute", inset: 0, opacity: o }}>
      <Video src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </div>
  );
};
