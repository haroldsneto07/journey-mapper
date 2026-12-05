---
name: journey-mapper
description: "Draws a whole product on one interactive page: a service blueprint whose columns are the customer's steps and whose boxes are every piece of the system (screens, back office, API, data, AI calls, outside services), each a water tank filled only by proof (merged PR, done ticket, a look at the live site) and each opening a card with how it works, technologies, reasons, files and real code. Builds it from any mix of a folder, a repo (local path or GitHub/GitLab URL), meeting transcripts and a project tracker (Jira, ClickUp, Linear, Asana, Trello, Notion, monday, GitHub Projects), and keeps it alive as the code moves. Use it for 'map my product/codebase', 'journey map', 'service blueprint', 'what is actually built vs planned', 'does Jira match the code', 'turn this kickoff transcript into a plan I can approve', 'explain the system to a non-technical founder', or onboarding someone to a repo. Not for: an emotions-only UX journey with no system behind it, an engineers-only C4 diagram, or a Gantt timeline."
---

# journey-mapper

`SKILL_DIR` is the folder that holds this file. Run the tool by its full path: `python3 -I -B "$SKILL_DIR/scripts/journey_map.py" <command>` (Python 3.9+, standard library only). `references/format.md` is the data format and every rule the check enforces; open it before you write the JSON.

**What you are making.** One page a person who does not read code can open and understand: the steps of the customer across the top, every piece of the system underneath in the step where it is first needed, and how far each piece really got. A level is never an impression; it is a merged PR, a ticket's state, or something someone opened and saw (Simon Willison: no "done" without evidence). The page is the interactive explanation of the product's core, kept in the repo.

## Steps

1. **Take stock of the inputs.** The user may hand you any mix of four kinds. Read the reference of each one you have before using it:
   - a **folder** of documents, designs, notes or code without git → `references/inputs/folder.md`
   - a **repo**, a local path or a cloud URL (GitHub, GitLab, Bitbucket) → `references/inputs/repo.md`
   - one or more **meeting transcripts** (.vtt, .srt, .txt, .md, .docx, JSON exports of Zoom, Meet, Teams, Granola, Otter, Fireflies) → `references/inputs/transcript.md`
   - a **project tracker**: an export file, or a connector/CLI you have (Jira, ClickUp, Linear, Asana, Trello, Notion, monday, GitHub Projects) → `references/inputs/tracker.md`

   With nothing given, ask once, in one message, what they have among the four. Inputs that disagree are the most useful thing the map can show: a ticket marked done with no code behind it, a step the owner described that no screen serves. Never smooth a disagreement over; put it on the map (step 6) and in the report.

