# The journey map format

One JSON file describes a product on its customer's journey. `journey_map.py` checks it and builds one HTML page from it. Read this file when you write or repair the data; the checker names every rule below by its kind.

Contents: files · the level ruler · the views · top-level keys · a piece · tickets · quotes · AI flows · next steps · decisions and asks · screens and scores · the tool · what the check cannot see.

## Files

| path | what | written by |
|---|---|---|
| `docs/journey-map/journey-map.json` | the data, the only file an agent edits | the agent, with a few lines of script |
| `docs/journey-map/index.html` | the page: the template with the data inside; never edit by hand | `journey_map.py build` |
| `docs/journey-map/sources/` | normalized transcripts and tracker exports the quotes and tickets point to | `journey_map.py ingest` |
| `.journey-map/` (optional) | a copy of the tool, the template and `screen_inventory.js`, so CI or an agent without the skill can check and rebuild | `journey_map.py vendor` |
| `docs/journey-map/screens-plan.json` (optional) | which screens the product has | the agent |
| `docs/journey-map/screens.json` (optional) | the screen inventory: each screen with its controls, as the code has them and as a browser showed them; never edit by hand | `journey_map.py screens scan`, `screens live` |
| `docs/journey-map/captures/` (optional) | one picture per screen and width | `journey_map.py screens live --capture` |
| `docs/journey-map/evaluations.json` (optional) | scores of the screens against a ruler, each with its fact | whoever reviews the design (a design-review skill, say), never journey-mapper |

Inside a repo the map lives in `docs/journey-map/`. With no repo of the user's (a transcript, a tracker export, someone else's code), it lives in `journey-map/` of the current folder: pass `--data journey-map/journey-map.json` and, when there is code, `--repo <folder with the code>`.

Edit the JSON with a short script (load, change, `json.dump(data, f, ensure_ascii=False, indent=1)`), never by retyping it: a real map passes 100 KB, and a reformatted file hides the real change in the diff.

## The level ruler: five levels, each with its proof

A level is never an impression. It is the state of a pull request, a ticket, or a recorded check.

| n | name | means | proof the check requires |
|---|---|---|---|
| 0 | Not started | nothing built | none. A piece nobody approved carries `"proposal": true` |
| 1 | Planned | the owner approved a plan or design | `plan`: the path of the approved spec, the ticket, or the owner's words with the date and where they said it |
| 2 | In progress | code is being written or waits for review | an open PR, or a ticket whose stage is `doing` or `review`; nothing merged or done |
| 3 | Built | merged on the main branch | a merged PR, a ticket at stage `done` or `released`, or `"existing": true` (already in the code with no PR or ticket trail: inherited code, direct commits, a plain folder) |
| 4 | Live | published and looked at | level 3's proof plus `live`: `{"d": "2026-12-04", "how": "what was opened or run and what it showed", "url": "optional"}` |

- The water in each box is `level / ceiling`. The ceiling is 4; a working tool that never ships (lane `tool`) has `"ceiling": 3`.
- No percentage, anywhere: a key named `progress`, `percent`, `pct` or `percentage` fails (`percent-invented`).
- A merged PR or a done ticket puts the piece at 3 or more. What is still missing goes in `missing`, never in a lower level.
- A level never goes down. A delivered piece with a defect keeps its level and gets a `leak` (see "Next steps").
- A ticket is a person's claim. When the code is readable and the feature is not in it, the piece keeps the ticket's level and gets a `leak` that says "the ticket says done; the code has no …". A ticket you could not check against code says so in `unverified`.

## The views on the page

1. **Journey**: a service blueprint (Shostack 1984; Bitner, Ostrom and Morgan 2008). Columns are the steps of the person the product serves, 3 to 12 (8 to 12 for a whole product). Rows from top to bottom: Physical evidence, Customer actions, *line of interaction*, Frontstage, *line of visibility*, Backstage, *line of internal interaction*, Support processes split into API, Data, AI and External services. A strip below, Foundation, holds working tools that are not part of the service. Each lane has its own colour and icon, and the water in a box shows its level (`3/4` is also written on it). On screen, a click on a step's title opens its actions and evidence, and the dot of an empty cell says why nothing is there; print and export show all of it. A click on a piece opens its card and lights up what it needs and what needs it. One button fits the whole map in view.
2. **One tab per AI flow** (`flows`), only when the product calls a model.
3. **Next steps**, when `next` has steps.
4. **Decisions**, when a decision or an ask waits for the owner. It is the first tab when anything waits.
5. **Screens**, when `screens.json` exists: one screen at a time, picked in a dropdown, its picture beside its controls by type. The same pictures appear in the Frontstage lane (one per step, the others behind "+N") and in the card of each piece a screen names.
6. **Scores**, when `evaluations.json` exists: one row per screen, one column per rule, the fact behind each mark at one click.
7. **Graph**: the same pieces, a line from each piece to what it needs (`deps`).
8. **Sources**: what was read to draw the map, and when.

