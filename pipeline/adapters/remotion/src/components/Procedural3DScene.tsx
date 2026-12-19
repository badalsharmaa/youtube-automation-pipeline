import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { CHANNEL_THEMES } from "../design/tokens";

interface Procedural3DSceneProps {
  themeName: "cosmic" | "untold";
  sceneIndex: number;
}

/**
 * Pure-SVG 3D mathematical projection (rotating wireframe globe + orbital rings + perspective grid).
 * Zero WebGL/SwiftShader overhead — renders deterministically at native 2D speed.
 */
export const Procedural3DScene: React.FC<Procedural3DSceneProps> = ({
  themeName,
  sceneIndex,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const theme =
    themeName === "untold"
      ? CHANNEL_THEMES.UntoldEmpires
      : CHANNEL_THEMES.CosmicWhatIf;

  const cx = width / 2;
  const cy = height * 0.46;
  const radius = Math.min(width, height) * 0.28;
  const rotY = frame * 0.025 + sceneIndex * 0.8;
  const tiltX = 0.35;

  // Project 3D sphere points (latitude/longitude rings) into 2D screen space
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
      depth: z2,
    };
  };

  const meridians = 8;
  const parallels = 5;
  const steps = 28;

  const meridianPaths: string[] = [];
  for (let m = 0; m < meridians; m++) {
    const phi = (m / meridians) * Math.PI * 2;
    const pts: string[] = [];
    for (let s = 0; s <= steps; s++) {
      const theta = (s / steps) * Math.PI;
      const x = Math.sin(theta) * Math.cos(phi);
      const y = Math.cos(theta);
      const z = Math.sin(theta) * Math.sin(phi);
      const p = project(x, y, z);
      pts.push(`${s === 0 ? "M" : "L"}${p.sx.toFixed(1)},${p.sy.toFixed(1)}`);
    }
    meridianPaths.push(pts.join(" "));
  }

  const parallelPaths: string[] = [];
  for (let pr = 1; pr < parallels; pr++) {
    const theta = (pr / parallels) * Math.PI;
    const pts: string[] = [];
    for (let s = 0; s <= steps; s++) {
      const phi = (s / steps) * Math.PI * 2;
      const x = Math.sin(theta) * Math.cos(phi);
      const y = Math.cos(theta);
      const z = Math.sin(theta) * Math.sin(phi);
      const p = project(x, y, z);
      pts.push(`${s === 0 ? "M" : "L"}${p.sx.toFixed(1)},${p.sy.toFixed(1)}`);
    }
    parallelPaths.push(pts.join(" "));
  }

  // Orbiting satellite node
  const satAngle = frame * 0.06;
  const sat = project(
    Math.cos(satAngle) * 1.45,
    Math.sin(satAngle * 0.5) * 0.35,
    Math.sin(satAngle) * 1.45
  );

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 50% 45%, ${theme.accentColor}22 0%, ${theme.bgColor} 70%)`,
      }}
    >
      <svg width={width} height={height} style={{ position: "absolute", inset: 0 }}>
        {/* Outer orbital ring */}
        <ellipse
          cx={cx}
          cy={cy}
          rx={radius * 1.45}
          ry={radius * 0.42}
          fill="none"
          stroke={theme.accentColor}
          strokeOpacity={0.35}
          strokeWidth={2}
          strokeDasharray="10 8"
          transform={`rotate(${-14 + Math.sin(frame * 0.02) * 4} ${cx} ${cy})`}
        />
        {/* 3D Globe meridians & parallels */}
        {meridianPaths.map((d, idx) => (
          <path
            key={`m-${idx}`}
            d={d}
            fill="none"
            stroke={theme.accentColor}
            strokeOpacity={0.38}
            strokeWidth={1.6}
          />
        ))}
        {parallelPaths.map((d, idx) => (
          <path
            key={`p-${idx}`}
            d={d}
            fill="none"
            stroke={theme.textColor}
            strokeOpacity={0.22}
            strokeWidth={1.3}
          />
        ))}
        {/* Orbiting node */}
        <circle
          cx={sat.sx}
          cy={sat.sy}
          r={8}
          fill={theme.accentColor}
          opacity={0.95}
        />
        <circle
          cx={sat.sx}
          cy={sat.sy}
          r={18}
          fill={theme.accentColor}
          opacity={0.25}
        />
      </svg>
    </AbsoluteFill>
  );
};
