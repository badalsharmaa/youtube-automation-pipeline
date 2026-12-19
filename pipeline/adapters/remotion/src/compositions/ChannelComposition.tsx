import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig } from "remotion";
import { AnimatedCaption } from "../components/AnimatedCaption";
import { CinematicOverlay } from "../components/CinematicOverlay";
import { SceneMotion } from "../components/SceneMotion";
import { StatCallout } from "../components/StatCallout";
import { ManifestProps } from "../types";

interface ChannelCompositionProps extends ManifestProps {
  accentColor: string;
  bgColor: string;
}

export const ChannelComposition: React.FC<ChannelCompositionProps> = ({
  scenes,
  wordTimestamps,
  width,
  height,
  totalDurationSec,
  accentColor,
  bgColor,
}) => {
  const { fps } = useVideoConfig();
  const isShorts = height > width;
  const overlapFrames = 8;

  return (
    <AbsoluteFill style={{ backgroundColor: bgColor }}>
      {scenes.map((scene, idx) => {
        const from = Math.round(scene.startSec * fps);
        const baseFrames = Math.max(
          1,
          Math.round((scene.endSec - scene.startSec) * fps)
        );
        // Extend outgoing visual by overlapFrames so incoming scene cross-dissolves seamlessly
        const visualFrames = idx < scenes.length - 1 ? baseFrames + overlapFrames : baseFrames;
        return (
          <React.Fragment key={scene.sceneId}>
            <Sequence from={from} durationInFrames={visualFrames}>
              <SceneMotion
                scene={scene}
                sceneIndex={idx}
                transitionFrames={overlapFrames}
              />
              {scene.callout ? (
                <StatCallout
                  text={scene.callout}
                  accentColor={accentColor}
                  isShorts={isShorts}
                />
              ) : null}
            </Sequence>
            {scene.audioPath ? (
              <Sequence from={from} durationInFrames={baseFrames}>
                <Audio
                  src={
                    scene.audioPath.startsWith("/")
                      ? `file://${scene.audioPath}`
                      : staticFile(scene.audioPath)
                  }
                />
              </Sequence>
            ) : null}
          </React.Fragment>
        );
      })}
      <CinematicOverlay
        accentColor={accentColor}
        totalDurationSec={totalDurationSec}
      />
      <AnimatedCaption
        words={wordTimestamps}
        accentColor={accentColor}
        isShorts={isShorts}
      />
    </AbsoluteFill>
  );
};
