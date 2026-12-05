# Screens: every screen with its picture and its controls

Read this when the user asks for screens, screenshots, a screen inventory, buttons, fields or menus, or when the product has screens that can be opened. The format and every rule are in `format.md`, section "Screens and scores"; this page is the order of work.

What the user gets: in the map, one picture per step in the Frontstage lane and the picture inside the card of each piece a screen shows; in the Screens view, one screen at a time with its buttons, fields, selects and menus, as the code has them and as a browser showed them. It lets someone who does not read code see the whole product without opening it screen by screen.

## Order of work

1. **List the screens** in `docs/journey-map/screens-plan.json` (beside `journey-map.json`). Start from `inventory` (routes) and from the menu in the code; a product without a router keeps its screens in one switch (a `view` union, a tab state): read that file. One row per thing a person can have in front of them: the pages of the menu, and also the sign-in, a public page, a screen reached only from another one, a screen only the team uses. For each: `id`, `name` (the word the menu uses), `group`, `col` (the step of the map where the person uses it), `serves` (one sentence: what the person does there), `address` (the route, or the menu choice that opens it), `root` (`file#Component`), `pieces` (the front pieces seen there, or the Backstage piece when the screen is the team's; `[]` when the map has no piece for it, and the report says which screen has none). Two menu entries that open the same component with other data: the second says `same`. Set `real_data: true` when any screen will be opened with real customer data. Name the component of the side menu or top bar in `frame`.

2. **Count in the code.** `python3 -I -B "$SKILL_DIR/scripts/journey_map.py" screens scan`. Read what it prints: a screen "not read in the code" has a wrong `root`, lives outside the repo or only on another branch (the scan reads the folder as it is checked out); fix the plan, or leave it and say so. The frame line says how many of its controls have no name in the code: a menu drawn from a list gets its names only live. Open two or three rows of `screens.json` against their files: a design system whose components are not named like controls (a `Pill` that acts as a button) is undercounted, and the report says it.

3. **Read each screen live**, in a browser you can drive: the built-in browser tool of your app, Playwright (`page.evaluate`), or Chrome DevTools. For each screen and width (1440; 390 too when the product is used on a phone):
   - open the address and wait until the screen finished loading; click nothing that writes (no submit, no delete, no "mark as read");
   - run the whole of `scripts/screen_inventory.js` as one expression, then read `window.__screen_inv` (in pieces with `.slice()` when your tool cuts long results) and save the `INV::...` text to a file outside the repo;
   - take a screenshot of the window and look at it first: cover a key, a token or a password hint before it is saved;
   - `screens live --id <id> --from <file> --capture <picture> --source "<where it was opened, in which browser, by whom>"`.
   With no browser you can drive, or a sign-in nobody can pass, skip this step: the inventory stays with the code reading, `check` prints the signal `screens-not-seen`, and the report says so under "Not verified". Never write a `live` block or a picture by hand.

4. **Connect to the map.** `check` prints `front-without-screen` for delivered front pieces no screen names: add them to a screen's `pieces`, or say in the piece's `unverified` that its screen was not found. A front piece a screen shows, which somebody saw working on the published product, may rise to level 4 with its `live` proof; one only opened on a test copy stays at 3.

5. **Build and look.** `build`, then `check --stale`. Open the page in a browser (`file://` pages may not run scripts in some tools: serve the folder on 127.0.0.1): a picture in each step that has one, the Screens view with its dropdown, a screen without a picture showing "picture not published", the card of a piece with its screen.

6. **Publish the pictures only with a private page.** The pictures are files beside the page (`captures/`): publish them together with `index.html` (in Claude Code, the Artifact tool with the map's folder as `root` and each picture listed in `files`), private. Never publish pictures of real data anywhere else and never commit them: with `real_data: true` the check fails on a tracked picture (`capture-tracked`). Without a private place to publish, the pictures stay beside the page on the user's machine.

## Keeping it true

- After a change a person can see, `touched` lists the screens to re-read: run `screens scan` again and open those screens again. The inventory's date is on the page.
- A new screen is a new row of the plan, then `scan`. A screen removed from the plan leaves the inventory, and `scan` names it.

## In the report

Under what the map shows: how many screens, how many were opened and where, how many controls have no name in the code (a screen reader cannot say what they are). Under "Not verified": the screens nobody opened, the widths not looked at, and that the code reading misses names built while the page runs. Say that opening the screens wrote nothing, or what it did change.

The inventory lists; it does not judge. Whether a screen has too many controls, too much text or the wrong first action is a design finding: hand the inventory to whoever reviews the design (a design-review skill, or a person). When they score the screens, their scores go in `evaluations.json` and the page shows them in Scores after the next `build`. Never write or correct a score yourself; when `check` fails on that file, say which note lacks its fact and hand it back to the reviewer.
