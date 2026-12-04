# The card of a piece

Read at steps 5 and 9. The card is what the owner opens to learn how a piece works. Every field is read from the evidence at the cited commit; the examples come from an invented bakery app.

| field | write | good | bad |
|---|---|---|---|
| `name` | the name the owner would use | "A paid order is never lost" | "webhook.ts" |
| `what` | one sentence, what it does for the business | "Stripe's notice marks the order as paid, even if it arrives twice." | "Webhook handler." |
| `how` | how it works, in the order things happen, with the real route, table or command | "Stripe calls POST /api/stripe/webhook with a signature. The server checks it, then stores the event id in payment_events before anything else; a repeated id inserts nothing and the call ends there. Only a new id marks the order paid and sends the e-mail." | "Already existed before PR 1." |
| `tech` | each technology and its role in this piece | `["Stripe webhooks", "signed notice that a payment went through"]` | `["Postgres", "database"]`, or a framework the repo does not install |
| `why` | why these choices, one per line, the weak point included | "Store the event before acting: a retry from Stripe can never pay an order twice." | "Best practice." |
| `who` | who chose and when | "Idempotency: PR 4, 2026-10-29." | "The team." |
| `files` | `[path, branch]`, main file first; the test that protects the rule too | `["server/routes/webhook.ts", "main"]` | a folder, or a path not on that branch |
| `snippet` | 2 to 8 whole lines copied from those files, the ones that show the rule | the insert with `onConflictDoNothing` and the line after it | lines retyped from memory, one long line broken to fit, a summary in code form |
| `said` | exact words from a meeting that ground the piece | `{"q": "Skip has to close Wednesday at midnight.", "who": "Bruno, kitchen", "src": "sources/kickoff.txt"}` | a paraphrase in quotation marks |
| `missing` | what is missing for it to be done and live | "Publish, after the webhook secret is set on the server." | empty |
| `unverified` | what you did not open, run or check | "Did not run the tests." | leaving the field out when something was not read |
| `deps` | ids of the pieces it needs | `["orders-table"]` | every piece in the same column |

## What the box shows before the click

The first technology (`tech[0][0]`), the name of the main file (`files[0]`), the level, the PRs and tickets, and the stamped commit. So put first the technology the reader should see on the box ("React + Vite" for a screen, "Postgres + Drizzle" for a table), and first the file that holds the rule.

## Rules the tool checks

- `how` has at least 100 characters; a piece at level 2 or above cites a file (or is proven only by a ticket and says so in `unverified`).
- A technology on a built piece is in the repo's manifests. For a proposal, write what is proposed and say in `who` that it is a proposal.
- `snippet` lines are whole lines of a cited file on the cited branch. Blank lines and lines of three characters or fewer (`...`, `});`) are not compared, so an elision is allowed.
- `said` quotes are in their transcript (case, spacing and quote style ignored; `...` marks a cut).
- Files exist on the branch written beside them. After a merge, `sync` points them at the main branch.

## Rules only reading settles

- Say the weak point. "The limit of 10 suggestions per hour lives in the server's memory: it resets when the server restarts." tells the owner more than three strengths.
- Numbers come from the code or a command, with the unit: "40 characters at most", "3 tests".
- No term the owner has not seen without a short gloss: "idempotent (doing it twice has the same effect as once)".
- Never a secret: name the environment variable, never its value.
- A proposal reads as a proposal: "Proposed: …" in `how`, future tense, `proposal: true`. The page labels it "not built or approved yet".

## Updating a card

- Start from `touched`: it names the pieces whose files changed. Open those files; do not trust the old card.
- A re-read corrects facts, not style: a neighbor whose card passes the check keeps its wording.
- When you repair a map, re-read the cards around what you touch too: the check cannot tell a true description from a false one, and old cards carry old mistakes.
- `missing` goes stale first: a card in progress that says "waiting for the merge" is wrong the minute the merge lands.
- A sentence of an old card that states a result you cannot reproduce ("the 24 tests passed") moves to `unverified`, saying it comes from the earlier card.
- A piece believed to be live but never looked at stays at 3 and says so in `unverified`.
