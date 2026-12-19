import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { DESIGN_TOKENS } from "../design/tokens";

interface StatCalloutProps {
  text: string;
  accentColor: string;
  isShorts: boolean;
}

export const StatCallout: React.FC<StatCalloutProps> = ({
  text,
  accentColor,
  isShorts,
}) => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const uiScale = width / (isShorts ? 1080 : 1920);

  const pop = spring({
    frame,
    fps,
    config: { damping: 12, stiffness: 200 },
  });
  const opacity = interpolate(frame, [0, 8], [0, 1], {
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        top: isShorts
          ? DESIGN_TOKENS.safeZone.shortsCalloutTop
          : DESIGN_TOKENS.safeZone.longCalloutTop,
        left: "50%",
        transform: `translate(-50%, 0) scale(${0.85 + 0.15 * pop})`,
        opacity,
        padding: `${Math.round(10 * uiScale)}px ${Math.round(24 * uiScale)}px`,
        backgroundColor: "rgba(6, 9, 19, 0.84)",
        border: `2px solid ${accentColor}`,
        borderRadius: "999px",
        maxWidth: "86%",
        boxShadow: `0 0 24px ${accentColor}55, 0 8px 20px rgba(0,0,0,0.6)`,
        pointerEvents: "none",
      }}
    >
      <span
        style={{
          fontFamily: "Inter, system-ui, sans-serif",
          fontWeight: 900,
          fontSize: Math.round((isShorts ? 34 : 30) * uiScale),
          letterSpacing: "0.08em",
          color: accentColor,
          textTransform: "uppercase",
          whiteSpace: "nowrap",
        }}
      >
        {text}
      </span>
    </div>
  );
};
