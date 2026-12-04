# From zero: the map before the code

Read at step 3 when there is no code yet (only transcripts, a spec, a design, tickets nobody built), or when a whole new area of a product is about to be designed. It replaces steps 4 to 6; the other steps apply with the differences in section 6.

## Why the map comes first

In a product team, discovery is not a document one group hands to another: the person who thinks about the business, the designer and the engineer look at the same customer together, each with a lens (viable, desirable, feasible), every week (Teresa Torres, the product trio; `library/dev-sprint/continuous-discovery.md`, "The Discovery Trio Concept"). The map is the page where the three meet: the columns come from the customer's side, the support lanes from engineering, and the owner approves on the same page. Nothing is built before the owner approves the design (Jesse Vincent's Superpowers: no code before an approved design).

## 1. Where the columns come from

Use the first that exists, and write in `footer` which one, with its file and date.

| what exists | what to take from it |
|---|---|
| a service blueprint or journey map (a design file, a doc) | its customer actions become the columns, in its order; its physical evidence becomes `evidence`; its frontstage and backstage rows become pieces; its support processes are hints, never a choice of technology |
| a prototype or wireframes | one Frontstage piece per thing the person does on each screen; `plan` points to the screen once the owner approved it |
| a spec or PRD | the steps of its journey, the names, the constraints, what is out of scope |
| meeting transcripts | the steps the people describe, in their order (see `inputs/transcript.md`) |
| none of these | a short interview, in one message, at most five questions (Matt Pocock: interview before building): who the product serves; the steps that person walks from first contact to the result; what they touch at each step; what the team does behind; what must never go wrong. Then write the columns and show them once |

A design hand-off is pinned to the version read: a later change of the design is a new reading the owner asks for (`library/dev-sprint/cross-plugin-handoffs.md`, section 1.2). The line in `footer` is the record.

## 2. The skeleton

`init --name "<product>" --customer "<who it serves>" --team "<who runs it>"` works in an empty folder (the signal `no-git` only says the folder is not a repo yet; never `git init` on the user's behalf). Skip `inventory`: there is no code to read.

## 3. Every cell, with nothing built

- **Frontstage**: one piece per thing the person sees and does, and one per message they receive (an e-mail, a WhatsApp message: its technology is what sends it).
- **Backstage**: what the team does at that step, by hand or on its own screen. Today's manual routine counts: say in `how` what changes.
- **API, Data, AI, External services**: each piece is something the step needs, named as the owner would ("Keep the members", "Charge every month", "Send the reminder"). `what` says what it must do.
- **Foundation**: the check that runs before every merge, the test environment, the way to publish. Level 0, `ceiling: 3`.
- Every piece is `"proposal": true` at level 0 until the owner approves. `how` says how it is expected to work, in the future tense; `files` is empty.
- You may add a support piece the inputs do not name when the service cannot work without it (staff sign-in, a check of an AI answer). List each in the report under "added by me, you may remove".

## 4. Decisions: which reach the owner

A piece carries a `decision` only when the stack the user already has does not answer it. Their stack is what they state, or what the manifests of their other repos or the transcript say ("same Postgres"); with neither, ask once. A piece the stack answers is filled as usual, and `who` says it follows the existing stack.

- **Owner** when it changes cost, where customer data lives, a vendor that is hard to leave, or what was promised. Options written in their terms; `undo` says whether it can be undone. What depends on it waits; the rest does not.
- **Team** for everything else, left open with a recommendation, or taken when the owner handed it over in the meeting ("that part is yours").
- A choice settled in a meeting is a decision `taken`, with the meeting's date and the speaker in `by`, and a quote in `said`.
- Never invent a price or a deadline: "price not checked".

## 5. Approval and the first slice

- One `ask` of kind `approve`: "Approve the steps and screens of this map". The first `next` step is that approval, kind `decide`.
- The first step that is not a decision is a thin slice that crosses screen, API and data, published to a test address, so the path from the person to the database is proven before any lane is widened. Prefer one that depends on none of the open owner decisions, so it can start the day the design is approved, and phrase it as what the owner can test ("you open the test address and see your three loaves on the sign-up page").

## 6. The other steps, from zero

- Step 7, an AI flow: `approved: false`, every step a proposal.
- Step 8 as written; `reviewed` stays empty (there is no code to read).
- Step 10: no `sync` unless there are tickets; `stamp` only sets the date; then `build` and `check`.
- When the owner approves: pieces lose `proposal`, approved screens go to level 1 with `plan` (the approval message, its date and where it was given), and the first slice becomes the first thing to build.

## What this path must not do

- Invent the journey: with no input and no interview answer, stop at the questions.
- Pick the technology of an owner decision because a default exists: recommend it and wait.
- Draw a piece as built because a prototype shows it: a prototype is level 1 at most.
- Write product code, create a repo, or create an account anywhere.
