import React from "react";
import { CHANNEL_THEMES } from "../design/tokens";
import { ManifestProps } from "../types";
import { ChannelComposition } from "./ChannelComposition";

export const CosmicWhatIf: React.FC<ManifestProps> = (props) => {
  const theme = CHANNEL_THEMES.CosmicWhatIf;
  return (
    <ChannelComposition
      {...props}
      accentColor={theme.accentColor}
      bgColor={theme.bgColor}
    />
  );
};
