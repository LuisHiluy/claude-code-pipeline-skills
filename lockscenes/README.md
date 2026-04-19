# lockscenes

On-demand write protection for approved files using Claude Code PreToolUse hooks. Rare example of hook-based file guards in the wild.

## Install

```bash
cp -r lockscenes ~/.claude/skills/
chmod +x lockscenes/scripts/guard-approved.sh
```

## Use

```
/lockscenes                        # lock defaults
/lockscenes shot-01 shot-02        # lock specific items
/lockscenes unlock                 # remove lock
```

See [SKILL.md](./SKILL.md) for the full spec and the pattern rationale.

## Why this pattern

Claude Code hooks are powerful but underused. This skill shows a production use: on-demand activation, scoped matcher, simple text-file state. Fork for any lifecycle stage that needs temporary guards.
