import json
import re
from typing import Literal

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..config import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_BASE,
    EPISODE_HARD_LIMIT,
    INPUT_CHAR_LIMIT,
)

router = APIRouter()


class ScriptRequest(BaseModel):
    input: str = Field(..., min_length=1, max_length=INPUT_CHAR_LIMIT)
    mode: Literal["topic", "text"] = "topic"
    language: Literal["zh", "ja"] = "zh"


class Panel(BaseModel):
    speaker: Literal["nobita", "doraemon"]
    dialogue: str
    emotion: str
    scene: str


class Episode(BaseModel):
    index: int
    title: str
    summary: str
    panels: list[Panel]


class ScriptResponse(BaseModel):
    title: str
    mode: str
    language: str
    episodes: list[Episode]


def _suggest_episode_count(text_len: int) -> tuple[int, int]:
    if text_len <= 30:
        return 4, 6
    if text_len <= 500:
        return 2, 4
    if text_len <= 2000:
        return 4, 8
    if text_len <= 5000:
        return 8, 14
    return 8, EPISODE_HARD_LIMIT


def _build_system_prompt(mode: str, language: str, lo: int, hi: int) -> str:
    lang_label = "中文" if language == "zh" else "日语"
    if mode == "topic":
        intent = (
            f"用户给一个【主题词或短句】，请你自由规划一个连载科普4格漫画。"
            f"由 のび太（提问/吐槽，活泼好奇但偶尔懒散）和 ドラえもん（耐心解释，会用比喻和道具）对话演绎。"
        )
    else:
        intent = (
            f"用户给一段【已有文本】，请你忠实还原文本要点（可适度类比/幽默以加深理解），"
            f"将其拆为多话漫画。每话聚焦原文一个关键知识点/情节。"
            f"由 のび太 提问、ドラえもん 解释。"
        )
    return f"""你是 tobi-ai 的剧本生成器。{intent}

要求：
- 整体输出 {lo}~{hi} 话（不少于 {lo}，不多于 {hi}），由你判断。
- 每话固定 4 格，每格一句对话，speaker 只能是 "nobita" 或 "doraemon"。
- 第 1 格通常 のび太 抛出问题/困惑，第 4 格 ドラえもん 总结或给出形象比喻。
- 对话用{lang_label}书写。语气贴近原作：のび太天真随性，ドラえもん温柔解释。
- 每格要给 emotion（如 confused、excited、calm、surprised、proud），用英文。
- 每格要给 scene（场景描述，用英文，简短，给图像生成模型用），如 "in classroom, blackboard with equations"。
- 不要输出 markdown，不要解释，只输出一个 JSON 对象。

JSON Schema：
{{
  "title": "整体标题",
  "episodes": [
    {{
      "index": 1,
      "title": "第1话标题",
      "summary": "本话讲什么",
      "panels": [
        {{"speaker":"nobita","dialogue":"...","emotion":"confused","scene":"..."}},
        {{"speaker":"doraemon","dialogue":"...","emotion":"calm","scene":"..."}},
        {{"speaker":"nobita","dialogue":"...","emotion":"surprised","scene":"..."}},
        {{"speaker":"doraemon","dialogue":"...","emotion":"proud","scene":"..."}}
      ]
    }}
  ]
}}
"""


def _extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no JSON object found in model output")
    return json.loads(text[start : end + 1])


async def _call_deepseek(system: str, user: str) -> str:
    if not DEEPSEEK_API_KEY:
        raise HTTPException(500, "DEEPSEEK_API_KEY not configured")
    async with httpx.AsyncClient(timeout=120) as client:
        r = await client.post(
            f"{DEEPSEEK_BASE}/chat/completions",
            headers={"Authorization": f"Bearer {DEEPSEEK_API_KEY}"},
            json={
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "temperature": 0.8,
                "response_format": {"type": "json_object"},
                "max_tokens": 8000,
            },
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]


@router.post("/generate-script", response_model=ScriptResponse)
async def generate_script(req: ScriptRequest):
    text_len = len(req.input)
    lo, hi = _suggest_episode_count(text_len)
    system = _build_system_prompt(req.mode, req.language, lo, hi)
    user = req.input

    try:
        raw = await _call_deepseek(system, user)
        data = _extract_json(raw)
    except httpx.HTTPStatusError as e:
        raise HTTPException(502, f"deepseek error: {e.response.text[:500]}")
    except (json.JSONDecodeError, ValueError) as e:
        raise HTTPException(502, f"invalid JSON from model: {e}")

    episodes = data.get("episodes", [])[:EPISODE_HARD_LIMIT]
    for i, ep in enumerate(episodes, 1):
        ep["index"] = i
        ep["panels"] = ep.get("panels", [])[:4]

    return ScriptResponse(
        title=data.get("title", req.input[:30]),
        mode=req.mode,
        language=req.language,
        episodes=episodes,
    )
