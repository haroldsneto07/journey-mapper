# Input: a folder

A shared drive, a docs folder, a design hand-off, a project folder with code but no git. The folder rarely says what it is; sort it first.

## Sort it

`inventory --repo <folder>` lists, besides any code facts, every document by kind:

| kind | how it is recognized | what it gives the map |
|---|---|---|
| `spec` | a PRD, spec, brief, RFC, ADR, roadmap, user stories, a journey or blueprint document | the customer's steps, what is in and out of scope, open questions |
| `design` | images, Figma/Sketch files, wireframes | Frontstage pieces (`plan` points to the file once the owner approved it) |
| `transcript` | .vtt, .srt, or text whose lines read "Speaker: words" | see `transcript.md` |
| `tracker` | a CSV or JSON with tracker columns (Issue key, Task ID, Status…) | see `tracker.md` |
| `sheet` | other spreadsheets | how work is done today (often the real backstage) |
| `doc` | everything else in prose | context; read the ones whose names matter |

Read the specs first, then the notes about how things work today, then the designs by their names (you may not be able to see an image: say so). Code in the folder without git is read as in `repo.md`; its pieces are level 3 with `"existing": true`, and branches, commits and stamps are skipped (signal `no-git`).

## Turn it into a map

- The columns come from the spec's journey when there is one, in its order. Several specs that disagree: follow the newest, and say what the older one said differently.
- What the team does today by hand (a phone, a paper pad, a spreadsheet) is Backstage: it is the "as is" the new product replaces or keeps. When the spec changes it, the piece says so in `how` ("Today: … Proposed: …").
- Open questions in a spec are open decisions on the pieces they touch; out-of-scope lists become one `footer` line, so nobody adds those pieces back.
- With no code and no tracker, everything is a proposal at level 0 and `references/from-zero.md` applies.

## Record the source

One `{"kind": "folder", "ref": "<folder name>", "read": "<date>", "note": "PRD draft 3, 4 wireframes, ops notes"}`. Name the folder, not the full path of the user's disk.