The views share one row with Journey first and at most five entries: past five, the AI flows fold into one dropdown, and when that is not enough the last views join it under "More".

**No cell of the blueprint is empty.** Every column has, in every lane, a piece or a note in `notes[column][lane]` that says why there is none ("No AI at this step."). An empty cell is a question nobody answered.

A link ending in `#card/<piece id>` opens that piece's card, so one card can be shared. The page has an EN/PT switch for its own labels. The text of the cards is whatever language you write it in: write it in the language the user writes to you.

## Top-level keys

```json
{
 "schema": 1,
 "project": {"name": "Crumb & Co.", "short": "Crumb", "customer": "the customer", "team": "the bakery team",
             "repo": "https://github.com/owner/repo", "branch": "main", "lang": "en"},
 "updated": "2026-12-04",
 "reviewed": "2026-12-04",
 "published": {"url": "", "d": ""},
 "sources": [{"kind": "repo", "ref": "https://github.com/owner/repo @ 652c14c", "read": "2026-12-04", "note": "main branch, 41 files read"}],
 "prs": [{"n": 3, "title": "Pay with Stripe", "state": "merged", "add": 313, "del": 5, "files": 9}],
 "tickets": [{"key": "CRUMB-12", "title": "Order confirmation e-mail", "status": "In Review", "stage": "review", "url": "", "tool": "jira"}],
 "columns": [{"k": "pay", "name": "Pay", "action": "Picks a pickup time and pays.", "evidence": "Checkout page."}],
 "pieces": [],
 "notes": {"pay": {"ai": "No AI at this step."}},
 "flows": [],
 "next": [],
 "asks": [],
 "footer": ["The live site was not re-checked this round."]
}
```

- `schema` is 1. `project.name`, `customer` and `team` are required: the page uses `customer` and `team` in its lane labels ("what the customer sees"). `repo` is optional: with it, files, PRs and commits become links. `branch` is the main branch (default `main`). `lang` is the page's default label language, `en` or `pt`.
- `updated` is set by `stamp`. `reviewed` is the date the whole evidence was last read against the map; a partial re-read does not move it (say which pieces in `footer`).
- `sources`: one entry per input read. `kind` is `repo`, `folder`, `transcript` or `tracker`; `ref` is the path, URL or file (with the commit for a repo); `read` the date. The page lists them in the Sources tab. A map with no source gets the signal `no-sources`.
- `prs[].state` is `open`, `merged` or `closed`. `n` is the number.
- `columns[]`: `k` is a short key without spaces (never `foundation`); `name` two or three words, verb first; `action` what the person does; `evidence` what they touch. All four required.

## A piece (`pieces[]`)

