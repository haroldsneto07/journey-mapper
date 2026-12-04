# What comes next and what waits for the owner

Read at step 8. Formats in `format.md`, sections "Next steps", "Leaks" and "Decisions and asks".

## Next steps (`next`)

A piece is delivered, a full tank, at level 3 or 4. Delivered does not mean free of defects, and what comes next is never written inside a delivered piece: it is a step, with a kind that tells what will happen on the map.

| `kind` | on the page | means | what changes on the map |
|---|---|---|---|
| `raise` | ↑ | ready, only needs to move up (merge, publish, look at it live) | the water rises; no new piece |
| `new` | + | the product does not do this yet | a new piece at level 0, `proposal` |
| `fix` | ! | a defect | delivered piece: `leak` plus a new "Fix: …" piece. Piece still in progress: the defect goes in its `missing` |
| `decide` | ? | nothing moves until the owner chooses or acts | an open owner `decision`, or an `ask` |

- One kind per step: a decision followed by work is two steps.
- Order by what unblocks the most, and say why in `why`, in one sentence the owner could repeat.
- `pieces` are what the step touches; `here` says, for each, what happens to it. Each of those boxes shows the step.
- `size`: `small` (one sitting), `medium` (a few days), `large` (more than a week: split it first).
- At most seven; with two real steps, list two. What is beyond seven is named in the report.
- Limit or defect? What the product does not do yet is a limit: `missing`, or a `new` step when worth building. What it says or does wrongly to the person (a title that says "today" over tomorrow's slots, a list that shows another customer's orders, a ticket marked done with nothing in the code) is a defect: a leak.
- A re-read of the cards (steps 5 and 9) often finds defects: they come here, as leaks and `fix` steps, in the same pass.
- With nothing built yet, the first step that is not `decide` is a thin slice through the lanes: one screen, one route, one table, published to a test address (Alistair Cockburn's walking skeleton; Matt Pocock: tickets as vertical slices with declared dependencies).

## Leaks (`leak`)

When a delivered piece has a defect:

1. The piece keeps its level and gains `"leak": {"text": "<the defect, as the owner would see it>", "fixed_by": "<id>"}`.
2. A new piece is born beside it: "Fix: …", level 0, `proposal`, `deps` pointing to the leaking piece. One change that fixes several leaks is one fix piece; each leaking piece points to it.
3. A `fix` step names the fix piece and the leaking ones.
4. The mark leaves when the fix is live (level 4 with `live`); `check` then asks for it (`leak-fixed`).

Never lower the level of a delivered piece to say it has a defect: the level is the state of its proof.

## Decisions (`decision` on a piece)

- **Owner** (`who: "owner"`): the choice changes what they pay, where customer data lives, ties the product to a vendor that is hard to leave, or changes what was promised. It becomes a card in the Decisions tab; `undo` says whether it can be undone later and at what cost (Matt Pocock: one-way and two-way doors). What depends on it is not built before the answer; the rest is.
- **Team** (`who: "team"`): everything else. Leave it open with your recommendation; whoever builds that lane takes it and writes it as taken.
- 2 to 4 options, each a kind of solution, with what it gains and what it costs in terms the owner can weigh: money per month, who can see the data, time to the first sale, what happens if the vendor closes. Never invent a price or a deadline: "price not checked", and the same in `unverified`; comparing two or three vendors can be a next step.
- A decision taken keeps its options, with `chosen`, `d` and `by`: the record of what was left out (an architecture decision record in one object). Then fill `tech`, `why` and `who` of the piece from it.

## Asks (`asks`)

Everything else that waits for the owner gets a card, never only a line in the chat:

| `kind` | a card is | the owner's buttons |
|---|---|---|
| `approve` | a design or proposal to approve before building (the steps and screens of a map made before the code; pieces a review proposed) | Approve, Adjust, Reject |
| `task` | something only they can do: buy a domain, create an account, give a number, mark a sample | Done, Need help, Won't do |
| `accept` | a delivered slice to accept, with what was proven and what was not | Accept, Adjust, Reject |

- `why` says why it waits for them; `recommend` is one sentence; `effect` says what happens if they approve.
- A `task` never asks them to paste a key or a password into the page: they create it where it must live and mark Done.
- A click on the page records an intention, nothing more. The page builds a text with their marks and comments; they paste it back into the conversation, and that message is their answer. A formal yes for something risky (a production database, publishing, a payment, a message to a third party) is their written words, never a click.
