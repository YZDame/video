import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { SERIF } from "../theme";
import type { Chapter } from "../types";

/**
 * 全宽底部章节分段进度条（参考视频章节条样式）：
 * - 片头/片尾区间外自动隐藏
 * - 全局进度从左向右扫过整条进度栏（已播 #1D4B63 / 未播 #2A2F3A）
 * - 各章节按真实时长等比例分段，中间以 2px 垂直竖线分隔，标题居中显示
 */
export const ChapterBar: React.FC<{ chapters: Chapter[] }> = ({ chapters }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!chapters.length) return null;
  const t = frame / fps;
  const firstStart = chapters[0].start;
  const lastEnd = chapters[chapters.length - 1].end;
  if (t < firstStart || t >= lastEnd) return null;

  const totalSpan = Math.max(1e-3, lastEnd - firstStart);
  const globalPct = Math.max(0, Math.min(1, (t - firstStart) / totalSpan)) * 100;
  const activeIdx = chapters.findIndex((c) => t >= c.start && t < c.end);

  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: 0,
        height: 48,
        background: "rgba(42, 47, 58, 0.94)",
        borderTop: "1px solid rgba(255, 255, 255, 0.22)",
        pointerEvents: "none",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          bottom: 0,
          width: `${globalPct}%`,
          background: "rgba(29, 75, 99, 0.96)",
        }}
      />
      <div
        style={{
          position: "relative",
          width: "100%",
          height: "100%",
          display: "flex",
          alignItems: "center",
        }}
      >
        {chapters.map((ch, idx) => {
          const segDur = Math.max(1e-3, ch.end - ch.start);
          const isActive = idx === (activeIdx >= 0 ? activeIdx : chapters.length - 1);
          return (
            <div
              key={idx}
              style={{
                flex: segDur / totalSpan,
                height: "100%",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                borderLeft: idx > 0 ? "2px solid rgba(255, 255, 255, 0.78)" : "none",
                fontFamily: SERIF,
                fontSize: 22,
                fontWeight: isActive ? 700 : 500,
                color: isActive ? "#FFFFFF" : "#D2D7E0",
                letterSpacing: 1,
                textShadow: "0 1px 4px rgba(0,0,0,0.85)",
                whiteSpace: "nowrap",
                overflow: "hidden",
                padding: "0 8px",
              }}
            >
              {ch.title}
            </div>
          );
        })}
      </div>
    </div>
  );
};
