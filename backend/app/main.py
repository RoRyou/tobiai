from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import CACHE_DIR
from .routes import script, tts, image

app = FastAPI(title="tobi-ai", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/cache", StaticFiles(directory=CACHE_DIR), name="cache")

app.include_router(script.router, prefix="/api", tags=["script"])
app.include_router(tts.router, prefix="/api", tags=["tts"])
app.include_router(image.router, prefix="/api", tags=["image"])


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "tobi-ai"}
