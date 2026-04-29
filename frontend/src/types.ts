export type Speaker = "nobita" | "doraemon";
export type Mode = "topic" | "text";
export type Lang = "zh" | "ja";

export interface Panel {
  speaker: Speaker;
  dialogue: string;
  emotion: string;
  scene: string;
}

export interface Episode {
  index: number;
  title: string;
  summary: string;
  panels: Panel[];
}

export interface ScriptResponse {
  title: string;
  mode: Mode;
  language: Lang;
  episodes: Episode[];
}

export interface ImageResponse {
  url: string;
  placeholder?: boolean;
}

export interface TTSResponse {
  url: string;
}
