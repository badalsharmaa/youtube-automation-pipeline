export interface ChannelTheme {
  bgColor: string;
  accentColor: string;
  textColor: string;
}

export const CHANNEL_THEMES: Record<string, ChannelTheme> = {
  CosmicWhatIf: {
    bgColor: "#060913",
    accentColor: "#38BDF8",
    textColor: "#F8FAFC",
  },
  UntoldEmpires: {
    bgColor: "#101218",
    accentColor: "#D4AF37",
    textColor: "#F0ECE0",
  },
};

export const DESIGN_TOKENS = {
  safeZone: {
    shortsCalloutTop: "21%",
    longCalloutTop: "9%",
    shortsCaptionBottom: "22%",
    longCaptionBottom: "10%",
    horizontalInset: "7%",
  },
  motion: {
    transitionFrames: 8,
    minPanScale: 1.08,
    maxZoomScale: 1.14,
    panOffsetPx: 18,
  },
  caption: {
    wordsPerChunk: 3,
    wordGapPx: 16,
    shortsFontSize: 54,
    longFontSize: 46,
  },
} as const;