| field | required | content |
|---|---|---|
| `id` | yes | short, unique, stable |
| `col` | yes | a column key, or `foundation` for a working tool |
| `lane` | yes | `front`, `back`, `api`, `data`, `ai`, `external`; `tool` only with `col: "foundation"` |
| `name` | yes | what the owner would call it ("A paid order is never lost"), not a file name |
| `level` | yes | 0 to 4, by the ruler |
| `ceiling` | a tool | 3 for a piece in lane `tool` |
| `prs` | yes | PR numbers that are in `prs`; `[]` when none |
| `tickets` | no | ticket keys that are in `tickets` |
| `existing`, `proposal` | no | `true` when it applies (see the ruler) |
| `plan` | level 1 | where the approved plan is |
| `live` | level 4 | the proof it is published and was looked at |
| `what` | yes | one sentence: what it does for the business |
| `how` | yes | how it works, read from the evidence, at least 100 characters. "Already existed" is not an answer |
| `tech` | yes | list of `[technology, its role here]`; a technology on a built piece is in the repo's manifests |
| `why` | yes | list: why these choices, the weak point included |
| `who` | yes | who chose, and when (the owner, an earlier team, a PR, a meeting) |
| `files` | yes | list of `[path, branch]`, main file first; `[]` only for a piece with no code yet |
| `snippet` | no | 2 to 8 whole lines copied from a cited file, never retyped |
| `said` | no | quotes from a transcript that ground the piece (see "Quotes") |
| `missing` | yes | what is still missing, or "Nothing known." |
| `unverified` | no | what you did not open, run or check |
| `deps` | yes | ids this piece needs to work; `[]` when none |
| `decision` | a piece not yet decided | the open or taken choice behind it |
| `leak` | a delivered piece with a known defect | `{"text": "what is wrong, as the owner would see it", "fixed_by": "id of the correction piece"}` |
| `commit` | written by `stamp` | `{"h": "652c14c", "d": "2026-12-04", "ref": "main"}` |

While a piece's `decision` is open, `tech`, `why`, `who`, `files` and `missing` may be empty and `how` short; `what` is still required, and the level stays 0.

A piece with level 2 or more cites at least one file (`built-without-file`). The one exception is a piece whose only proof is a ticket you could not check against code: it carries `tickets` and an `unverified` that says the code was not read, and the check prints the signal `ticket-only` instead.

## Tickets (`tickets[]`)

Filled by `journey_map.py ingest tracker` from a Jira, ClickUp, Linear, Asana, Trello, GitHub, Notion or monday export, or written by you from a connector's answer in the same shape.

```json
{"key": "CRUMB-12", "title": "Order confirmation e-mail", "status": "In Review", "stage": "review", "url": "https://…", "tool": "jira", "updated": "2026-11-30"}
```

`status` is the tool's own word; `stage` is one of `backlog`, `todo`, `doing`, `review`, `done`, `released`, `canceled`. `sync` raises a piece to 2 for a ticket in `doing` or `review`, to 3 for `done` or `released`. A `canceled` ticket proves nothing. Keys are unique (`id-duplicate`); a piece names only keys that exist (`ticket-unknown`).

## Quotes (`said`)

`said` grounds a piece in what a person actually said: `[{"q": "exact words", "who": "Ana, bakery owner", "src": "sources/kickoff-2026-11-03.txt"}]`.

- `src` is relative to the folder of `journey-map.json` (normally a file `ingest transcript` wrote into `sources/`).
- The check looks for `q` in `src`, ignoring case, spacing and the style of quotes and dashes. Not found: `quote-not-real`. Source file absent (kept out of the repo on purpose): signal `source-not-found`.
- Quotes appear on the page. Before publishing a page with quotes, make sure the user is fine with those words being seen; a role ("bakery owner") is enough for `who`.

## AI flows (`flows[]`)

```json
{"k": "message", "name": "Cake message", "approved": false,
 "steps": [{"id": "ai-msg", "kind": "ai", "name": "Suggest a message", "text": "A model writes three short messages.", "onfail": ""}],
 "notes": [{"title": "Check cheap things first", "text": "…", "alert": false, "list": [], "table": {"head": [], "rows": []}, "snippet": ""}]}
```

Every `steps[].id` is a piece id (`flow-step-unknown`). `kind` is `trigger`, `code`, `ai`, `judge` or `person` (`flow-kind-unknown`). `onfail` says what happens when that step fails or rejects. In `notes` only `title` and `text` are required. At most three flows (`flows-count`). `approved: false` shows a banner: proposed, not yet approved. Signal `ai-without-check`: a paid `ai` step with no `judge` or `person` before the next `ai` step.

## Next steps (`next[]`)

At most seven, in the order that unblocks the most; fewer is fine.

```json
{"n": 1, "kind": "raise", "size": "small", "title": "Publish the order e-mail", "who": "the team", "why": "It is merged and only waits for the deploy.", "pieces": ["mail"], "here": {"mail": "Deploy and send one test order."}}
```

