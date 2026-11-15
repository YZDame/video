import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { appear, ease } from "../lib";
import { C, SANS, SERIF } from "../theme";
import type { SectionProps } from "../types";

/** @card 主标题 | 副标题 */
export const TitleCard: React.FC<SectionProps> = ({ sec }) => {
  const f = useCurrentFrame();
  const main = sec.card?.main ?? sec.title;
  const sub = sec.card?.sub ?? "";
  const w = interpolate(f, [10, 40], [0, 220], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 34 }}>
      <div style={{ fontFamily: SERIF, fontSize: 92, fontWeight: 700, color: C.ink, letterSpacing: 4, opacity: appear(f, 0, 18), transform: `translateY(${(1 - appear(f, 0, 22)) * 30}px)` }}>
        {main}
      </div>
      <div style={{ width: w, height: 6, borderRadius: 3, background: C.coral }} />
      {sub && (
        <div style={{ fontFamily: SANS, fontSize: 44, color: C.ink2, letterSpacing: 2, opacity: appear(f, 14, 18) }}>{sub}</div>
      )}
    </div>
  );
};
