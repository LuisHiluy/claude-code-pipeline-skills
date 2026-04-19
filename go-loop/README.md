# go-loop

Close the AI media iteration loop. One command runs: generate → verify → regen if failing → composite → commit → notify.

Applies [Boris Cherny's /go pattern](https://x.com/bcherny) to AI media production.

## Install

```bash
cp -r go-loop ~/.claude/skills/
```

## Use

Append `/go-loop` to any generation prompt:

```
regen shot-06 with updated character descriptors /go-loop
```

Claude generates, verifies, regens failing items (max 2 passes), builds the composite, commits, and notifies you. Hands-off.

See [SKILL.md](./SKILL.md) for the full spec.
