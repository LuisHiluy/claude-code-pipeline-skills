#!/usr/bin/env bash
# Pipeline health check.
# Customize for your project's components.

set -euo pipefail

TARGET="${1:-all}"

check_generator() {
  echo "=== Generator ==="
  # Example: check if auth token is fresh
  if [ -f "$HOME/.config/your-generator/token" ]; then
    echo "  auth token present"
  else
    echo "  [FAIL] no auth token — re-authenticate"
  fi
}

check_worker() {
  echo "=== Worker ==="
  LOCK="runs/worker.lock"
  if [ -f "$LOCK" ]; then
    PID=$(cat "$LOCK")
    if ps -p "$PID" > /dev/null 2>&1; then
      echo "  worker running (PID $PID)"
    else
      echo "  [FAIL] stale lock file — run: rm $LOCK"
    fi
  else
    echo "  worker not running"
  fi
}

check_review_app() {
  echo "=== Review App ==="
  # Example: ping local port
  if curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8420 | grep -q "200\|404"; then
    echo "  review app responding on 8420"
  else
    echo "  [FAIL] review app not responding — restart"
  fi
}

check_mcp() {
  echo "=== MCP ==="
  if [ -f "$HOME/.claude/settings.json" ]; then
    echo "  settings.json present"
  else
    echo "  [WARN] no ~/.claude/settings.json"
  fi
}

case "$TARGET" in
  generator) check_generator ;;
  worker) check_worker ;;
  review-app) check_review_app ;;
  mcp) check_mcp ;;
  all)
    check_generator
    check_worker
    check_review_app
    check_mcp
    ;;
  *)
    echo "Usage: $0 [generator|worker|review-app|mcp|all]"
    exit 1
    ;;
esac