| `kind` | means | what changes on the map |
|---|---|---|
| `raise` | the piece is ready and only needs to move up (merge, publish, check live) | the water rises; no new piece. Never name a piece already at its ceiling |
| `new` | the product does not do this yet | a new piece at level 0, `proposal` |
| `fix` | a defect | on a delivered piece (3 or 4): it gets `leak`, and a new piece "Fix: …" is born. On a piece still in progress: the defect goes in its `missing` |
| `decide` | nothing moves until the owner chooses or acts | a piece carries an open `decision`, or an `ask` waits |

- `size`: `small` (one sitting), `medium` (a few days), `large` (split it before starting).
- `pieces` are the ids the step touches; `here` says, for each of them, what happens to it. Each of those boxes shows the step on the page.
- `step-full-tank`: a `new` or `fix` step whose pieces are all delivered with no leak (work written inside a full tank), or a `raise` step naming a piece at its ceiling.
- With nothing built yet, the first step that is not `decide` is a thin slice through the lanes: one screen, one route, one table, published to a test address. Signal `first-step-one-lane` when it stays in one lane.

## Leaks (`leak`)

A delivered piece (level 3 or 4) with a defect keeps its level and gets `{"text": "…", "fixed_by": "<id>"}`. A new piece is born beside it, "Fix: …", level 0, `proposal: true`, with `deps` pointing to the leaking piece. One fix may close several leaks. A defect seen only on a developer's machine says so. The mark leaves when the fix is live: `leak-fixed` asks for it then. A defect on a piece below level 3 is not a leak: it goes in `missing` (`leak-incomplete`).

## Decisions and asks

A piece whose technology or rule is not chosen yet carries `decision`:

```json
{"question": "Where do we keep the orders?",
 "options": [{"k": "A", "name": "Managed Postgres", "gain": "backups and sign-in in one place", "cost": "one more monthly bill"},
             {"k": "B", "name": "SQLite on the server", "gain": "no new bill", "cost": "backups are on us"}],
 "recommended": "A", "who": "owner", "state": "open", "undo": "Hard to undo after real orders exist."}
```

- 2 to 4 options, each with what it gains and what it costs, in words the owner can weigh: money per month, who sees the data, time to the first sale, what happens if the vendor closes. Never invent a price: write "price not checked" and say so in `unverified`.
- `who` is `owner` when the choice changes what they pay, where customer data lives, ties the product to a vendor that is hard to leave, or changes what was promised; otherwise `team`. Owner decisions appear in the Decisions tab; `undo` says whether the choice can be undone later.
- `state` is `open` or `taken`. Taken: add `"chosen": "A", "d": "2026-12-04", "by": "Ana"`, then fill `tech`, `why`, `who` from it. Keep the options: they are the record of what was left out.
- `decision-incomplete`, `decision-open-above-zero` (an open decision on a piece above level 0). Signal `decision-waiting` counts the owner's open decisions.

`asks[]` are the other things that wait for the owner, one card each in the Decisions tab:

```json
{"id": "approve-map", "kind": "approve", "title": "Approve the steps and screens of this map", "why": "Nothing is built before you approve the design.", "recommend": "Approve, then build the first slice.", "effect": "The proposals become Planned (level 1).", "pieces": []}
```

`kind` is `approve` (a design or proposal to approve before building), `task` (something only the owner can do: buy a domain, create an account; never paste a key or password into the page) or `accept` (a delivered slice to accept). `id`, `kind`, `title` and `why` are required (`ask-incomplete`). The page records clicks and comments in the browser and builds a text the owner pastes back into the conversation: a click on the page never authorizes anything by itself.

## Screens and scores

Optional, for a product with screens that can be opened. The order of work is in `screens.md`. Two readings of each screen are kept apart, and neither judges it: the code says what can exist; a browser says what was there.

A screen is what a person has in front of them at one address or one menu choice. A front piece is one thing the person sees and does there: one screen shows one or more pieces, and a piece may appear on more than one screen. A screen only the team uses (an order board) is a screen too, and names the Backstage piece it shows.

### The plan (`screens-plan.json`, written by the agent)

```json
{"real_data": true, "frame": "web/src/App.tsx#Layout",
 "screens": [{"id": "checkout", "name": "Checkout", "group": "Order", "col": "checkout",
              "serves": "Leaves a name and e-mail and pays.", "address": "/checkout",
              "root": "web/src/pages/Checkout.tsx#Checkout", "pieces": ["checkout-form"], "same": ""}]}
```

