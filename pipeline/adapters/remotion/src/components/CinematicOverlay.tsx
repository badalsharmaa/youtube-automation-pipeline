import React from "react";
import { AbsoluteFill, random, useCurrentFrame, useVideoConfig } from "remotion";

interface CinematicOverlayProps {
  accentColor: string;
  totalDurationSec: number;
}

const PARTICLE_COUNT = 22;

export const CinematicOverlay: React.FC<CinematicOverlayProps> = ({
  accentColor,
  totalDurationSec,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const totalFrames = Math.max(1, Math.round(totalDurationSec * fps));
  const progressPct = Math.min(100, (frame / totalFrames) * 100);

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {/* Floating ambient particles for continuous micro-motion */}
      {Array.from({ length: PARTICLE_COUNT }).map((_, i) => {
        const baseX = random(`px-${i}`) * width;
        const baseY = random(`py-${i}`) * height;
        const speedY = 0.4 + random(`sy-${i}`) * 0.9;
        const size = 2 + random(`sz-${i}`) * 4;
        const y = (baseY - frame * speedY + height * 4) % height;
        const x = baseX + Math.sin(frame * 0.03 + i) * 14;
        const alpha = 0.18 + random(`al-${i}`) * 0.35;

        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x,
              top: y,
              width: size,
              height: size,
              borderRadius: "50%",
              backgroundColor: i % 3 === 0 ? accentColor : "#FFFFFF",
              opacity: alpha,
              boxShadow: `0 0 ${size * 2}px ${accentColor}`,
            }}
          />
        );
      })}

      {/* Sleek retention progress bar at top */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          height: 6,
          backgroundColor: "rgba(255, 255, 255, 0.12)",
        }}
      >
        <div
          style={{
            height: "100%",
            width: `${progressPct}%`,
            backgroundColor: accentColor,
            boxShadow: `0 0 12px ${accentColor}`,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
