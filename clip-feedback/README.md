# clip-feedback

Compare an AI-generated video clip against the prompt that produced it. Get rule violations, intent gaps, and specific prompt fixes.

Works with Veo, Seedance, Kling, Runway, or any source.

## Install

```bash
cp -r clip-feedback ~/.claude/skills/
pip install google-generativeai pillow
export GEMINI_API_KEY=your_key
```

## Use

```
check the clip /path/to/clip.mp4 against "the generation prompt"
```

See [SKILL.md](./SKILL.md) for full usage.
