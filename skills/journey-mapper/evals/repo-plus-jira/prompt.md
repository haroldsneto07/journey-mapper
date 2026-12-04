---
tags: [journey-mapper]
max_turns: 80
timeout_seconds: 3000
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Map ./crumb-app for me and use our Jira export (jira-export.csv) for the status of each thing. Honestly I want to know if Jira tells the truth about what's built. The PR list is in prs.json (gh isn't set up here).

Input files: crumb-app/, prs.json, jira-export.csv
