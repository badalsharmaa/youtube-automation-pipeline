import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { SceneProp } from "../types";
import { Procedural3DScene } from "./Procedural3DScene";

interface SceneMotionProps {
  scene: SceneProp;
  sceneIndex: number;
  transitionFrames?: number;
}

export const SceneMotion: React.FC<SceneMotionProps> = ({
  scene,
  sceneIndex,
  transitionFrames = 8,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const durationFrames = Math.max(
    1,
    Math.round((scene.endSec - scene.startSec) * fps)
  );

  // Smooth eased motion (minimum scale >= 1.08 so pans never expose edges)
  const progress = interpolate(frame, [0, durationFrames], [0, 1], {
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.ease),
  });

  const variant = sceneIndex % 4;
  let scale = 1.08;
  let translateX = 0;
  let translateY = 0;

  if (variant === 0) {
    scale = interpolate(progress, [0, 1], [1.04, 1.14]);
  } else if (variant === 1) {
    scale = interpolate(progress, [0, 1], [1.14, 1.04]);
  } else if (variant === 2) {
    scale = 1.1;
    translateX = interpolate(progress, [0, 1], [-18, 18]);
  } else {
    scale = 1.1;
    translateY = interpolate(progress, [0, 1], [18, -18]);
  }

  // Smooth spring punch on pattern interrupts (starts at 1.0, never shrinks below 1.0)
  const punch = scene.isPatternInterrupt
    ? spring({ frame, fps, config: { damping: 14, stiffness: 160 } })
    : 0;
  const finalScale = scale + 0.03 * Math.sin(punch * Math.PI);

  // Cross-dissolve fade-in only (overlaps previous scene, no dark strobe)
  const opacity =
    sceneIndex === 0
      ? 1
      : interpolate(frame, [0, transitionFrames], [0, 1], {
          extrapolateRight: "clamp",
        });

  const isProcedural = Boolean(
    !scene.assetPath || scene.assetPath.startsWith("procedural_")
  );
  const proceduralTheme =
    scene.assetPath && scene.assetPath.includes("untold") ? "untold" : "cosmic";

  const isVideo = Boolean(
    scene.assetPath && /\.(mp4|webm|mov)$/i.test(scene.assetPath)
  );

  const imgSrc =
    scene.assetPath && !isProcedural
      ? scene.assetPath.startsWith("/")
        ? `file://${scene.assetPath}`
        : staticFile(scene.assetPath)
      : null;

  return (
    <AbsoluteFill style={{ overflow: "hidden", opacity }}>
      {isProcedural ? (
        <Procedural3DScene themeName={proceduralTheme} sceneIndex={sceneIndex} />
      ) : imgSrc ? (
        isVideo ? (
          <OffthreadVideo
            src={imgSrc}
            muted
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              transform: `scale(${1.02 + 0.04 * progress})`,
            }}
          />
        ) : (
          <Img
            src={imgSrc}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              transform: `translate(${translateX}px, ${translateY}px) scale(${finalScale})`,
            }}
          />
        )
      ) : null}
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(circle at center, transparent 52%, rgba(0, 0, 0, 0.55) 100%)",
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};
