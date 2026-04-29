import { useState } from "react";
import "./App.css";
import { generateScript } from "./api";
import { EpisodeView } from "./components/EpisodeView";
import type { Lang, Mode, ScriptResponse } from "./types";

const SAMPLES: Record<Mode, string> = {
  topic: "Transformer 神经网络",
  text: "光合作用是植物利用阳光将水和二氧化碳转化为葡萄糖和氧气的过程。叶绿体中的叶绿素吸收光能，驱动一系列化学反应，最终为植物提供能量并释放氧气。这个过程是地球上几乎所有生命的能量来源。",
};

export default function App() {
  const [mode, setMode] = useState<Mode>("topic");
  const [language, setLanguage] = useState<Lang>("zh");
  const [input, setInput] = useState<string>(SAMPLES.topic);
  const [data, setData] = useState<ScriptResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string>("");

  const onModeChange = (m: Mode) => {
    setMode(m);
    setInput(SAMPLES[m]);
  };

  const onGenerate = async () => {
    setLoading(true);
    setErr("");
    setData(null);
    try {
      const r = await generateScript(input.trim(), mode, language);
      setData(r);
    } catch (e: any) {
      setErr(e.message ?? "generation failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>📚 tobi-ai</h1>
        <p className="tagline">哆啦A梦 × のび太 · AI 4格漫画连载生成器</p>
      </header>

      <section className="input-panel">
        <div className="row">
          <label>
            <input
              type="radio"
              name="mode"
              checked={mode === "topic"}
              onChange={() => onModeChange("topic")}
            />
            模式 A：主题词
          </label>
          <label>
            <input
              type="radio"
              name="mode"
              checked={mode === "text"}
              onChange={() => onModeChange("text")}
            />
            模式 B：长文本
          </label>
          <label className="lang-select">
            语言：
            <select value={language} onChange={(e) => setLanguage(e.target.value as Lang)}>
              <option value="zh">中文</option>
              <option value="ja">日本語</option>
            </select>
          </label>
        </div>

        {mode === "topic" ? (
          <input
            type="text"
            className="topic-input"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="例：Transformer 神经网络 / 光合作用 / 大航海时代"
          />
        ) : (
          <textarea
            className="text-input"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            rows={8}
            maxLength={5000}
            placeholder="粘贴一段文本（100~5000字）..."
          />
        )}

        <div className="row">
          <button className="generate-btn" onClick={onGenerate} disabled={loading || !input.trim()}>
            {loading ? "生成中…" : "🎨 生成漫画"}
          </button>
          {mode === "text" && <span className="char-count">{input.length} 字</span>}
        </div>
        {err && <div className="error">⚠ {err}</div>}
      </section>

      {data && (
        <main className="result">
          <h2 className="result-title">「{data.title}」</h2>
          {data.episodes.map((ep) => (
            <EpisodeView key={ep.index} episode={ep} language={data.language} />
          ))}
        </main>
      )}
    </div>
  );
}
