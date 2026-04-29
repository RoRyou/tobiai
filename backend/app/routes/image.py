"""Image generation route — SDXL anime on MPS, with SVG fallback."""
import asyncio
import hashlib
import os
import traceback
from urllib.parse import quote

from fastapi import APIRouter
from pydantic import BaseModel

from ..config import CACHE_DIR

router = APIRouter()

USE_SDXL = os.getenv("TOBI_USE_SDXL", "1") == "1"


class ImageRequest(BaseModel):
    scene: str
    speaker: str
    emotion: str
    episode_index: int = 1
    panel_index: int = 1


PLACEHOLDER_BG = {
    "nobita": "#FFE4B5",
    "doraemon": "#B0E0E6",
}


def _svg_placeholder(req: ImageRequest, note: str = "") -> str:
    bg = PLACEHOLDER_BG.get(req.speaker, "#F5F5F5")
    char = "のび太" if req.speaker == "nobita" else "ドラえもん"
    label = f"E{req.episode_index} P{req.panel_index} · {char}"
    scene_short = (req.scene[:60] + "...") if len(req.scene) > 60 else req.scene
    extra = f"<text x='256' y='360' text-anchor='middle' font-family='sans-serif' font-size='12' fill='#a00'>{note}</text>" if note else ""
    svg = f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 512 512'>
<rect width='512' height='512' fill='{bg}'/>
<rect x='16' y='16' width='480' height='480' fill='none' stroke='#333' stroke-width='4'/>
<text x='256' y='240' text-anchor='middle' font-family='sans-serif' font-size='28' fill='#333'>{label}</text>
<text x='256' y='280' text-anchor='middle' font-family='sans-serif' font-size='16' fill='#666'>{req.emotion}</text>
<text x='256' y='320' text-anchor='middle' font-family='sans-serif' font-size='14' fill='#888'>{scene_short}</text>
{extra}
</svg>"""
    return f"data:image/svg+xml;utf8,{quote(svg)}"


def _cache_key(req: ImageRequest) -> str:
    raw = f"{req.scene}|{req.speaker}|{req.emotion}|sdxl-anime-v3-lora-toggle"
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


@router.post("/generate-image")
async def generate_image(req: ImageRequest):
    if not USE_SDXL:
        return {"url": _svg_placeholder(req), "placeholder": True}

    key = _cache_key(req)
    out_path = CACHE_DIR / "images" / f"{key}.png"
    public_url = f"/cache/images/{key}.png"

    if out_path.exists():
        return {"url": public_url, "placeholder": False, "cached": True}

    try:
        from ..sdxl_pipeline import generate as sdxl_generate

        seed = int(hashlib.md5(
            f"{req.episode_index}-{req.panel_index}".encode()
        ).hexdigest()[:8], 16)

        await asyncio.to_thread(
            sdxl_generate,
            req.scene, req.speaker, req.emotion, out_path, 768, 768, 20, 6.5, seed,
        )
        return {"url": public_url, "placeholder": False, "cached": False}
    except Exception as e:
        traceback.print_exc()
        return {
            "url": _svg_placeholder(req, note=f"sdxl error: {type(e).__name__}"),
            "placeholder": True,
            "error": str(e)[:200],
        }
