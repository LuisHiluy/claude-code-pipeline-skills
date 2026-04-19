# debug-pipeline

Structured runbook for diagnosing broken AI media pipelines. Symptom → root cause → fix.

## Install

```bash
cp -r debug-pipeline ~/.claude/skills/
chmod +x debug-pipeline/scripts/check-pipeline.sh
```

## Use

Ask Claude "debug the pipeline" or "check why generation is broken". Claude runs the check script, diagnoses, and fixes common issues.

See [SKILL.md](./SKILL.md) for workflow. Extend [reference/symptom-map.md](./reference/symptom-map.md) with your project's failure modes.

## Customize

Edit `scripts/check-pipeline.sh` to match your pipeline's components (your generator, worker, review app, MCP servers, database).
