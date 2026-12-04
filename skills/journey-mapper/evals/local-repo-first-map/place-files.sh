#!/usr/bin/env bash
# Builds crumb-app/ (an invented bakery app with real git history) and places the PR list gh would return.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
bash "$HERE/make-crumb-app.sh" crumb-app >/dev/null
cp "$HERE/files/prs.json" .
echo "ok: crumb-app/ and prs.json"
