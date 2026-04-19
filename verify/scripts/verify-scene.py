#!/usr/bin/env python3
"""
CLIP-based quality verification for AI-generated image frames.

Reference implementation — adapt CONFIG section for your project layout.

Usage:
    python3 verify-scene.py <ITEM_ID>
    python3 verify-scene.py --image /path/to/frame.png --prompt "desc" --scene_id <ID>
    python3 verify-scene.py --batch
    python3 verify-scene.py <ITEM_ID> --json

Deps:
    pip install transformers torch pillow
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional

import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

# ============ CONFIG — adapt to your project ============
PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", ".")).resolve()
PROMPTS_FILE = PROJECT_ROOT / "runs/prompts.json"
CHARACTER_REFS = PROJECT_ROOT / "references/approved/characters"
PALETTE_REFS = PROJECT_ROOT / "references/approved/palettes"
FRAMES_DIR = PROJECT_ROOT / "runs/frames"

# Thresholds: edit for your calibration (see reference/thresholds.md)
THRESHOLDS = {
    "prompt_match": {"fail": 0.27, "good": 0.30},
    "character":    {"fail": 0.50, "good": 0.65},
    "palette":      {"fail": 0.55, "good": 0.70},
    "composite":    {"fail": 0.40, "good": 0.50},
}

# Weights for the composite score
WEIGHTS = {"prompt_match": 0.4, "character": 0.3, "palette": 0.3}

MODEL_NAME = "openai/clip-vit-base-patch32"
# =========================================================


@dataclass
class Verdict:
    scene_id: str
    prompt_match: float
    character: Optional[float]
    palette: Optional[float]
    composite: float
    verdict: str
    failed_metrics: list[str]


_model = None
_processor = None


def load_model():
    global _model, _processor
    if _model is None:
        _model = CLIPModel.from_pretrained(MODEL_NAME)
        _processor = CLIPProcessor.from_pretrained(MODEL_NAME)
        _model.eval()
    return _model, _processor


def embed_image(path: Path) -> torch.Tensor:
    model, processor = load_model()
    img = Image.open(path).convert("RGB")
    with torch.no_grad():
        inputs = processor(images=img, return_tensors="pt")
        feats = model.get_image_features(**inputs)
    return feats / feats.norm(dim=-1, keepdim=True)


def embed_text(text: str) -> torch.Tensor:
    model, processor = load_model()
    with torch.no_grad():
        inputs = processor(text=[text], return_tensors="pt", truncation=True, max_length=77)
        feats = model.get_text_features(**inputs)
    return feats / feats.norm(dim=-1, keepdim=True)


def cosine(a: torch.Tensor, b: torch.Tensor) -> float:
    return float((a @ b.T).item())


def score(image_path: Path, prompt: str, char_ref: Optional[Path], palette_ref: Optional[Path]):
    img_emb = embed_image(image_path)

    prompt_match = cosine(img_emb, embed_text(prompt))
    character = cosine(img_emb, embed_image(char_ref)) if char_ref else None
    palette = cosine(img_emb, embed_image(palette_ref)) if palette_ref else None

    composite_parts = [("prompt_match", prompt_match)]
    if character is not None:
        composite_parts.append(("character", character))
    if palette is not None:
        composite_parts.append(("palette", palette))

    total_w = sum(WEIGHTS[k] for k, _ in composite_parts)
    composite = sum(WEIGHTS[k] * v for k, v in composite_parts) / total_w

    return prompt_match, character, palette, composite


def judge(scores: dict) -> tuple[str, list[str]]:
    failed = []
    any_below_good = False
    for metric, value in scores.items():
        if value is None:
            continue
        th = THRESHOLDS[metric]
        if value < th["fail"]:
            failed.append(metric)
        elif value < th["good"]:
            any_below_good = True
    if failed:
        return "FAIL", failed
    if any_below_good:
        return "PASS", []
    return "GOOD", []


def verify(scene_id: str, image: Optional[Path] = None, prompt_override: Optional[str] = None) -> Verdict:
    if image is None:
        image = FRAMES_DIR / f"{scene_id}.png"
    if not image.exists():
        raise FileNotFoundError(f"frame not found: {image}")

    if prompt_override:
        prompt = prompt_override
    else:
        if not PROMPTS_FILE.exists():
            raise FileNotFoundError(f"prompts file not found: {PROMPTS_FILE}")
        prompts = json.loads(PROMPTS_FILE.read_text())
        prompt = prompts.get(scene_id, {}).get("prompt") or prompts.get(scene_id, "")
        if not prompt:
            raise ValueError(f"no prompt found for {scene_id} in {PROMPTS_FILE}")

    char_ref = next(iter((CHARACTER_REFS / scene_id).glob("*.png")), None) if CHARACTER_REFS.exists() else None
    palette_ref = next(iter((PALETTE_REFS / scene_id).glob("*.png")), None) if PALETTE_REFS.exists() else None

    prompt_match, character, palette, composite = score(image, prompt, char_ref, palette_ref)
    verdict, failed = judge({
        "prompt_match": prompt_match,
        "character": character,
        "palette": palette,
        "composite": composite,
    })
    return Verdict(scene_id, prompt_match, character, palette, composite, verdict, failed)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("scene_id", nargs="?")
    ap.add_argument("--image", type=Path, help="explicit image path")
    ap.add_argument("--prompt", help="explicit prompt override")
    ap.add_argument("--batch", action="store_true", help="verify all items in prompts file")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.batch:
        if not PROMPTS_FILE.exists():
            print(f"prompts file not found: {PROMPTS_FILE}", file=sys.stderr)
            return 1
        prompts = json.loads(PROMPTS_FILE.read_text())
        results = [verify(sid) for sid in prompts.keys()]
        if args.json:
            print(json.dumps([asdict(r) for r in results], indent=2))
        else:
            for r in results:
                print(f"{r.scene_id}\t{r.verdict}\t{r.composite:.2f}\t{','.join(r.failed_metrics)}")
        return 0

    if not args.scene_id and not args.image:
        ap.error("scene_id or --image required")

    scene_id = args.scene_id or "custom"
    result = verify(scene_id, image=args.image, prompt_override=args.prompt)
    if args.json:
        print(json.dumps(asdict(result), indent=2))
    else:
        print(f"{result.scene_id}: {result.verdict}")
        print(f"  prompt_match: {result.prompt_match:.3f}")
        if result.character is not None:
            print(f"  character:    {result.character:.3f}")
        if result.palette is not None:
            print(f"  palette:      {result.palette:.3f}")
        print(f"  composite:    {result.composite:.3f}")
        if result.failed_metrics:
            print(f"  failed: {', '.join(result.failed_metrics)}")
    return 0 if result.verdict != "FAIL" else 1


if __name__ == "__main__":
    sys.exit(main())
