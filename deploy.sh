#!/usr/bin/env bash
# Rebuild the hub, commit any changes, and push to GitHub (auto-deploys to GitHub Pages).
set -e
cd "$HERMES_HOME/debriefs"
python3 build_hub.py
cp hub.html index.html
if ! git diff --quiet HEAD -- . 2>/dev/null || [ -n "$(git status --porcelain)" ]; then
  git add -A
  git commit -m "Debrief update $(date -u +%Y-%m-%dT%H:%MZ)" || true
  git push origin main
else
  echo "No changes to deploy."
fi
