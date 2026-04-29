"""
SDXL anime image generation on Apple Silicon (MPS).

Lazy-loaded singleton pipeline. First call downloads model (~6.5GB)
and warms up MPS — subsequent calls are fast.

Pipeline:
- Base: cagliostrolab/animagine-xl-3.1 (anime SDXL fine-tune)
- LoRA: sd0603/doraemon_db (community DreamBooth-LoRA, trigger 'S*')
        applied with weight 0 by default; bumped to ~0.8 when speaker=doraemon
"""
from __future__ import annotations

import threading
from pathlib import Path

_pipeline = None
_lock = threading.Lock()

MODEL_ID = "cagliostrolab/animagine-xl-3.1"

# DreamBooth-LoRA trained on SDXL base; trigger token is "S*".
DORAEMON_LORA_REPO = "sd0603/doraemon_db"
DORAEMON_LORA_FILE = "pytorch_lora_weights.safetensors"
DORAEMON_LORA_NAME = "doraemon"
DORAEMON_TRIGGER = "S*"

NEG_PROMPT = (
    "lowres, bad anatomy, bad hands, text, error, missing fingers, "
    "extra digit, fewer digits, cropped, worst quality, low quality, "
    "normal quality, jpeg artifacts, signature, watermark, username, "
    "blurry, multiple panels, comic panel border, ugly, deformed, "
    "photo, photorealistic, 3d render"
)

CHARACTER_HINTS = {
    "nobita": (
        "young boy, short black hair, large round glasses, "
        "plain yellow t-shirt, blue shorts, "
        "japanese elementary school student"
    ),
    "doraemon": (
        "blue robot cat, round white face, no ears at all, "
        "red collar with golden bell, white belly with pocket, cartoon mascot"
    ),
}


def _build_prompt(scene: str, speaker: str, emotion: str, use_doraemon_lora: bool) -> str:
    char = CHARACTER_HINTS.get(speaker, "")
    trigger = f"{DORAEMON_TRIGGER}, " if use_doraemon_lora else ""
    return (
        f"masterpiece, best quality, anime style, manga illustration, "
        f"single illustration, single panel, "
        f"{trigger}{char}, {emotion} expression, "
        f"{scene}, "
        f"clean lineart, vibrant colors, soft lighting, "
        f"doraemon manga style"
    )


def get_pipeline():
    """Lazy-load the diffusion pipeline + Doraemon LoRA (singleton, thread-safe)."""
    global _pipeline
    if _pipeline is not None:
        return _pipeline

    with _lock:
        if _pipeline is not None:
            return _pipeline

        import torch
        from diffusers import (
            EulerAncestralDiscreteScheduler,
            StableDiffusionXLPipeline,
        )

        device = "mps" if torch.backends.mps.is_available() else "cpu"
        dtype = torch.float32  # fp16 NaNs on MPS for SDXL UNet attention

        print(f"[sdxl] loading {MODEL_ID} on {device} dtype={dtype}")
        pipe = StableDiffusionXLPipeline.from_pretrained(
            MODEL_ID,
            torch_dtype=dtype,
            use_safetensors=True,
        )
        pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(
            pipe.scheduler.config
        )
        pipe = pipe.to(device)
        pipe.set_progress_bar_config(disable=True)

        try:
            print(f"[sdxl] loading LoRA {DORAEMON_LORA_REPO}")
            pipe.load_lora_weights(
                DORAEMON_LORA_REPO,
                weight_name=DORAEMON_LORA_FILE,
                adapter_name=DORAEMON_LORA_NAME,
            )
            # default off; per-call we toggle via set_adapters
            pipe.set_adapters([DORAEMON_LORA_NAME], adapter_weights=[0.0])
            print("[sdxl] LoRA loaded")
        except Exception as e:
            print(f"[sdxl] WARNING: LoRA load failed, continuing without it: {e}")

        _pipeline = pipe
        print("[sdxl] pipeline ready")
        return _pipeline


def generate(scene: str, speaker: str, emotion: str, out_path: Path,
             width: int = 768, height: int = 768, steps: int = 20,
             guidance: float = 6.5, seed: int | None = None,
             lora_weight: float = 0.85) -> Path:
    import torch

    pipe = get_pipeline()
    use_doraemon_lora = speaker == "doraemon"

    # Toggle the LoRA per call. weight=0 still bleeds, so fully disable for nobita.
    try:
        if use_doraemon_lora:
            pipe.enable_lora()
            pipe.set_adapters([DORAEMON_LORA_NAME], adapter_weights=[lora_weight])
        else:
            pipe.disable_lora()
    except Exception as e:
        print(f"[sdxl] adapter toggle failed: {e}")

    prompt = _build_prompt(scene, speaker, emotion, use_doraemon_lora)

    generator = None
    if seed is not None:
        generator = torch.Generator(device="cpu").manual_seed(seed)

    image = pipe(
        prompt=prompt,
        negative_prompt=NEG_PROMPT,
        width=width,
        height=height,
        num_inference_steps=steps,
        guidance_scale=guidance,
        generator=generator,
    ).images[0]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path, format="PNG", optimize=True)
    return out_path
