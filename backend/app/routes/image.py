"""
Image generation route.

MVP: returns a CSS-rendered placeholder URL (data URI / static svg).
Later: replace with SDXL+anime LoRA via diffusers on MPS.
"""
import hashlib
from urllib.parse import quote

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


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


def _svg_placeholder(req: ImageRequest) -> str:
    bg = PLACEHOLDER_BG.get(req.speaker, "#F5F5F5")
    char = "のび太" if req.speaker == "nobita" else "ドラえもん"
    label = f"E{req.episode_index} P{req.panel_index} · {char}"
    scene_short = (req.scene[:60] + "...") if len(req.scene) > 60 else req.scene
    svg = f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 512 512'>
<rect width='512' height='512' fill='{bg}'/>
<rect x='16' y='16' width='480' height='480' fill='none' stroke='#333' stroke-width='4'/>
<text x='256' y='240' text-anchor='middle' font-family='sans-serif' font-size='28' fill='#333'>{label}</text>
<text x='256' y='280' text-anchor='middle' font-family='sans-serif' font-size='16' fill='#666'>{req.emotion}</text>
<text x='256' y='320' text-anchor='middle' font-family='sans-serif' font-size='14' fill='#888'>{scene_short}</text>
</svg>"""
    return f"data:image/svg+xml;utf8,{quote(svg)}"


@router.post("/generate-image")
async def generate_image(req: ImageRequest):
    return {"url": _svg_placeholder(req), "placeholder": True}
