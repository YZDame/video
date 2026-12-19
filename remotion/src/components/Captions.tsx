import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { appear } from "../lib";
import { palette, SANS, SERIF } from "../theme";
import type { Cue } from "../types";

/**
 * 底部字幕。mode="karaoke" 时按逐字时间戳把已经读到的字点亮；
 * 读法和字幕不一致的句子（script.md 里用 “读法 || 字幕” 写的）自动退回整句显示。
 */
export const Captions: React.FC<{ cues: Cue[]; mode: "karaoke" | "plain"; theme?: "light" | "dark" | "3b1b" }> = ({
  cues,
  mode,
  theme,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const cue = cues.find((c) => t >= c.start - 0.05 && t < c.end);
  if (!cue) return null;
  const is3b1b = theme === "3b1b";
  const isDark = theme === "dark";
  const colors = palette(theme);
  const local = frame - Math.round(cue.start * fps);
  const o = Math.min(appear(local, -2, 5), 1 - appear(frame, Math.round(cue.end * fps) - 4, 4));
  const karaoke = !is3b1b && mode === "karaoke" && cue.chars && cue.chars.length === cue.text.length;
  if (is3b1b) {
    return (
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 62, display: "flex", justifyContent: "center", opacity: o }}>
        <div
          style={{
            maxWidth: 1640,
            fontFamily: SERIF,
            fontSize: 44,
            fontWeight: 500,
            lineHeight: 1.35,
            color: "#F5F5F5",
            background: "transparent",
            border: "none",
            padding: "4px 20px",
            textAlign: "center",
            textShadow: "0 2px 10px rgba(0,0,0,0.95), 0 0 24px rgba(0,0,0,0.85)",
            letterSpacing: 1,
          }}
        >
          {cue.text}
        </div>
      </div>
    );
  }
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: isDark ? 40 : 56, display: "flex", justifyContent: "center", opacity: o }}>
      <div
        style={{
          maxWidth: 1640,
          fontFamily: SANS,
          fontSize: isDark ? 42 : 46,
          fontWeight: 500,
          lineHeight: 1.35,
          color: colors.inkBright,
          background: isDark ? "rgba(24,23,22,0.88)" : "rgba(250,249,245,0.94)",
          border: `1px solid ${colors.border}`,
          padding: isDark ? "8px 30px" : "10px 34px",
          borderRadius: isDark ? 12 : 16,
          textAlign: "center",
          boxShadow: isDark ? "0 6px 24px rgba(0,0,0,0.45)" : "0 6px 20px rgba(80,60,30,0.10)",
          letterSpacing: 1,
        }}
      >
        {karaoke
          ? [...cue.text].map((ch, i) => (
              <span
                key={i}
                style={{
                  color: t >= cue.chars![i] ? colors.inkBright : isDark ? "#6F6E69" : "#B3ADA2",
                  transition: "none",
                }}
              >
                {ch}
              </span>
            ))
          : cue.text}
      </div>
    </div>
  );
};
