import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { appear } from "../lib";
import { C, SANS } from "../theme";
import type { Cue } from "../types";

/**
 * 底部字幕。mode="karaoke" 时按 MiniMax 逐字时间戳把已经读到的字点亮；
 * 读法和字幕不一致的句子（script.md 里用 “读法 || 字幕” 写的）自动退回整句显示。
 */
export const Captions: React.FC<{ cues: Cue[]; mode: "karaoke" | "plain" }> = ({ cues, mode }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const cue = cues.find((c) => t >= c.start - 0.05 && t < c.end);
  if (!cue) return null;
  const local = frame - Math.round(cue.start * fps);
  const o = Math.min(appear(local, -2, 5), 1 - appear(frame, Math.round(cue.end * fps) - 4, 4));
  const karaoke = mode === "karaoke" && cue.chars && cue.chars.length === cue.text.length;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 56, display: "flex", justifyContent: "center", opacity: o }}>
      <div
        style={{
          maxWidth: 1640,
          fontFamily: SANS,
          fontSize: 46,
          fontWeight: 500,
          lineHeight: 1.35,
          color: C.ink,
          background: "rgba(250,249,245,0.94)",
          border: `1.5px solid ${C.border}`,
          padding: "10px 34px",
          borderRadius: 16,
          textAlign: "center",
          boxShadow: "0 6px 20px rgba(80,60,30,0.10)",
          letterSpacing: 1,
        }}
      >
        {karaoke
          ? [...cue.text].map((ch, i) => (
              <span key={i} style={{ color: t >= cue.chars![i] ? C.ink : "#B3ADA2", transition: "none" }}>
                {ch}
              </span>
            ))
          : cue.text}
      </div>
    </div>
  );
};
