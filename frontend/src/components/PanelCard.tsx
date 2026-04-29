import { useEffect, useRef, useState } from "react";
import type { Lang, Panel } from "../types";
import { generateImage, tts } from "../api";

interface Props {
  panel: Panel;
  episodeIndex: number;
  panelIndex: number;
  language: Lang;
}

export function PanelCard({ panel, episodeIndex, panelIndex, language }: Props) {
  const [imgUrl, setImgUrl] = useState<string>("");
  const [audioUrl, setAudioUrl] = useState<string>("");
  const [loading, setLoading] = useState(true);
  const audioRef = useRef<HTMLAudioElement>(null);

  useEffect(() => {
    let alive = true;
    setLoading(true);
    Promise.all([
      generateImage(panel, episodeIndex, panelIndex),
      tts(panel.dialogue, panel.speaker, language),
    ])
      .then(([img, voice]) => {
        if (!alive) return;
        setImgUrl(img.url);
        setAudioUrl(voice.url);
      })
      .catch((e) => console.error(e))
      .finally(() => alive && setLoading(false));
    return () => {
      alive = false;
    };
  }, [panel.dialogue, panel.speaker, panel.scene, episodeIndex, panelIndex, language]);

  const speakerName = panel.speaker === "nobita" ? "のび太" : "ドラえもん";
  const bubbleClass = panel.speaker === "nobita" ? "bubble bubble-nobita" : "bubble bubble-doraemon";

  return (
    <div className="panel-card">
      <div className="panel-img-wrap">
        {imgUrl ? (
          <img src={imgUrl} alt={panel.scene} className="panel-img" />
        ) : (
          <div className="panel-skeleton">{loading ? "生成中…" : ""}</div>
        )}
        <div className={bubbleClass}>
          <div className="bubble-speaker">{speakerName}</div>
          <div className="bubble-text">{panel.dialogue}</div>
        </div>
      </div>
      <div className="panel-controls">
        <button
          className="play-btn"
          disabled={!audioUrl}
          onClick={() => audioRef.current?.play()}
        >
          ▶ 播放
        </button>
        <span className="emotion-tag">{panel.emotion}</span>
        {audioUrl && <audio ref={audioRef} src={audioUrl} preload="none" />}
      </div>
    </div>
  );
}
