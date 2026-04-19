# Claude Code Pipeline Skills

Production skills for AI media pipelines. Built while directing a feature-length AI-generated film. Generalized for the community.

## What's here

| Skill | What it does |
|---|---|
| [`go-loop`](./go-loop/) | Close the iteration loop: generate → verify → regen → commit → notify. Autonomous end-to-end runs. |
| [`clip-feedback`](./clip-feedback/) | Compare an AI-generated clip against its prompt. Detect rule violations, intent gaps, quality issues. Works with Veo, Seedance, Kling, or any source. |
| [`verify`](./verify/) | Run CLIP scoring on generated frames against quality thresholds. GOOD / PASS / FAIL verdicts with per-metric breakdown. |
| [`nb2-batch`](./nb2-batch/) | Batch-generate 2x2 contact-sheet grids via the Nanobanana MCP. Parallel runs, generation logging, reference-image handling. |
| [`debug-pipeline`](./debug-pipeline/) | Structured runbook for diagnosing broken media pipelines. Symptom → root cause → fix. |
| [`lockscenes`](./lockscenes/) | On-demand write protection for approved files using Claude Code PreToolUse hooks. Rare example of hook-based file guards. |

## Installation

Copy any skill folder into your Claude Code skills directory:

```bash
cp -r go-loop ~/.claude/skills/
```

Or for a project-local skill:

```bash
cp -r go-loop /path/to/project/.claude/skills/
```

Skills auto-register. Use via their triggers or invoke explicitly.

## Context

These skills were forged during production of an AI-generated feature film. They reflect real constraints: cost, quality gates, and the need for autonomous iteration loops that don't burn credits. Each one is production-tested, not a demo.

Scripts are reference implementations. The `CONFIG` section at the top of each script is where you adapt paths, thresholds, and project-specific names. Rules and thresholds are the obvious knobs, not the structure.

All skills follow Claude Code's skill spec: `SKILL.md` with YAML frontmatter, optional `scripts/` and `reference/` folders. Descriptions are written to be explicit about when to trigger — the primary mechanism Claude uses to decide whether to consult the skill.

## License

MIT. Fork, adapt, share.

---

Built with Claude Code.
