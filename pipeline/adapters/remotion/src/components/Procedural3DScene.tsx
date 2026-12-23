import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { CHANNEL_THEMES } from "../design/tokens";

export type ProceduralPreset =
  | "globe"
  | "solar_orbits"
  | "timeline_tunnel"
  | "bar_chart_3d";

const PRESETS: ProceduralPreset[] = [
  "globe",
  "solar_orbits",
  "timeline_tunnel",
  "bar_chart_3d",
];

interface Procedural3DSceneProps {
  themeName: "cosmic" | "untold";
  sceneIndex: number;
  presetHint?: string | null;
}

function resolvePreset(hint: string | null | undefined, idx: number): ProceduralPreset {
  if (hint) {
    for (const p of PRESETS) {
      if (hint.includes(p)) return p;
    }
  }
  return PRESETS[idx % PRESETS.length];
}

/**
 * Pure-SVG 3D mathematical projection with 4 reusable presets:
 * - globe: rotating 3D wireframe globe + orbital satellite
 * - solar_orbits: multi-ring 3D planetary/atomic orbital system
 * - timeline_tunnel: 3D perspective concentric rings flying toward camera
 * - bar_chart_3d: animated isometric 3D rising data pillars
 */
export const Procedural3DScene: React.FC<Procedural3DSceneProps> = ({
  themeName,
  sceneIndex,
  presetHint,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const theme =
    themeName === "untold"
      ? CHANNEL_THEMES.UntoldEmpires
      : CHANNEL_THEMES.CosmicWhatIf;

  const preset = resolvePreset(presetHint, sceneIndex);
  const cx = width / 2;
  const cy = height * 0.46;
  const radius = Math.min(width, height) * 0.28;
  const rotY = frame * 0.025 + sceneIndex * 0.8;
  const tiltX = 0.35;

  const project = (x: number, y: number, z: number) => {
    const cosY = Math.cos(rotY);
    const sinY = Math.sin(rotY);
    const x1 = x * cosY - z * sinY;
    const z1 = x * sinY + z * cosY;

    const cosX = Math.cos(tiltX);
    const sinX = Math.sin(tiltX);
    const y2 = y * cosX - z1 * sinX;
    const z2 = y * sinX + z1 * cosX;

    const perspective = 3.2 / (3.2 - z2);
    return {
      sx: cx + x1 * radius * perspective,
      sy: cy + y2 * radius * perspective,
    };
  };

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 50% 45%, ${theme.accentColor}22 0%, ${theme.bgColor} 72%)`,
      }}
    >
      <svg width={width} height={height} style={{ position: "absolute", inset: 0 }}>
        {preset === "timeline_tunnel" ? (
          Array.from({ length: 8 }).map((_, i) => {
            const zProgress = ((frame * 0.025 + i / 8) % 1);
            const r = radius * (0.2 + zProgress * 1.9);
            const alpha = Math.sin(zProgress * Math.PI) * 0.65;
            return (
              <rect
                key={`tun-${i}`}
                x={cx - r}
                y={cy - r * 0.72}
                width={r * 2}
                height={r * 1.44}
                rx={24}
                fill="none"
                stroke={i % 2 === 0 ? theme.accentColor : theme.textColor}
                strokeOpacity={alpha}
                strokeWidth={2.5}
                transform={`rotate(${(frame * 0.4 + i * 6) % 360} ${cx} ${cy})`}
              />
            );
          })
        ) : preset === "bar_chart_3d" ? (
          [0.32, 0.48, 0.62, 0.85, 0.95].map((targetH, i) => {
            const grow = Math.min(1, (frame + 6) / (18 + i * 5));
            const barW = radius * 0.28;
            const barH = radius * 1.5 * targetH * grow;
            const bx = cx + (i - 2) * (barW * 1.38) - barW / 2;
            const by = cy + radius * 0.7 - barH;
            return (
              <g key={`bar-${i}`}>
                <rect
                  x={bx}
                  y={by}
                  width={barW}
                  height={barH}
                  rx={6}
                  fill={theme.accentColor}
                  fillOpacity={0.25 + i * 0.12}
                  stroke={theme.accentColor}
                  strokeWidth={2}
                />
                {/* Isometric top cap */}
                <polygon
                  points={`${bx},${by} ${bx + 12},${by - 12} ${bx + barW + 12},${by - 12} ${bx + barW},${by}`}
                  fill={theme.accentColor}
                  fillOpacity={0.65}
                />
              </g>
            );
          })
        ) : preset === "solar_orbits" ? (
          <>
            <circle cx={cx} cy={cy} r={26} fill={theme.accentColor} opacity={0.9} />
            <circle cx={cx} cy={cy} r={46} fill={theme.accentColor} opacity={0.22} />
            {[0.55, 0.9, 1.25, 1.58].map((mult, i) => {
              const rx = radius * mult;
              const ry = rx * 0.42;
              const ang = frame * (0.045 - i * 0.008) + i * 1.4;
              const px = cx + Math.cos(ang) * rx;
              const py = cy + Math.sin(ang) * ry;
              return (
                <g key={`orb-${i}`} transform={`rotate(${-18 + i * 12} ${cx} ${cy})`}>
                  <ellipse
                    cx={cx}
                    cy={cy}
                    rx={rx}
                    ry={ry}
                    fill="none"
                    stroke={theme.accentColor}
                    strokeOpacity={0.32}
                    strokeWidth={1.6}
                  />
                  <circle cx={px} cy={py} r={8 + (i % 2) * 3} fill={theme.textColor} />
                </g>
              );
            })}
          </>
        ) : (
          /* Default: rotating 3D wireframe globe */
          <>
            {Array.from({ length: 8 }).map((_, m) => {
              const phi = (m / 8) * Math.PI * 2;
              const pts: string[] = [];
              for (let s = 0; s <= 28; s++) {
                const theta = (s / 28) * Math.PI;
                const p = project(
                  Math.sin(theta) * Math.cos(phi),
                  Math.cos(theta),
                  Math.sin(theta) * Math.sin(phi)
                );
                pts.push(`${s === 0 ? "M" : "L"}${p.sx.toFixed(1)},${p.sy.toFixed(1)}`);
              }
              return (
                <path
                  key={`m-${m}`}
                  d={pts.join(" ")}
                  fill="none"
                  stroke={theme.accentColor}
                  strokeOpacity={0.38}
                  strokeWidth={1.6}
                />
              );
            })}
            {Array.from({ length: 4 }).map((_, pr) => {
              const theta = ((pr + 1) / 5) * Math.PI;
              const pts: string[] = [];
              for (let s = 0; s <= 28; s++) {
                const phi = (s / 28) * Math.PI * 2;
                const p = project(
                  Math.sin(theta) * Math.cos(phi),
                  Math.cos(theta),
                  Math.sin(theta) * Math.sin(phi)
                );
                pts.push(`${s === 0 ? "M" : "L"}${p.sx.toFixed(1)},${p.sy.toFixed(1)}`);
              }
              return (
                <path
                  key={`p-${pr}`}
                  d={pts.join(" ")}
                  fill="none"
                  stroke={theme.textColor}
                  strokeOpacity={0.22}
                  strokeWidth={1.3}
                />
              );
            })}
            {(() => {
              const sat = project(
                Math.cos(frame * 0.06) * 1.45,
                Math.sin(frame * 0.03) * 0.35,
                Math.sin(frame * 0.06) * 1.45
              );
              return (
                <>
                  <circle cx={sat.sx} cy={sat.sy} r={8} fill={theme.accentColor} opacity={0.95} />
                  <circle cx={sat.sx} cy={sat.sy} r={18} fill={theme.accentColor} opacity={0.25} />
                </>
              );
            })()}
          </>
        )}
      </svg>
    </AbsoluteFill>
  );
};
