export interface SceneProp {
  sceneId: string;
  narrationText: string;
  startSec: number;
  endSec: number;
  motionType: string;
  callout: string | null;
  isPatternInterrupt: boolean;
  assetPath: string | null;
  audioPath: string | null;
}

export interface WordTimestampProp {
  word: string;
  startSec: number;
  endSec: number;
}

export type ManifestProps = {
  channelSlug: string;
  templateId: string;
  format: string;
  width: number;
  height: number;
  fps: number;
  totalDurationSec: number;
  scenes: SceneProp[];
  wordTimestamps: WordTimestampProp[];
};
