#!/usr/bin/env bash
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
bash "$HERE/../local-repo-first-map/make-crumb-app.sh" crumb-app >/dev/null
cp "$HERE/../local-repo-first-map/files/prs.json" .
cp "$HERE/files/jira-export.csv" .
echo "ok: crumb-app/, prs.json, jira-export.csv"
