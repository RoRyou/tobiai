import hashlib
from typing import Literal

import edge_tts
from fastapi import APIRouter
from pydantic import BaseModel

from ..config import (
    CACHE_DIR,
    VOICE_DORAEMON,
    VOICE_DORAEMON_ZH,
    VOICE_NOBITA,
    VOICE_NOBITA_ZH,
)

router = APIRouter()


class TTSRequest(BaseModel):
    text: str
    speaker: Literal["nobita", "doraemon"]
    language: Literal["zh", "ja"] = "zh"


def _voice_for(speaker: str, language: str) -> str:
    if language == "ja":
        return VOICE_NOBITA if speaker == "nobita" else VOICE_DORAEMON
    return VOICE_NOBITA_ZH if speaker == "nobita" else VOICE_DORAEMON_ZH


def _rate_for(speaker: str) -> str:
    return "+15%" if speaker == "nobita" else "+0%"


def _pitch_for(speaker: str) -> str:
    return "+10Hz" if speaker == "nobita" else "-10Hz"


@router.post("/tts")
async def tts(req: TTSRequest):
    voice = _voice_for(req.speaker, req.language)
    key = hashlib.md5(
        f"{voice}|{req.text}|{req.speaker}".encode("utf-8")
    ).hexdigest()
    out_path = CACHE_DIR / "audio" / f"{key}.mp3"

    if not out_path.exists():
        communicate = edge_tts.Communicate(
            text=req.text,
            voice=voice,
            rate=_rate_for(req.speaker),
            pitch=_pitch_for(req.speaker),
        )
        await communicate.save(str(out_path))

    return {"url": f"/cache/audio/{key}.mp3"}
