import React from "react";
import { CHANNEL_THEMES } from "../design/tokens";
import { ManifestProps } from "../types";
import { ChannelComposition } from "./ChannelComposition";

export const UntoldEmpires: React.FC<ManifestProps> = (props) => {
  const theme = CHANNEL_THEMES.UntoldEmpires;
  return (
    <ChannelComposition
      {...props}
      accentColor={theme.accentColor}
      bgColor={theme.bgColor}
    />
  );
};
