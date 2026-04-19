# Generation Log Format

A simple JSON log of every batch run. One file per item, appended to.

## Path

```
runs/generation_logs/{item_id}.json
```

## Schema

```json
{
  "item_id": "shot-06",
  "generations": [
    {
      "timestamp": "2026-04-16T14:22:00Z",
      "model": "nb2",
      "prompt": "2x2 contact sheet grid, four equal panels...",
      "refs": [
        "references/approved/characters/hero/front.jpg"
      ],
      "output_path": "runs/grids/variants/shot-06/",
      "notes": "Round 2 — strengthened character descriptors",
      "scores": {
        "prompt_match": 0.31,
        "character": 0.68,
        "palette": 0.72,
        "composite": 0.42
      },
      "verdict": "GOOD"
    }
  ]
}
```

## Read-before-write

Always read the log for an item before generating. If a prompt was already tried and scored GOOD, don't regenerate. If it scored FAIL, try a meaningfully different prompt.

## Retention

Keep all history. It's small and informs future prompt iteration.