- `id` is short and stable and names the picture files: letters, digits, dot, hyphen and underscore. `name` is the word the menu uses; `group` the area of the product it sits under; `col` the column of the map where the person uses it; `serves` one sentence: what the person does on this screen.
- `address` is the route, or the menu choice in a product without a router. `root` is the screen's root component, `file#Component` when the file has more than one. A screen with no `root` (another application, a vendor's page) is listed with an empty `code` and `scan` says so.
- `pieces`: the pieces seen there, of the lanes `front` or `back`; `[]` when the map has no piece for it yet, said in the report. `same`: the id of another screen that is the same component with other data; its controls count once.
- `frame`: the component of the side menu or top bar. Its names are listed once, outside the screens.
- `real_data`: `true` when any screen was, or will be, opened with real customer data.

### The inventory (`screens.json`, written only by the tool)

```json
{"schema": 1, "d": "2026-12-05", "real_data": true,
 "source": {"code": "4 screen(s) read in the code by `journey_map.py screens scan`", "live": "staging site, in the agent's browser, 1440 and 390 wide"},
 "frame": {"link": ["Menu", "Orders"]},
 "screens": [{"id": "checkout", "name": "Checkout", "group": "Order", "col": "checkout", "serves": "...", "address": "/checkout",
   "pieces": ["checkout-form"], "root": "web/src/pages/Checkout.tsx#Checkout", "files": ["web/src/pages/Checkout.tsx"], "n_files": 1,
   "captures": [{"file": "captures/checkout-1440.png", "width": 1440, "d": "2026-12-05"}],
   "code": {"total": 3, "types": {"button": {"n": 1, "unnamed": 0, "names": [{"label": "Pay now", "n": 1, "where": "web/src/pages/Checkout.tsx:23"}]}}},
   "live": {"d": "2026-12-05", "width": 1440, "total": 3, "live_only": 0, "scroll": 1, "first_view": 3,
            "types": {"button": {"n": 1, "unnamed": 0, "names": ["Pay now"]}},
            "narrow": {"d": "2026-12-05", "width": 390, "total": 3, "scroll": 1.4, "first_view": 2}}}]}
```

- `code`, by `screens scan`: the controls in the screen's root component and in the components it uses, four levels deep (`--depth`). A component named like a control (`Button`, `Select`, `Dialog`, `DropdownMenu`, or a name ending in one of these words) counts once where it is used and is not opened. A name comes from `aria-label`, `label`, `placeholder`, `title`, `alt` or the plain text inside a button or link; a name built while the page runs is not in the code and counts in `unnamed`.
- `live`, by `screens live`: what `scripts/screen_inventory.js` found on the open screen at one width. `scroll` is the page height over the window height, `first_view` the controls visible without scrolling. A reading at a narrower width never replaces a wider one: its numbers go to `live.narrow`.
- Control types, the only ones: `button`, `field` (text), `date`, `select`, `menu`, `tab` (tabs and segmented switches), `switch` (on/off), `checkbox` (checkboxes and radios), `file` (upload), `link`, `dialog`, `panel` (side panels and drawers).
- `scan` keeps the live readings and pictures already there, and names the screens that left the plan. The inventory is as old as its date `d`; `touched` lists the screens whose files changed.

**Customer data never enters the inventory.** With `real_data: true`, a name seen live is kept only when the code of that screen (its twin's, or the frame's) has the same name; every other one, which may be a person, a company or a message, is counted in `live_only` and never written. The script never reads what is typed in a field. A hand-edited `names` with a name the code does not have fails (`live-name-not-in-code`).

**Pictures of real data never enter git.** With `real_data: true`, `screens live` writes a `.gitignore` inside `captures/`, and a picture git tracks fails (`capture-tracked`). The pictures are published only beside a private page. A file under 200 pixels on a side is refused: it is not a picture of a screen. Cover a key, a token or a password hint before the picture is saved. A picture listed and not in the folder shows on the page as "picture not published" (signal `capture-missing`).

### The scores (`evaluations.json`, written by whoever reviews the design)

The map shows; it does not judge. Whoever reviews the design (a design-review skill, or a person) writes this file and brings the ruler with it; journey-mapper never writes or corrects a score. The tool checks that every score has its fact, and the page draws the Scores view.

