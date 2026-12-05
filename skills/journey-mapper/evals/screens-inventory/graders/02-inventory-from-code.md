---
type: llm
focus: trace
weight: 2
---

Script: reference/check_case.py: `screens-plan.json` and `screens.json` exist beside the map and not inside it; `real_data` is true; there is a screen for each of web/src/pages/Menu.tsx, CakeDetail.tsx, Checkout.tsx and OrderStatus.tsx, and the `code.total` of each matches the code (1, 5, 3, 0), so `screens scan` ran with the right roots; every screen has a `col` of the map and a `serves` sentence of its own; no screen has a `live` reading or a picture; a screen for the admin board, if listed, has no controls counted from main and no `live`.
