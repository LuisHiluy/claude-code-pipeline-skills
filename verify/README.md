# verify

CLIP-based quality gate for AI-generated frames. Run, get a GOOD/PASS/FAIL verdict, iterate.

## Install

```bash
cp -r verify ~/.claude/skills/
pip install transformers torch pillow
```

## Use

```
verify shot-06
```

Returns a verdict with per-metric breakdown. See [SKILL.md](./SKILL.md).

## Thresholds

Edit [reference/thresholds.md](./reference/thresholds.md) to calibrate to your project.
