import React from "react";
import { AbsoluteFill, Sequence, staticFile } from "remotion";
import { Audio } from "@remotion/media";
import { Bullets } from "./components/Bullets";
import { Captions } from "./components/Captions";
import { ChapterBar } from "./components/ChapterBar";
import { ManimClip } from "./components/ManimClip";
import { TitleCard } from "./components/TitleCard";
import { CUSTOM } from "./custom";
import { Paper, SceneFade } from "./lib";
import { palette, SANS, SERIF } from "./theme";
import type { SectionProps, Timeline } from "./types";

export const Main: React.FC<Timeline> = (tl) => {
  const fps = tl.fps;
  const fr = (t: number) => Math.round(t * fps);
  const colors = palette(tl.theme);
  const isLight = !tl.theme || tl.theme === "light";
  const font = tl.theme === "3b1b" ? SERIF : SANS;
  return (
    <AbsoluteFill style={{ background: colors.bg, fontFamily: font }}>
      {tl.sections
        .filter((s) => s.kind !== "manim")
        .map((s) => {
          const from = fr(s.vstart);
          const dur = Math.max(1, fr(s.vend) - from);
          const at = (abs: number) => fr(abs) - from;
          const Comp: React.FC<SectionProps> =
            s.kind === "card" ? TitleCard : s.kind === "remotion" ? (CUSTOM[s.remotion ?? ""] ?? Bullets) : Bullets;
          return (
            <Sequence key={s.id} name={s.id} from={from} durationInFrames={dur} premountFor={30}>
              <SceneFade dur={dur}>
                <Comp sec={s} at={at} theme={tl.theme} />
              </SceneFade>
            </Sequence>
          );
        })}
      {tl.clips.map((c) => {
        const from = fr(c.start);
        const dur = Math.max(1, fr(c.start + c.dur) - from);
        return (
          <Sequence key={c.scene} name={`manim:${c.scene}`} from={from} durationInFrames={dur} premountFor={30}>
            <ManimClip src={c.src} frames={dur} />
          </Sequence>
        );
      })}
      {isLight && <Paper />}
      {tl.chapter_bar && tl.chapters && tl.chapters.length > 0 && <ChapterBar chapters={tl.chapters} />}
      {tl.caption !== "none" && <Captions cues={tl.captions} mode={tl.caption} theme={tl.theme} />}
      {tl.audio && <Audio src={staticFile(tl.audio)} />}
    </AbsoluteFill>
  );
};
