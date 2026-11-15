import React from "react";
import { useCurrentFrame } from "remotion";
import { appear, Chip } from "../lib";
import { C, SERIF } from "../theme";
import type { SectionProps } from "../types";

/**
 * 自己写的 Remotion 画面放这里，script.md 里用 “@remotion 名字” 调用。
 * 参数：sec（段落数据，sec.lines 是每句话和时间），at(秒) 把绝对时间换成段内帧号。
 */
const BigIdea: React.FC<SectionProps> = ({ sec, at }) => {
  const f = useCurrentFrame();
  const last = sec.lines[sec.lines.length - 1];
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      {sec.title && <Chip>{sec.title}</Chip>}
      <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ fontFamily: SERIF, fontSize: 84, color: C.ink, opacity: appear(f, at(last?.start ?? sec.start)), borderBottom: `6px solid ${C.coral}`, paddingBottom: 12 }}>
          {last?.text}
        </div>
      </div>
    </div>
  );
};

export const CUSTOM: Record<string, React.FC<SectionProps>> = { BigIdea };