```json
{"schema": 1, "evaluations": [{
  "id": "rules-2026-12-05", "name": "Five design rules", "target": "the shop as built on main",
  "d": "2026-12-05", "by": "who scored (never who built the screen)", "method": "widths, what was measured, what was not",
  "reference": false, "scale": {"2": "meets", "1": "in part", "0": "does not meet"},
  "ruler": [{"k": "one-screen", "name": "One screen, no scroll", "question": "Does the screen say what the person needs without scrolling?"}],
  "screens": [{"screen": "checkout", "name": "Checkout",
               "notes": {"one-screen": {"n": 1, "fact": "fits at 1440 and scrolls 1.4 screen heights at 390", "ev": "captures/checkout-390.png"}}}],
  "unverified": "The admin board was not scored."}]}
```

- `screen` is the id of a screen in `screens.json`; a screen of a prototype, which is not in the inventory, has only `name`. With an inventory, an id it does not have fails (`eval-screen-unknown`).
- Every screen has a note for every rule of `ruler`: `n` is 2, 1 or 0 with `fact` (what was measured or seen, with its number) and `ev` (the picture, the measure or the step of a proof); or `n` is `null` and `fact` starts with "not measured:" or "does not apply:" and gives the reason.
- At most three evaluations: the newest of each target; one marked `reference: true` is shown for comparison and named so.
- The page gives, per rule, how many screens earn each answer, and the fact behind any mark at one click. It gives no single grade of the product.

### Kinds and signals

Fail: `screens-invalid`, `screens-misplaced` (the inventory written inside `journey-map.json`), `screen-incomplete`, `screen-duplicate`, `screen-column-unknown`, `screen-piece-unknown` (a piece that is not `front` or `back`), `screen-same-unknown`, `screen-type-unknown`, `screen-count-mismatch` (`total` is not the sum of the types), `capture-invalid`, `capture-tracked`, `live-name-not-in-code`; `evals-invalid`, `evals-misplaced`, `evals-count`, `eval-incomplete`, `eval-duplicate`, `eval-scale`, `eval-note-missing`, `eval-note-empty`, `eval-screen-unknown`. `check --stale` fails with `page-stale` when either file changed after the page was built.

Signals: `screens-not-seen` (screens only read in the code), `front-without-screen` (a delivered front piece no screen names), `capture-missing`.

## The tool

Run `python3 -I -B <skill>/scripts/journey_map.py <command>`. Every command takes `--repo DIR` (where the code is, default the current folder), `--data FILE` (default `<repo>/docs/journey-map/journey-map.json`) and `--json`. Exit 0 pass, 1 fail, 2 usage, 3 a needed program or file is missing. Last line: `RESULT: PASS|FAIL|SKIP <reason>`.

| command | does |
|---|---|
| `init --name N [--short S] [--customer C] [--team T] [--repo-url URL] [--branch B] [--lang en\|pt]` | writes the skeleton; never overwrites a map |
| `fetch URL [--dest DIR]` | clones a cloud repo (GitHub, GitLab, Bitbucket, any git URL) into a cache folder, or updates it; prints the folder to pass as `--repo` |
| `inventory [--no-gh]` | read-only facts: dependencies, screens, API routes, tables, outside services and AI SDKs, outside addresses in the code, env var names (never values), documents by kind (specs, designs, transcripts, tracker exports), branches, PRs |
| `ingest transcript FILE… [--out DIR]` | turns .vtt, .srt, .txt, .md, .json and .docx transcripts into numbered plain text in `sources/`, lists speakers and length |
| `ingest tracker FILE [--tool auto\|jira\|clickup\|linear\|asana\|trello\|github\|notion\|monday\|generic] [--map "Status=stage"]…` | reads a CSV or JSON export, maps each status to a stage, merges the tickets into the map; refuses while a status has no stage |
| `check [--stale]` | every rule in this file; `--stale` also fails when a piece's main file changed after its stamp, or the page does not carry the current data (map, inventory and scores) |
| `sync [--from FILE] [--no-gh]` | refreshes `prs` (from `gh`, or a JSON file) and raises levels from PRs and tickets: never sets 4, never lowers |
| `touched --base REF [--head REF]` | the pieces whose files changed between two commits, the changed files no piece cites, and the screens to re-read |
| `summary [--since REF]` | for the report: pieces per level, proposals, unverified cards, open decisions, leaks, screens (opened, with a picture, controls without a name), scores, and what changed since REF |
| `stamp` | writes `commit` on every piece from the last commit of its main file, and `updated` |
| `build [--out FILE] [--no-fonts]` | runs `check`, then writes `index.html` with the map, and the inventory and scores when they exist; refuses when the check fails |
| `export [--png FILE] [--pdf FILE] [--card ID] [--mobile] [--lang en\|pt] [--scale 1\|2]` | renders the built page with a local Chrome, Chromium, Edge or Brave (or `$JOURNEY_MAPPER_BROWSER`): the whole map as one PNG, one card (`--card`), the phone view (`--mobile`), or a landscape PDF. With no file named, writes `journey-map.png` beside the page |
| `vendor` | copies the tool, the template and `screen_inventory.js` into `<repo>/.journey-map/` for CI |
| `screens scan [--plan FILE] [--depth N] [--date D]` | reads `screens-plan.json` and counts in the code the controls of each screen; writes `screens.json`, keeping the live readings and pictures already there; says which screens it could not read |
| `screens live --id ID [--from FILE] [--capture IMG] [--width N] [--source TEXT] [--date D]` | adds to one screen what a browser showed (the `INV::` text `screen_inventory.js` leaves in `window.__screen_inv`, saved to a file) and/or a picture, copied to `captures/<id>-<width>.<ext>`; `--source` says where, in which browser and by whom |

