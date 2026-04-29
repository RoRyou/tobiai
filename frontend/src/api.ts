import type { ImageResponse, Lang, Mode, Panel, ScriptResponse, Speaker, TTSResponse } from "./types";

const BASE = "http://127.0.0.1:8000";

export async function generateScript(input: string, mode: Mode, language: Lang): Promise<ScriptResponse> {
  const r = await fetch(`${BASE}/api/generate-script`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ input, mode, language }),
  });
  if (!r.ok) throw new Error(`script ${r.status}: ${await r.text()}`);
  return r.json();
}

export async function generateImage(panel: Panel, episodeIndex: number, panelIndex: number): Promise<ImageResponse> {
  const r = await fetch(`${BASE}/api/generate-image`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      scene: panel.scene,
      speaker: panel.speaker,
      emotion: panel.emotion,
      episode_index: episodeIndex,
      panel_index: panelIndex,
    }),
  });
  if (!r.ok) throw new Error(`image ${r.status}`);
  return r.json();
}

export async function tts(text: string, speaker: Speaker, language: Lang): Promise<TTSResponse> {
  const r = await fetch(`${BASE}/api/tts`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, speaker, language }),
  });
  if (!r.ok) throw new Error(`tts ${r.status}`);
  const data = (await r.json()) as TTSResponse;
  return { url: BASE + data.url };
}
