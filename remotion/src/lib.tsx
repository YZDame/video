import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { C } from "./theme";

export const ease = Easing.bezier(0.22, 1, 0.36, 1);
export const appear = (frame: number, start: number, dur = 15) =>
  interpolate(frame, [start, start + dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });

/** 整段淡入淡出 */
export const SceneFade: React.FC<{ dur: number; edge?: number; children: React.ReactNode }> = ({ dur, edge = 10, children }) => {
  const f = useCurrentFrame();
  const o = Math.min(appear(f, 0, edge), 1 - appear(f, dur - edge, edge));
  return <div style={{ position: "absolute", inset: 0, opacity: o }}>{children}</div>;
};

/** 在第 at 帧淡入并上移出现 */
export const Fade: React.FC<{ at: number; out?: number; dy?: number; style?: React.CSSProperties; children: React.ReactNode }> = ({
  at,
  out,
  dy = 24,
  style,
  children,
}) => {
  const f = useCurrentFrame();
  let o = appear(f, at, 14);
  if (out !== undefined) o = Math.min(o, 1 - appear(f, out, 12));
  return <div style={{ opacity: o, transform: `translateY(${(1 - appear(f, at, 18)) * dy}px)`, ...style }}>{children}</div>;
};

/** 纸张纹理：盖在所有画面（包括 Manim 片段）上方，让两者质感统一 */
export const Paper: React.FC = () => (
  <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: 0.28, mixBlendMode: "multiply", pointerEvents: "none" }}>
    <filter id="paper">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={7} />
      <feColorMatrix type="matrix" values="0 0 0 0 0.55  0 0 0 0 0.48  0 0 0 0 0.38  0 0 0 0.16 0" />
    </filter>
    <rect width={1920} height={1080} filter="url(#paper)" />
  </svg>
);

/** 左上角的段落标题 */
export const Chip: React.FC<{ children: React.ReactNode; color?: string }> = ({ children, color = C.terra }) => {
  const f = useCurrentFrame();
  const o = appear(f, 4, 14);
  return (
    <div style={{ position: "absolute", left: 96, top: 72, opacity: o, transform: `translateX(${(1 - o) * -30}px)`, display: "flex", alignItems: "center", gap: 16 }}>
      <div style={{ width: 8, height: 40, background: color, borderRadius: 4 }} />
      <div style={{ fontFamily: "inherit", fontSize: 40, fontWeight: 700, color, letterSpacing: 2 }}>{children}</div>
    </div>
  );
};
