#!/usr/bin/env python3
"""
Generation log — track every batch run per item.

Enables future sessions to see what prompts were tried, what worked, and
what scored well, without re-explaining.

Usage:
    # Log a generation
    python3 log-generation.py log \\
        --scene shot-06 \\
        --prompt "2x2 contact sheet grid..." \\
        --model nb2 \\
        --refs ref1.jpg ref2.jpg \\
        --output-path runs/grids/variants/shot-06/ \\
        --notes "round 2, stronger character descriptors"

    # Attach quality scores after verification
    python3 log-generation.py add-scores --scene shot-06
    # (reads from runs/latest_verdict.json)

    # See prior generations for an item
    python3 log-generation.py history --scene shot-06
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path


LOG_DIR = Path(os.environ.get("GENERATION_LOG_DIR", "runs/generation_logs"))
LATEST_VERDICT = Path(os.environ.get("LATEST_VERDICT", "runs/latest_verdict.json"))


def log_path(scene_id: str) -> Path:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    return LOG_DIR / f"{scene_id}.json"


def load(scene_id: str) -> dict:
    p = log_path(scene_id)
    if p.exists():
        return json.loads(p.read_text())
    return {"item_id": scene_id, "generations": []}


def save(scene_id: str, data: dict) -> None:
    log_path(scene_id).write_text(json.dumps(data, indent=2))


def cmd_log(args) -> int:
    data = load(args.scene)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "model": args.model,
        "prompt": args.prompt,
        "refs": args.refs or [],
        "output_path": args.output_path,
        "notes": args.notes or "",
        "scores": None,
        "verdict": None,
    }
    data["generations"].append(entry)
    save(args.scene, data)
    print(f"logged generation #{len(data['generations'])} for {args.scene}")
    return 0


def cmd_add_scores(args) -> int:
    if not LATEST_VERDICT.exists():
        print(f"no verdict at {LATEST_VERDICT}", file=sys.stderr)
        return 1
    verdict = json.loads(LATEST_VERDICT.read_text())
    data = load(args.scene)
    if not data["generations"]:
        print(f"no generations logged for {args.scene}", file=sys.stderr)
        return 1
    last = data["generations"][-1]
    last["scores"] = {
        "prompt_match": verdict.get("prompt_match"),
        "character": verdict.get("character"),
        "palette": verdict.get("palette"),
        "composite": verdict.get("composite"),
    }
    last["verdict"] = verdict.get("verdict")
    save(args.scene, data)
    print(f"attached {last['verdict']} scores to latest generation of {args.scene}")
    return 0


def cmd_history(args) -> int:
    data = load(args.scene)
    gens = data["generations"]
    if not gens:
        print(f"no history for {args.scene}")
        return 0
    print(f"{args.scene}: {len(gens)} generations")
    for i, g in enumerate(gens, 1):
        verdict = g.get("verdict") or "(no verdict)"
        score = g.get("scores", {}).get("composite") if g.get("scores") else None
        score_s = f"{score:.2f}" if isinstance(score, (int, float)) else "—"
        print(f"  {i}. [{g['timestamp']}] {g['model']}  {verdict}  composite={score_s}")
        if g.get("notes"):
            print(f"     notes: {g['notes']}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_log = sub.add_parser("log")
    p_log.add_argument("--scene", required=True)
    p_log.add_argument("--prompt", required=True)
    p_log.add_argument("--model", required=True)
    p_log.add_argument("--refs", nargs="*")
    p_log.add_argument("--output-path", required=True)
    p_log.add_argument("--notes")
    p_log.set_defaults(func=cmd_log)

    p_scores = sub.add_parser("add-scores")
    p_scores.add_argument("--scene", required=True)
    p_scores.set_defaults(func=cmd_add_scores)

    p_hist = sub.add_parser("history")
    p_hist.add_argument("--scene", required=True)
    p_hist.set_defaults(func=cmd_history)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
