#!/usr/bin/env bash
# Keeps a fresh GitHub identity token in $ANTHROPIC_IDENTITY_TOKEN_FILE, for Claude API
# Workload Identity Federation: no API key is stored anywhere.
# GitHub's tokens expire after about 5 minutes and each can be exchanged only once, so the SDK
# needs a new one whenever it renews its Claude credential during a long run.
# Usage: .github/claude-token.sh once   (fetch one token)
#        .github/claude-token.sh loop &  (fetch one every 4 minutes until the job ends)
set -euo pipefail

fetch() {
  local tmp="$ANTHROPIC_IDENTITY_TOKEN_FILE.tmp"
  curl -sSf -H "Authorization: Bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" \
    "$ACTIONS_ID_TOKEN_REQUEST_URL&audience=https://api.anthropic.com" \
    | jq -r .value > "$tmp"
  mv "$tmp" "$ANTHROPIC_IDENTITY_TOKEN_FILE" # whole file at once, so the SDK never reads half a token
}

case "${1:-}" in
  once) fetch ;;
  loop) while sleep 240; do fetch || echo "claude-token: refresh failed, will retry" >&2; done ;;
  *) echo "usage: $0 once|loop" >&2; exit 2 ;;
esac