2. **Where the map lives.** In a repo the user owns: `docs/journey-map/` of that repo (the defaults). Otherwise (transcripts, a tracker export, a docs folder, someone else's code): `journey-map/` in the current folder, with `--data journey-map/journey-map.json` and `--repo <the code folder>` when there is code. No map yet: `init --name "<product>" --customer "<who the product serves, with article>" --team "<who runs it>" [--repo-url URL] [--lang en|pt]`. A map exists: go to step 9 after a change; when `check` fails or the user criticizes it, redo the step the problem belongs to.

3. **Columns: the customer's steps.** In the order the person walks them, 8 to 12 for a whole product (3 at the least), each with what they do (`action`) and what they touch (`evidence`). From code: the routes, then what happens with no screen. From a transcript or a spec: the steps the people in it describe. Read `references/blueprint.md`. With no code yet (only a transcript, a spec, a design), follow `references/from-zero.md` instead of steps 4 to 6: nothing is built before the owner approves the design. Show the user the list of steps once before filling the cells, unless they asked you to run alone.

4. **Every cell.** Each column times each lane (Frontstage, Backstage, API, Data, AI, External services) gets its pieces, or a note that says why there is none. A front piece is what the person sees and does, not a page file. Working tools (the CI gate, the local stack) go in Foundation with `ceiling: 3`.

5. **Each card from the evidence** (`references/cards.md`). Open the main file and write how it works in the order things happen, each technology with its role, the reasons and the weak point, who chose, the files, whole lines copied for `snippet`, what is missing, what you did not check. A piece grounded in a meeting carries `said`: the exact words, checked by the tool against the transcript. A piece nobody approved is `"proposal": true`.

6. **Levels by proof.** `sync` reads PRs (`gh`, or `--from` a JSON list) and the tracker tickets in the map, and raises levels: never lowers, never sets 4. Level 4 needs `live`: open the published product and write what you saw; otherwise the piece stays at 3 and `unverified` says nobody looked (Addy Osmani: done means shown working). A ticket says "done" and the code does not have it: the piece keeps the ticket's level and gets a `leak` ("the ticket says done; no SMS is sent anywhere in the code") plus a "Fix:" piece. A ticket you could not check against code says so in `unverified`.

7. **AI flow, when the product calls a model.** One `flows` entry per process from trigger to delivery: the steps in order with their kind, what happens when one rejects, and the choices with their reasons. The signal `ai-without-check` marks a paid step with no check before the next paid one: the cheapest check first, code before a model judge (Hamel Husain).

8. **What comes next and what waits for the owner** (`references/next-and-decide.md`). `next`: up to 7 steps typed `raise`, `new`, `fix` or `decide`; work to come is never written inside a delivered piece. A choice that changes what the owner pays, where customer data lives, or ties them to a vendor is an owner `decision` with 2 to 4 options and says whether it can be undone (Matt Pocock: one-way and two-way doors). Other things only they can do or approve are `asks`.

9. **Update after a change.** `touched --base <before> --head <after>` lists the pieces whose files changed and the changed files no piece cites. Re-read each in the code: level, PRs, tickets, `how`, `tech`, `why`, `missing`, files, snippet. A claim you cannot confirm moves to `unverified`. Then step 8 again. In a repo, the map moves in the same PR as the code.

10. **Stamp, build, check.** `sync` (skip with no PRs and no tickets, and say so), `stamp`, `build`, then `check --stale` until it exits 0. Edit the JSON with a few lines of Python, never by retyping it. In a repo, commit the map in its own commit after the code it describes.

11. **Screens, when the product has screens that can be opened** (`references/screens.md`). List them in `screens-plan.json`, run `screens scan`, then read each screen in a browser you can drive with `scripts/screen_inventory.js` and `screens live` (picture included); with no browser, skip the live reading and say so (signal `screens-not-seen`). Build again. Scores of the screens come only from whoever reviews the design, in `evaluations.json`.

12. **Look at the page.** Open `docs/journey-map/index.html` (or `journey-map/index.html`) in a browser you can drive at 1440 and 390 px wide: each tab, one card, the EN/PT switch, no empty cell, a picture in each step that has one. Without a browser, say "page not looked at" in the report.

13. **Share it.** In Claude Code with the Artifact tool, publish `index.html` and write the address and date in `published`; elsewhere hand over the file, or offer GitHub Pages for a repo. For a chat, a slide or a document, `export` makes a PNG of the whole map, of one card (`--card <id>`) or of the phone view, and a PDF; each card also has a link of its own (`#card/<id>`). Before anything leaves the machine, check with the user when the page carries meeting quotes, a private repo's code snippets, ticket titles from a private tracker, or pictures of screens (with real customer data, only a private page). Offer `vendor` plus one CI line (`python3 -I -B .journey-map/journey_map.py check --stale`) so the map fails the build when it goes stale.

## When a step cannot be done

- Not a git repo: the tool reads the folder and skips branches and commits (signal `no-git`).
- A cloud repo you cannot clone (private, no credentials): say so and ask the user to run `gh auth login` or clone it themselves; map what the other inputs give meanwhile.
- No screen (a library, a pipeline, an internal tool): the columns are the steps of whoever uses it; under three real steps, say a journey map is the wrong tool and offer a plain architecture diagram.
- A piece you could not read (another repo, a vendor's console): `unverified` says so; never guess from a name.
- No code, no design work and no transcript: stop at the questions of `references/from-zero.md`.

## Report

Write it in the user's language, short, in this order:

1. **What this map is for** in one sentence, then the answer to any question they asked, in its own section.
2. **Where the map is**: the page path or published address, and how to open it.
3. **What it shows**: pieces per level, what rose and by which proof, what is a proposal, and the disagreements between inputs (ticket vs code, transcript vs screens), each named.
4. **What waits for them**: open owner decisions and asks, and the first next step.
5. **Not verified**: how many cards carry `unverified`, pieces proven only by a ticket, screens nobody opened, whether the page was opened in a browser, whether the published page is behind.

Feed it from `summary` (`--since <ref>` to show what changed). No jargon without a short gloss; numbers come from the tool, not from memory.

## References

- `references/format.md`: the data, the ruler, the tool's commands and every kind it reports.
- `references/inputs/folder.md`, `repo.md`, `transcript.md`, `tracker.md`: how to read each input.
- `references/blueprint.md` (steps 3, 4, 7), `references/cards.md` (steps 5, 9), `references/next-and-decide.md` (step 8), `references/from-zero.md` (a map before the code).
- `references/screens.md` (step 11): the screen inventory, the pictures and where scores of the screens come from; `scripts/screen_inventory.js` is the read-only script a browser runs.
- `references/sources.md`: where each rule comes from, with public links. `references/library/` holds the research reports behind them (most in Portuguese); `references/library.md` says which to open when. Never load the whole folder.
