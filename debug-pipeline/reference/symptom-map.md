# Symptom Map — AI Media Pipeline Diagnostics

A lookup table: symptom → likely cause → fix. Extend with your project's failure modes.

## Generation Layer

### Symptom: Jobs submit but never complete
**Likely cause:** Web-auth session expired.
**Fix:** Re-authenticate the generator. Check that cookie/token files are fresh.

### Symptom: Jobs complete but output is wrong character
**Likely cause:** Character references not passed to generator, or prompt contains character names.
**Fix:** Inspect the actual request payload. Confirm references are attached. Strip character names from the prompt — use descriptors.

### Symptom: Jobs error out with rate limit
**Likely cause:** Parallel batch size too high.
**Fix:** Reduce concurrency. Default safe: 3 parallel calls for image MCPs, 1 for video.

## Worker Layer

### Symptom: Worker not picking up new jobs
**Likely cause:** Stale lock file from crashed process.
**Fix:**
```bash
# Check if PID in lock file is alive
cat runs/worker.lock
ps -p <PID>
# If not alive:
rm runs/worker.lock
# Restart worker
```

### Symptom: Worker logs empty despite requests
**Likely cause:** Wrong log path or log rotation kicked in.
**Fix:** Verify log path in worker config. Check for `.log.1` rotated files.

## Review App Layer

### Symptom: Review app returns 500
**Likely cause:** Corrupted review data file or bad migration.
**Fix:** Restore from git: `git checkout runs/review_data.json`. If schema changed, run migration.

### Symptom: Review app shows stale data
**Likely cause:** In-memory cache not refreshed.
**Fix:** Restart the review app. Consider adding a cache-bust endpoint.

## MCP Layer

### Symptom: MCP tool returns "not found"
**Likely cause:** MCP not installed or not registered in Claude Code settings.
**Fix:** Check `~/.claude/settings.json` for the MCP entry. Reinstall if missing.

### Symptom: MCP tool fails with auth error
**Likely cause:** Token expired or wrong scope.
**Fix:** Check the MCP's own auth flow. Re-auth if needed.

## Database / State Layer

### Symptom: Scores attach to wrong item
**Likely cause:** Item ID collision or timestamp race.
**Fix:** Check item ID uniqueness. Add timestamp-based disambiguation if needed.

### Symptom: Generation log missing entries
**Likely cause:** Writer crashed mid-append, or JSON corrupted.
**Fix:** Check file integrity with `jq .`. Restore from last good git commit if needed.
