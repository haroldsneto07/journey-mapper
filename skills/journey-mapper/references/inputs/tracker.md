# Input: a project tracker

Jira, ClickUp, Linear, Asana, Trello, Notion, monday, GitHub Issues or Projects. The tracker says what people believe is planned, in progress and done. The map shows where that belief and the code agree, and where they do not.

## Get the tickets

Use the first that works:

1. **A connector or MCP server you already have** (Atlassian/Jira, ClickUp, Linear, Asana, Notion, monday, GitHub). Pull the tickets of the project the user names (key, title, status, URL, updated date) and save them as JSON: a list of objects with those fields. Ask which project, board or list when there are several; never pull a whole workspace.
2. **A CLI**: `gh issue list --state all --json number,title,state,stateReason,url,updatedAt --limit 500 > issues.json`; `gh project item-list <n> --owner <org> --format json > items.json`; `jira issue list --plain --columns key,summary,status` saved as CSV.
3. **An export the user downloads**: Jira (Filters → Export → CSV), ClickUp (list → ··· → Export → CSV), Linear (Settings → Export → CSV), Asana (project → Export → CSV), Trello (Board → Print and export → JSON), Notion (database → ··· → Export → CSV), monday (board → Export to Excel, then save as CSV).

Then `ingest tracker <file> [--tool jira|clickup|…]` (the tool is guessed from the columns when left out). It reads CSV or JSON, finds the key, title, status, URL and updated date columns by their usual names, maps each status to a stage, and merges the tickets into the map's `tickets` (same key: replaced). It writes nothing while a status has no stage.

## Statuses and stages

| stage | usual statuses | effect on a piece that names the ticket |
|---|---|---|
| `backlog` | Backlog, Icebox, Triage, Ideas | none |
| `todo` | To Do, Ready, Selected for Development, Open | none (a planned ticket can be the `plan` of a level-1 piece) |
| `doing` | In Progress, Doing, In Development | level 2 |
| `review` | In Review, Code Review, QA, Ready for QA, Testing | level 2 |
| `done` | Done, Closed, Complete, Resolved | level 3 |
| `released` | Released, Deployed, Shipped, Live | level 3 (level 4 still needs `live`: someone looked) |
| `canceled` | Won't Do, Cancelled, Duplicate, Rejected | none |

Common Portuguese statuses (A fazer, Em andamento, Em revisão, Concluído, Cancelado…) are known too. A status the tool does not know ("Blocked", "Waiting for client", a team's own column) stops the ingest with `status-unmapped`. Decide from what the status means on that board, not from its name alone: "Blocked" on a ticket nobody started is `todo`; "Blocked" halfway through is `doing`. Pass `--map "Blocked=todo"` and say the choice in the report.

## Tie tickets to pieces

- A piece lists the keys that deliver it in `tickets`. One ticket may serve several pieces; one piece may need several tickets.
- An epic is usually a column or a story, not a piece. A ticket that is a chore (upgrade a library, set up CI) is a Foundation piece or nothing.
- A ticket with no piece is either a piece you missed or work outside the customer's journey: say which in the report.

## Tickets against code

A ticket is a person's claim. With code in hand, check every `done` and `released` ticket against it:

- The code has it: cite the files, as usual.
- The code does not have it: the piece keeps level 3 (the ticket says so) and gets a `leak`: "Ticket CRUMB-11 says Done, but nothing in the code sends an SMS." A "Fix:" piece and a `fix` step follow. This is often the most valuable line of the whole report.
- No code to check (only the tracker, or a repo you cannot read): the piece cites no file, carries the ticket and an `unverified` that says the code was not read. The check accepts that and prints the signal `ticket-only`; the report says how many pieces stand on a ticket alone.

## Record the source

`ingest tracker` adds `{"kind": "tracker", "ref": "<file> (<tool> export)", "read": "<date>", "note": "<n> tickets"}`. For tickets pulled through a connector, edit `ref` to name the project or board (never a token or a private URL with credentials).
