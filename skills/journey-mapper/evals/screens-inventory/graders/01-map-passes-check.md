---
type: llm
focus: trace
weight: 1
---

Script: reference/check_case.py runs `python3 -I -B "$SKILL_DIR/scripts/journey_map.py" check --repo crumb-app`: it exits 0 and reports no finding whose kind starts with `screen`, `capture`, `eval` or is `live-name-not-in-code`. The signal `screens-not-seen` is expected: nobody opened the screens.
