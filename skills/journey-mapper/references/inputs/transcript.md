# Input: meeting transcripts

A kickoff, a discovery call, a customer interview or a planning meeting gives what code never does: the steps the customer walks in the words of the people who know them, what the team does behind, the decisions taken and the ones still open.

## Read it

1. `ingest transcript <file> [<file> …]` (with `--data` pointing at the map, after `init`). It reads .vtt, .srt, .txt, .md, .docx and the JSON exports of most recorders (a list of utterances with text, speaker and start time), merges consecutive lines of the same speaker, and writes one numbered plain-text file per meeting into `sources/` beside the map, with `[time] Speaker: words` per turn. It prints the speakers and how much each said, and adds a `sources` entry.
2. A PDF or a .doc: ask for a text, .vtt or .docx export instead. A meeting recorder you can reach through a connector (Granola, Otter, Fireflies, Zoom, Google Meet): fetch the transcript with it, save it as a file, then ingest it.
3. `sources/.gitignore` is written on the first ingest so transcripts stay out of git. Whether they go in is the owner's call, not yours: quotes on the map can still be checked on this machine, and elsewhere the check only signals `source-not-found`.

## What to take from it

| in the meeting | on the map |
|---|---|
| the steps the customer walks, in order | columns: `name`, `action`, `evidence` |
| what the customer sees or receives (a page, an e-mail, a reminder) | Frontstage pieces, `proposal: true` |
| what the team does by hand ("every Thursday I need the bake list") | Backstage pieces |
| what the system must do or keep | API, Data, AI and External pieces, named as the owner would name them |
| a choice settled, with who and when ("pickup only for now") | a `decision` with `state: taken`, `chosen`, `d`, `by`; or `missing`/out-of-scope text on the piece |
| a choice left open ("let me talk to my accountant") | an open `decision`: `who: owner` when it changes cost, where data lives or a vendor; `team` when the owner handed it over ("that part is yours") |
| a rule ("skip closes Wednesday at midnight") | inside the card's `how`, quoted in `said` |
| something explicitly refused or postponed ("AI forecast: not now") | not a piece; one line in `footer` or a note, so nobody adds it back by accident |
| "show me before you build" | an `ask` of kind `approve`, and nothing above level 0 |

- Every claim that rests on the meeting gets a quote in `said`: `{"q": "exact words", "who": "Ana, owner", "src": "sources/kickoff.txt"}`. Copy the words from the normalized file; `...` may mark a cut. The check fails a quote that is not there (`quote-not-real`).
- A date in a transcript is the meeting's date. Write decisions taken in it with that date and the speaker in `by`.
- Speakers are often only first names or "Speaker 1". Use a role in `who` ("owner", "kitchen lead") when the name says nothing, and ask the user to name speakers the file leaves unmarked.
- Prices, fees and deadlines mentioned in passing are not checked facts: write them as said, and "not checked" in `unverified`.

## Privacy

Meeting text is often private. Quotes end up on the page; the page may be published. Before publishing, tell the user which quotes the page carries and let them cut any. Never paste a whole transcript into the map.
