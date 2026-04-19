#!/usr/bin/env python3
"""
Analyze an AI-generated video clip against the prompt that produced it.

Reference implementation — adapt for your canon rules and analyzer of choice.

Two passes:
  1. Rules pass — instant, pattern-based, no API call (use --rules-only)
  2. Full pass — calls Gemini 2.5 Pro to analyze the clip against intent

Usage:
    python3 prompt_feedback.py --clip clip.mp4 --prompt "..." --rules-only
    python3 prompt_feedback.py --clip clip.mp4 --prompt "..." --source veo
    python3 prompt_feedback.py --clip clip.mp4 --prompt-file p.txt --json

Deps:
    pip install google-generativeai pillow
    ffmpeg on PATH

Env:
    GEMINI_API_KEY required for full analysis
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, asdict, field
from pathlib import Path
from typing import Optional


# ============ CANON RULES — customize for your project ============
RULES = [
    {
        "id": "no_character_names",
        "severity": "block",
        "pattern": r"\b(Alice|Bob|Jane|John)\b",  # replace with your character names
        "fix": "Replace character names with descriptors (e.g., 'the daughter', 'the soldier').",
    },
    {
        "id": "no_fourth_wall",
        "severity": "block",
        "pattern": r"(looking at camera|facing the camera|direct gaze to camera)",
        "fix": "Shift eyeline off-camera (describe what they're looking at instead).",
    },
    {
        "id": "no_music_dialogue",
        "severity": "warn",
        "pattern": r"\b(music|soundtrack|dialogue|speaking|singing)\b",
        "fix": "Remove music/dialogue references — add to your generator's avoid/negative prompt.",
    },
    {
        "id": "focal_length_missing",
        "severity": "warn",
        "pattern": None,  # handled separately — absence of lens spec
        "fix": "Add a focal length and aperture (e.g., '85mm, f/1.4') for cinematic framing.",
    },
    {
        "id": "safety_stacking",
        "severity": "warn",
        "pattern": None,  # handled separately — count of trigger words
        "fix": "Split sentences with 3+ intensity/safety trigger words (violence, blood, fear, etc.) across multiple sentences.",
    },
]

TRIGGER_WORDS = {"blood", "violent", "fear", "death", "kill", "weapon", "wound", "scream", "cry", "shadow", "dark"}
# ===================================================================


@dataclass
class Finding:
    rule_id: str
    severity: str
    evidence: str
    fix: str


@dataclass
class Report:
    clip: str
    source: str
    findings: list[Finding] = field(default_factory=list)
    intent_analysis: Optional[str] = None


def run_rules(prompt: str) -> list[Finding]:
    findings = []
    for rule in RULES:
        if rule["pattern"]:
            for m in re.finditer(rule["pattern"], prompt, flags=re.IGNORECASE):
                findings.append(Finding(
                    rule_id=rule["id"],
                    severity=rule["severity"],
                    evidence=m.group(0),
                    fix=rule["fix"],
                ))

    # Absence checks
    if not re.search(r"\b\d{2,3}\s*mm\b", prompt):
        findings.append(Finding(
            rule_id="focal_length_missing",
            severity="warn",
            evidence="(no focal length in prompt)",
            fix="Add a focal length and aperture (e.g., '85mm, f/1.4').",
        ))

    # Trigger-word stacking (per sentence)
    for sent in re.split(r"(?<=[.!?])\s+", prompt):
        hits = [w for w in TRIGGER_WORDS if re.search(rf"\b{w}\b", sent, re.IGNORECASE)]
        if len(hits) >= 3:
            findings.append(Finding(
                rule_id="safety_stacking",
                severity="warn",
                evidence=f"sentence has {len(hits)} trigger words: {', '.join(hits)}",
                fix="Split across multiple sentences or soften the language.",
            ))

    return findings


def extract_frames(clip: Path, n: int = 4) -> list[Path]:
    """Extract N evenly-spaced frames from the clip using ffmpeg."""
    tmp = Path(tempfile.mkdtemp(prefix="clip-feedback-"))
    cmd = [
        "ffmpeg", "-y", "-i", str(clip),
        "-vf", f"select='not(mod(n\\,trunc(N/{n})))',scale=720:-1",
        "-vsync", "vfr",
        "-frames:v", str(n),
        str(tmp / "frame_%02d.png"),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return sorted(tmp.glob("frame_*.png"))


def analyze_intent(clip: Path, prompt: str, source: str) -> str:
    """Full Gemini 2.5 Pro analysis of clip vs prompt intent."""
    try:
        import google.generativeai as genai
    except ImportError:
        return "[gemini not installed — run: pip install google-generativeai]"

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return "[GEMINI_API_KEY not set — skipping intent analysis]"

    genai.configure(api_key=key)
    model = genai.GenerativeModel("gemini-2.5-pro")

    frames = extract_frames(clip, n=4)
    from PIL import Image
    images = [Image.open(f) for f in frames]

    analysis_prompt = f"""You are analyzing an AI-generated video clip (source: {source}) against the prompt that produced it.

Original prompt:
\"\"\"
{prompt}
\"\"\"

Looking at the frames attached, report:

1. EMOTION/ENERGY MATCH: Does the clip's emotional read match the prompt's intent? If not, what's the mismatch?
2. SHOT TYPE: Is the framing (wide/medium/close/etc) what the prompt describes? If not, what's actually shown?
3. WORLD/PALETTE: Does the palette match the prompt's world? If not, how does it drift?
4. QUALITY FLAGS: Text overlays, CGI artifacts, motion blur, malformed faces, extra limbs, etc.
5. SUGGESTED PROMPT FIXES: Specific wording changes to improve the next generation.

Be concrete. Quote from the prompt when citing issues."""

    resp = model.generate_content([analysis_prompt, *images])
    return resp.text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip", type=Path, required=True)
    src_grp = ap.add_mutually_exclusive_group(required=True)
    src_grp.add_argument("--prompt", help="prompt text")
    src_grp.add_argument("--prompt-file", type=Path, help="read prompt from file")
    ap.add_argument("--source", default="unknown", help="veo | seedance | kling | runway | ...")
    ap.add_argument("--rules-only", action="store_true", help="skip Gemini call")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    prompt = args.prompt or args.prompt_file.read_text().strip()

    findings = run_rules(prompt)
    intent = None
    if not args.rules_only:
        intent = analyze_intent(args.clip, prompt, args.source)

    report = Report(clip=str(args.clip), source=args.source, findings=findings, intent_analysis=intent)

    if args.json:
        print(json.dumps(asdict(report), indent=2, default=str))
        return 0

    print(f"Clip: {report.clip}  (source: {report.source})")
    print(f"\nRule findings: {len(findings)}")
    for f in findings:
        print(f"  [{f.severity}] {f.rule_id}: {f.evidence}")
        print(f"    fix: {f.fix}")
    if intent:
        print("\nIntent analysis:\n")
        print(intent)
    return 0


if __name__ == "__main__":
    sys.exit(main())
