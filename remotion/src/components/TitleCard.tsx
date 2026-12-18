import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { appear, ease } from "../lib";
import { palette, SANS, SERIF } from "../theme";
import type { SectionProps } from "../types";

/** @card 主标题 | 副标题 */
export const TitleCard: React.FC<SectionProps> = ({ sec, theme }) => {
  const f = useCurrentFrame();
  const colors = palette(theme);
  const isDark = theme === "dark";
  const main = sec.card?.main ?? sec.title;
  const sub = sec.card?.sub ?? "";
  const w = interpolate(f, [8, 38], [0, isDark ? 280 : 220], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: ease,
  });
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 32 }}>
      {isDark && (
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: 0.14 }}>
          <circle cx={960} cy={540} r={340} fill="none" stroke={colors.teal} strokeWidth={1.2} strokeDasharray="6 10" />
          <circle cx={960} cy={540} r={440} fill="none" stroke={colors.gold} strokeWidth={1} strokeOpacity={0.6} />
          <line x1={420} y1={540} x2={1500} y2={540} stroke={colors.dim} strokeWidth={1} strokeOpacity={0.45} />
          <line x1={960} y1={180} x2={960} y2={900} stroke={colors.dim} strokeWidth={1} strokeOpacity={0.45} />
        </svg>
      )}
      <div
        style={{
          fontFamily: isDark ? SANS : SERIF,
          fontSize: isDark ? 82 : 92,
          fontWeight: 700,
          color: colors.inkBright,
          letterSpacing: isDark ? 3 : 4,
          textAlign: "center",
          maxWidth: 1580,
          opacity: appear(f, 0, 18),
          transform: `translateY(${(1 - appear(f, 0, 22)) * 26}px)`,
        }}
      >
        {main}
      </div>
      <div
        style={{
          width: w,
          height: isDark ? 4 : 6,
          borderRadius: 3,
          background: isDark ? `linear-gradient(90deg, ${colors.gold}, ${colors.teal})` : colors.coral,
        }}
      />
      {sub && (
        <div
          style={{
            fontFamily: SANS,
            fontSize: isDark ? 40 : 44,
            color: isDark ? "#B7B5AC" : colors.ink2,
            letterSpacing: 3,
            textAlign: "center",
            maxWidth: 1400,
            opacity: appear(f, 14, 18),
          }}
        >
          {sub}
        </div>
      )}
    </div>
  );
};
