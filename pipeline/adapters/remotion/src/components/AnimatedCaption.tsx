import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { DESIGN_TOKENS } from "../design/tokens";
import { WordTimestampProp } from "../types";

interface AnimatedCaptionProps {
  words: WordTimestampProp[];
  accentColor: string;
  isShorts: boolean;
}

export const AnimatedCaption: React.FC<AnimatedCaptionProps> = ({
  words,
  accentColor,
  isShorts,
}) => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const uiScale = width / (isShorts ? 1080 : 1920);
  const currentSec = frame / fps;

  // Find active word, or fall back to most recent word within 0.25s so captions don't flicker
  let activeIdx = words.findIndex(
    (w) => currentSec >= w.startSec && currentSec <= w.endSec
  );
  if (activeIdx === -1) {
    activeIdx = words.findIndex(
      (w) => currentSec >= w.startSec && currentSec <= w.endSec + 0.25
    );
  }
  if (activeIdx === -1) return null;

  const chunkSize = DESIGN_TOKENS.caption.wordsPerChunk;
  const chunkStart = Math.floor(activeIdx / chunkSize) * chunkSize;
  const windowWords = words.slice(chunkStart, chunkStart + chunkSize);

  return (
    <div
      style={{
        position: "absolute",
        bottom: isShorts
          ? DESIGN_TOKENS.safeZone.shortsCaptionBottom
          : DESIGN_TOKENS.safeZone.longCaptionBottom,
        left: DESIGN_TOKENS.safeZone.horizontalInset,
        right: DESIGN_TOKENS.safeZone.horizontalInset,
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        flexWrap: "wrap",
        columnGap: "18px",
        rowGap: "8px",
        padding: "14px 24px",
        backgroundColor: "rgba(6, 9, 19, 0.80)",
        border: `2px solid ${accentColor}44`,
        borderRadius: "18px",
        boxShadow: "0 10px 30px rgba(0, 0, 0, 0.65)",
      }}
    >
      {windowWords.map((w, idx) => {
        const isActive = chunkStart + idx === activeIdx;
        return (
          <span
            key={`${w.word}-${w.startSec}-${idx}`}
            style={{
              display: "inline-block",
              marginRight: idx < windowWords.length - 1 ? `${Math.round(16 * uiScale)}px` : "0px",
              padding: "2px 4px",
              fontFamily: "Inter, system-ui, sans-serif",
              fontWeight: 900,
              fontSize: Math.round((isShorts ? 54 : 46) * uiScale),
              letterSpacing: "0.02em",
              color: isActive ? accentColor : "#F8FAFC",
              textShadow: isActive
                ? `0 0 18px ${accentColor}88, 0 3px 10px rgba(0,0,0,0.95)`
                : "0 3px 10px rgba(0,0,0,0.95)",
              transform: isActive ? "scale(1.1)" : "scale(1)",
            }}
          >
            {w.word.toUpperCase()}
          </span>
        );
      })}
    </div>
  );
};
