import React from "react";
import { CalculateMetadataFunction, Composition } from "remotion";
import { CosmicWhatIf } from "./compositions/CosmicWhatIf";
import { UntoldEmpires } from "./compositions/UntoldEmpires";
import { ManifestProps } from "./types";

const defaultProps: ManifestProps = {
  channelSlug: "science_what_if",
  templateId: "CosmicWhatIf",
  format: "9:16",
  width: 1080,
  height: 1920,
  fps: 30,
  totalDurationSec: 10,
  scenes: [],
  wordTimestamps: [],
};

const calcMetadata: CalculateMetadataFunction<ManifestProps> = ({ props }) => ({
  durationInFrames: Math.max(1, Math.round(props.totalDurationSec * props.fps)),
  fps: props.fps,
  width: props.width,
  height: props.height,
});

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="CosmicWhatIf-9x16"
        component={CosmicWhatIf}
        durationInFrames={300}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={defaultProps}
        calculateMetadata={calcMetadata}
      />
      <Composition
        id="CosmicWhatIf-16x9"
        component={CosmicWhatIf}
        durationInFrames={300}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{ ...defaultProps, format: "16:9", width: 1920, height: 1080 }}
        calculateMetadata={calcMetadata}
      />
      <Composition
        id="UntoldEmpires-9x16"
        component={UntoldEmpires}
        durationInFrames={300}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ ...defaultProps, channelSlug: "wealth_history_untold", templateId: "UntoldEmpires" }}
        calculateMetadata={calcMetadata}
      />
      <Composition
        id="UntoldEmpires-16x9"
        component={UntoldEmpires}
        durationInFrames={300}
        fps={30}
        width={1920}
        height={1080}
        defaultProps={{
          ...defaultProps,
          channelSlug: "wealth_history_untold",
          templateId: "UntoldEmpires",
          format: "16:9",
          width: 1920,
          height: 1080,
        }}
        calculateMetadata={calcMetadata}
      />
    </>
  );
};
