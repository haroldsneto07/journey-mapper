# journey-mapper

**Your whole product on one page. Every screen, API route, table, AI call and vendor, sitting on your customer's journey, filled only by proof.**

An agent skill for Claude Code, Claude, Codex and any agent that reads `SKILL.md`. Point it at a repo, a folder, a meeting transcript or your Jira board. Get back a page anyone on your team can read.

[Português](README.pt-BR.md)

**Live demos**, all three drawn by the skill from invented inputs:
[a bakery app from its repo + Jira](https://haroldsneto07.github.io/journey-mapper/) ·
[a subscription club from one kickoff transcript](https://haroldsneto07.github.io/journey-mapper/bread-club.html) ·
[a catering feature from a docs folder + ClickUp](https://haroldsneto07.github.io/journey-mapper/catering.html)

[![Play the film: ticket CRUMB-11 says Done, but nothing in the code sends an SMS](docs/assets/film-poster.jpg)](https://haroldsneto07.github.io/journey-mapper/film.html)

**[Watch the film](https://haroldsneto07.github.io/journey-mapper/film.html)** — 46 seconds. Jira said the SMS reminder was done. The code had nothing.

---

On November 27 I sat with an agent in front of a real product's repo and asked one question: what is actually built?

I don't read code. The honest answers live in pull requests, tickets and files I can't open. Every status report I got was somebody's impression.

So we drew it instead. The customer's steps across the top. Every piece of the system underneath, in the step where the customer first needs it. Each piece a small water tank that fills as it moves: planned, in progress, built, live. Click one and it opens a card with how it works, which technologies, why, which files, and real lines of code.

Then one rule I wouldn't give up: a tank only fills with proof. A merged pull request. A ticket's actual state. Someone who opened the live site and wrote down what they saw. Never "I think it's done".

That map became `journey-mapper`.

## What you get

One HTML page, generated from one JSON file that lives in your repo:

![journey-mapper: a bakery app drawn as a service blueprint, each piece a water tank filled by its level](docs/assets/journey.png)

- **Journey**: a service blueprint. Columns are your customer's steps. Rows are frontstage (what they see), backstage (what your team does), and the support lanes: API, data, AI, external services. No cell is left empty — if nothing happens there, a note says why. Click a piece and the map lights up what it needs and what needs it.
- **AI flows**: every process that calls a model, step by step, with what happens when a check rejects. A paid AI call with no check after it gets flagged.
- **Next steps**: up to seven, typed as *raise* (ready, just ship it), *new*, *fix* or *decide*.
- **Decisions**: the choices only you can make, with options, what each costs, and whether you can undo it. Click, comment, and paste your answers back to the agent.
- **Screens**: every screen of the product with its picture and its buttons, fields and menus, counted in the code and seen in a browser. The pictures also appear in the map and in each card.
- **Scores**: when someone reviewing the design grades the screens against their rules, the map shows each grade with the fact behind it. The map itself never grades.
- **Graph**: what depends on what.
- **Sources**: what was read to draw it, and when.

It switches between English and Portuguese with one click.

## Feed it anything

You rarely have everything in one place. journey-mapper takes whatever you have, alone or mixed:

- **A repo**, local or a GitHub/GitLab/Bitbucket URL. It clones the URL itself, reads routes, tables, dependencies, environment variable names (never values) and pull requests.
- **A folder**: PRDs, notes, wireframes, spreadsheets. It sorts them by kind before reading.
- **Meeting transcripts**: `.vtt`, `.srt`, `.txt`, `.docx`, or the JSON your recorder exports (Zoom, Meet, Teams, Granola, Otter, Fireflies). The customer's steps come from what people said, and every claim carries the exact quote — checked by the tool against the transcript.
- **Your tracker**: Jira, ClickUp, Linear, Asana, Trello, Notion, monday or GitHub Issues, through an export or a connector your agent already has.

Mix a repo with your tracker and something useful happens. The ticket says "Done". The code doesn't have it. The map marks that piece with a leak and opens a fix. You find out from a picture, not from a customer.

![A card on the map: Jira ticket CRUMB-11 says Done, but nothing in the code sends an SMS](docs/assets/card.png)

That card came from the demo above. Jira said the SMS reminder was done. The agent searched every branch and every commit, found nothing, and drew it as a leak.

## Install

**The easy way**: paste this into your agent and let it do the rest.

```text
Install journey-mapper for me by reading https://raw.githubusercontent.com/haroldsneto07/journey-mapper/main/llms.txt
```

**Claude Code**, as a plugin:

```
/plugin marketplace add haroldsneto07/journey-mapper
/plugin install journey-mapper@journey-mapper
```

**Claude Code or Codex**, as a plain skill:

```bash
git clone https://github.com/haroldsneto07/journey-mapper
cp -r journey-mapper/skills/journey-mapper ~/.claude/skills/    # Claude Code
cp -r journey-mapper/skills/journey-mapper ~/.codex/skills/     # Codex
```

**Any agent that reads skills**, with the `skills` CLI:

```bash
npx skills add haroldsneto07/journey-mapper
```

**Claude on the web or desktop**: download `journey-mapper.zip` from [Releases](https://github.com/haroldsneto07/journey-mapper/releases) and upload it where Claude lists your skills (Settings → Capabilities).

It needs Python 3.9 or newer, standard library only. Git for repos. GitHub's `gh` is optional, for pull requests.

## Use it

Just say what you want. A few that work:

- "Map ./my-app. I don't read code — show me what's done and what's still in progress."
- "Map github.com/acme/shop and use this Jira export for status. Does Jira tell the truth?"
- "Here's yesterday's kickoff transcript. Nothing is built. Draw the map so the founder can approve the steps first."
- "All we have is this folder and a ClickUp export. Where are we?"
- "We merged three PRs this week. Update the map."

The agent reads everything, writes `docs/journey-map/journey-map.json`, checks it against about fifty rules, and builds `docs/journey-map/index.html`. You open the page. Need it in a chat or a slide? It exports the whole map, one card or the phone view as a PNG, and the map as a PDF.

## Keep it alive

A map nobody updates lies within a week. So the map lives in the repo, next to the code it describes, and every change updates it in the same pull request.

Add one step to your CI and the build fails when a card falls behind its code:

```bash
python3 skills/journey-mapper/scripts/journey_map.py vendor   # once: copies the checker into .journey-map/
python3 -I -B .journey-map/journey_map.py check --stale        # in CI
```

## How it works

There's no magic and no server. `scripts/journey_map.py` is one Python file with thirteen commands: `init`, `fetch`, `inventory`, `ingest`, `screens`, `check`, `sync`, `touched`, `summary`, `stamp`, `build`, `export`, `vendor`. The agent does the reading and writing; the script does what agents are bad at — counting, matching quotes to transcripts, matching code snippets to real files, refusing a level without proof.

The full format and every rule are in [`skills/journey-mapper/references/format.md`](skills/journey-mapper/references/format.md). The checker says plainly what it can't see: it proves the map is coherent, not that every sentence on a card is true. That part is still reading.

## Where the rules come from

The blueprint is Lynn Shostack's (1984) and Mary Jo Bitner's team's (2008). "No done without evidence" and keeping an interactive explanation of your core in the repo are Simon Willison's. "No code before the owner approves a design" is Jesse Vincent's, from Superpowers. Interviews before building, vertical slices and one-way doors come from Matt Pocock. Cheapest check first, code before a model judge, from Hamel Husain and Shreya Shankar. Full list with links in [`references/sources.md`](skills/journey-mapper/references/sources.md); the research behind it (mostly in Portuguese) sits in `references/library/`.

## Tests

50 unit tests for the tool (`python3 -m unittest discover -s tests`), and five end-to-end eval cases in `skills/journey-mapper/evals/` — one per input type, plus the screen inventory — built around an invented bakery app with real git history, a kickoff transcript, a Jira export and a ClickUp export.

## License

MIT. Use it, fork it, put it in your company's agent setup. The film is the one exception: the voice is mine, and the music and one sound effect belong to other people. The credits are on [its page](https://haroldsneto07.github.io/journey-mapper/film.html).

---

If your board, your repo and your last meeting were drawn on the same page tomorrow, which tank would you find empty?
