import type { Episode, Lang } from "../types";
import { PanelCard } from "./PanelCard";

interface Props {
  episode: Episode;
  language: Lang;
}

export function EpisodeView({ episode, language }: Props) {
  return (
    <section className="episode">
      <header className="episode-header">
        <span className="episode-no">第 {episode.index} 话</span>
        <h2 className="episode-title">{episode.title}</h2>
        <p className="episode-summary">{episode.summary}</p>
      </header>
      <div className="panel-grid">
        {episode.panels.map((p, i) => (
          <PanelCard
            key={i}
            panel={p}
            episodeIndex={episode.index}
            panelIndex={i + 1}
            language={language}
          />
        ))}
      </div>
    </section>
  );
}