Kinds that fail: `data-missing`, `json-invalid`, `schema-unknown`, `project-incomplete`, `field-missing`, `id-duplicate`, `column-incomplete`, `column-unknown`, `columns-count`, `lane-unknown`, `level-unknown`, `level-above-ceiling`, `tool-ceiling`, `percent-invented`, `tech-missing`, `tech-without-role`, `tech-not-in-stack`, `why-missing`, `how-too-short`, `pr-unknown`, `pr-state-unknown`, `ticket-unknown`, `ticket-stage-unknown`, `dep-unknown`, `level-without-proof`, `level-mismatch`, `plan-missing`, `live-without-evidence`, `proposal-with-level`, `built-without-file`, `file-missing`, `snippet-not-real`, `quote-not-real`, `cell-empty`, `note-orphan`, `flow-step-unknown`, `flow-kind-unknown`, `flows-count`, `decision-incomplete`, `decision-open-above-zero`, `leak-incomplete`, `leak-fixed`, `step-incomplete`, `step-unknown-piece`, `step-kind-unknown`, `step-full-tank`, `ask-incomplete`, `source-incomplete`, the kinds of "Screens and scores" when those files exist, and with `--stale`: `piece-stale`, `page-stale`. Commands add their own: `data-exists` (init), `fetch-failed` and `git-missing` (fetch), `transcript-unreadable`, `tracker-unreadable` and `status-unmapped` (ingest), `file-missing` (stamp), `template-missing` and `page-script-invalid` (build), `page-missing`, `browser-missing` and `export-failed` (export).

Signals (printed with `signal:`, exit unchanged): `no-git`, `no-sources`, `ticket-only`, `source-not-found`, `ai-without-check`, `decision-waiting`, `proposal-at-level-one`, `first-step-one-lane`, `publish-stale`, `stamp-not-pushed`, `screens-not-seen`, `front-without-screen`, `capture-missing`, `pr-closed` and `pr-not-synced` (sync), `no-speakers` and `ticket-duplicate` (ingest), `node-missing` (build), `no-baseline` (summary), `export-size-missing` and `export-cut` (export).

`tech-not-in-stack` is deliberately narrow: it fires only for a framework that cannot be used without its package (Next.js, React, Vite, Express, Drizzle, Tailwind, FastAPI, Django and the like) named on a built piece when no manifest lists the package. It exists because a first map was once filled from an example that named Next.js and Supabase in a React, Vite and Postgres repo.

## What the check cannot see

It checks structure, proofs, and that files, snippets and quotes exist. It does not check that a description is true: that is read from the code by you, and what you did not read goes in `unverified`. In the first rehearsal of the original tool on a real product, the check passed six cards that an agent who opened the files found wrong (a price computed somewhere else, a library named and never imported, a proposal that looked built). A map that passes is coherent, not verified.
