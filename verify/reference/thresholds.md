# Verify Thresholds — Configuration Guide

## Default Thresholds

| Metric | FAIL < | GOOD ≥ |
|---|---|---|
| prompt_match | 0.27 | 0.30 |
| character | 0.50 | 0.65 |
| palette | 0.55 | 0.70 |
| composite | 0.40 | 0.50 |

## How to derive thresholds for your project

1. Generate ~20 frames you consider acceptable baseline quality.
2. Run `verify-scene.py --batch` on them.
3. Compute mean and stdev for each metric.
4. Set FAIL ≈ mean − 1σ (this is roughly the bottom 16%).
5. Set GOOD ≈ mean (roughly the median of your baseline).

## Metric meanings

- **prompt_match** — cosine similarity between the image embedding and the prompt text embedding.
- **character** — cosine similarity between the image embedding and character reference image embedding.
- **palette** — cosine similarity between the image embedding and palette reference image embedding.
- **composite** — weighted average of the three above.

## Interpretation

CLIP scores are relative. They depend heavily on:
- Prompt length (longer prompts → lower scores, tokenizer cuts at 77 tokens)
- Image crop (full grids score lower than cropped single frames)
- Reference quality (blurry references → unreliable character scores)

Do not compare absolute scores between projects. Calibrate thresholds from your own baseline.

## Gotchas

- Items with no expected character: skip the character metric. Use palette + prompt only for the composite.
- Multiple characters in one frame: run the character metric against each expected character, take the max.
- Text-heavy prompts: front-load descriptors in the first 200 chars.
