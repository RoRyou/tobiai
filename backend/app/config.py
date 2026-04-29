import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(ROOT / ".env")

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

DEEPSEEK_BASE = "https://api.deepseek.com"
GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta"

CACHE_DIR = ROOT / "backend" / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
(CACHE_DIR / "audio").mkdir(exist_ok=True)
(CACHE_DIR / "images").mkdir(exist_ok=True)

VOICE_NOBITA = "ja-JP-KeitaNeural"
VOICE_DORAEMON = "ja-JP-DaichiNeural"
VOICE_NOBITA_ZH = "zh-CN-YunxiNeural"
VOICE_DORAEMON_ZH = "zh-CN-YunyangNeural"

EPISODE_HARD_LIMIT = 16
INPUT_CHAR_LIMIT = 5000
