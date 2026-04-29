# 📚 tobi-ai

> **哆啦A梦 × のび太 · AI 驱动连载4格漫画生成系统**
>
> 输入一个主题（如「Transformer 神经网络」）或一段文本，AI 自动拆解成多话 4 格漫画，由大雄提问 + 哆啦A梦解释，每格附角色配音。

---

## ✨ 核心功能

- **模式 A · 主题词输入**：一句话主题 → AI 自由规划 N 话连载
- **模式 B · 长文本输入**：粘贴论文/文章/书籍片段 → AI 拆解为多话漫画
- **4 格漫画**：每话固定 4 格，对话气泡 + 场景描述
- **角色配音**：每格自动用大雄/哆啦A梦不同音色朗读
- **中日双语**：界面与生成内容均支持中文 / 日语切换

---

## 🧱 技术栈

| 模块 | 选型 | 说明 |
|---|---|---|
| 剧本生成 | **DeepSeek API** (`deepseek-chat`) | 输出严格 JSON，价格便宜 |
| 备用模型 | Gemini 2.5 Flash | 文本侧 fallback |
| 图像生成 | SDXL + 动漫 LoRA（计划中） | 当前为 SVG 占位 |
| 语音合成 | **Edge TTS** | 免费、中日双语、角色音色差异化 |
| 后端 | FastAPI + httpx + Python 3.13+ | |
| 前端 | React 18 + Vite + TypeScript | |

> 📄 完整需求文档见 [`tobi-ai_project_spec.md`](./tobi-ai_project_spec.md)

---

## 🚀 快速开始

### 0. 克隆 + 配置环境变量

```bash
git clone git@github.com:RoRyou/tobiai.git
cd tobiai
cp .env.example .env
# 编辑 .env，填入你的 DEEPSEEK_API_KEY 和 GEMINI_API_KEY
```

### 1. 启动后端

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

后端跑在 http://localhost:8000，API 文档：http://localhost:8000/docs

### 2. 启动前端（新终端）

```bash
cd frontend
npm install
npm run dev
```

前端跑在 http://localhost:5173

---

## 📁 项目结构

```
tobiai/
├── .env.example              # API key 模板
├── README.md
├── tobi-ai_project_spec.md   # 原始需求文档
│
├── backend/                  # FastAPI 后端
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py           # FastAPI 入口 + CORS + 路由挂载
│   │   ├── config.py         # 环境变量 + 常量
│   │   └── routes/
│   │       ├── script.py     # POST /api/generate-script
│   │       ├── tts.py        # POST /api/tts
│   │       └── image.py      # POST /api/generate-image
│   ├── cache/                # 生成的音频/图像缓存（git 忽略）
│   └── models/               # SDXL 权重存放（git 忽略）
│
└── frontend/                 # React + Vite + TS 前端
    └── src/
        ├── App.tsx           # 主页面：输入框 + 模式切换 + 结果列表
        ├── api.ts            # 调用后端的 fetch 封装
        ├── types.ts          # 共享 TypeScript 类型
        └── components/
            ├── EpisodeView.tsx
            └── PanelCard.tsx
```

---

## 🔌 API 一览

### `POST /api/generate-script`

```json
{ "input": "Transformer", "mode": "topic", "language": "zh" }
```

返回：
```json
{
  "title": "...",
  "episodes": [
    {
      "index": 1,
      "title": "...",
      "summary": "...",
      "panels": [
        { "speaker": "nobita",   "dialogue": "...", "emotion": "confused", "scene": "..." },
        { "speaker": "doraemon", "dialogue": "...", "emotion": "calm",     "scene": "..." },
        { "speaker": "nobita",   "dialogue": "...", "emotion": "surprised","scene": "..." },
        { "speaker": "doraemon", "dialogue": "...", "emotion": "proud",    "scene": "..." }
      ]
    }
  ]
}
```

### `POST /api/tts`

```json
{ "text": "你好", "speaker": "nobita", "language": "zh" }
```

返回 `{ "url": "/cache/audio/<hash>.mp3" }`，前端用 `<audio src>` 播放即可。

### `POST /api/generate-image`

```json
{ "scene": "in classroom", "speaker": "nobita", "emotion": "confused", "episode_index": 1, "panel_index": 1 }
```

当前返回 SVG 占位图（data URI）。后续将接入 SDXL+动漫 LoRA。

---

## 🗺️ Roadmap

- [x] FastAPI 骨架 + CORS + 静态缓存目录
- [x] DeepSeek 剧本生成（强制 JSON）
- [x] Edge TTS 角色配音（音色 + 语速 + 音调差异化）
- [x] React 前端 4 格网格 + 对话气泡 + 播放控件
- [ ] SDXL + 动漫 LoRA 真实漫画图像（M4 MPS 本地推理）
- [ ] 角色一致性（IP-Adapter / 角色 LoRA）
- [ ] VITS / GPT-SoVITS 角色声音克隆
- [ ] 导出整套漫画为 PDF / 视频
- [ ] 云端部署（HuggingFace Spaces / Vercel + 后端 Fly.io）

---

## ⚠️ 版权声明

- 大雄 / 哆啦A梦 角色形象与版权归 **小学馆 / 藤子プロ / TV朝日** 所有
- 本项目仅供 **个人学习 / 研究 / 演示** 使用
- 训练所得的角色声音模型不得公开分发或用于商业用途
- 商用需求请使用原创角色或取得正式授权

---

## 📜 License

MIT（仅限项目代码本身；不包含上游模型权重与角色版权素材）
