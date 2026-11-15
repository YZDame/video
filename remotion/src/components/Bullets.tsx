import React from "react";
import { Chip, Fade } from "../lib";
import { C, SANS } from "../theme";
import type { SectionProps } from "../types";

/** 默认版式（段落没有 @manim/@card/@remotion 时）：标题 + 每句话说到时出现一张要点卡 */
export const Bullets: React.FC<SectionProps> = ({ sec, at }) => (
  <div style={{ position: "absolute", inset: 0, fontFamily: SANS }}>
    {sec.title && <Chip>{sec.title}</Chip>}
    <div style={{ position: "absolute", left: 200, right: 200, top: 220, display: "flex", flexDirection: "column", gap: 28 }}>
      {sec.lines.map((l, i) => (
        <Fade key={i} at={at(l.start)}>
          <div style={{ display: "flex", gap: 22, alignItems: "baseline", background: C.card, border: `1.5px solid ${C.border}`, borderRadius: 20, padding: "22px 34px", boxShadow: "0 6px 22px rgba(80,60,30,0.07)" }}>
            <div style={{ width: 14, height: 14, borderRadius: 7, background: C.coral, flex: "none", transform: "translateY(-4px)" }} />
            <div style={{ fontSize: 44, color: C.ink, lineHeight: 1.4 }}>{l.text}</div>
          </div>
        </Fade>
      ))}
    </div>
  </div>
);
