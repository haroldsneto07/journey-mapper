#!/usr/bin/env bash
# Builds crumb-app/ (an invented bakery app with real git history), places the PR list, and places an existing
# journey map of it (the same map as examples/crumb-and-co) with its page built. No screen inventory yet.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
bash "$HERE/../local-repo-first-map/make-crumb-app.sh" crumb-app >/dev/null
cp "$HERE/../local-repo-first-map/files/prs.json" .
mkdir -p crumb-app/docs/journey-map
cp "$HERE/files/journey-map.json" crumb-app/docs/journey-map/journey-map.json
python3 -I -B "$HERE/../../scripts/journey_map.py" build --repo crumb-app >/dev/null
echo "ok: crumb-app/ with docs/journey-map/ (map and page, no screens), prs.json"
