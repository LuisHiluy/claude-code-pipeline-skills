#!/usr/bin/env bash
# PreToolUse hook: block Edit/Write to files matching patterns in runs/.scene_lock

set -euo pipefail

LOCK_FILE="${LOCK_FILE:-runs/.scene_lock}"

# If no lock file, allow everything
if [ ! -f "$LOCK_FILE" ]; then
  exit 0
fi

# Read target file from Claude Code's hook input
# Claude Code passes tool arguments via stdin as JSON
TARGET_PATH=$(jq -r '.tool_input.file_path // empty' 2>/dev/null || echo "")

if [ -z "$TARGET_PATH" ]; then
  exit 0
fi

# Read patterns from lock file (skip comments and blank lines)
while IFS= read -r pattern; do
  case "$pattern" in
    ""|\#*) continue ;;
  esac

  if [[ "$TARGET_PATH" == *"$pattern"* ]]; then
    echo "BLOCKED: $TARGET_PATH matches locked pattern '$pattern'"
    echo "Unlock with /lockscenes unlock or remove $LOCK_FILE"
    exit 2
  fi
done < "$LOCK_FILE"

exit 0
