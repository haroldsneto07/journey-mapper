# The blueprint, the AI flow and the graph

Read at steps 3, 4 and 7. The structure is the service blueprint (Shostack 1984; Bitner, Ostrom and Morgan 2008; `library/architect/service-blueprinting-CORE.md`, section 3 for the rows and the three lines, section 5 for how many customer actions). What journey-mapper adds: one lane per kind of support process, a water tank per piece, and the rule that no cell is empty.

## Columns: the steps of the person the product serves

- From code: the routes of the site, in the order the person walks them (`inventory` lists them), then the steps that happen without a screen (waiting for something to be made, receiving it), then what the team does alone at the end (closing the month, sending a report).
- From a transcript or a spec: the steps the people in it describe, in their order and close to their words.
- 8 to 12 for a whole product. Above 12, two steps are one; below 8 in a large product, a step hides two. A single feature or area may have 3 to 7.
- `name` is two or three words, verb first ("Pick a cake", "Pay"). `action` is what the person does, one sentence. `evidence` is what they touch: a screen, an e-mail, a link, a paper receipt. When it does not exist yet, say so ("Checkout page. Not built yet.").
- A step the person takes no part in is still a column when the service works there ("Waits.", evidence "None: it happens behind the counter.").
- A tool with no end customer: the person is whoever uses it (the operator, the analyst, another system). Write that word in `project.customer`.
- The map follows one person. A second kind of customer with a path of its own (a partner, a reseller, a company ordering catering) is not squeezed into the first one's columns: say it exists, name its screens and tables, and offer a second map.
- On a map that already exists, keep its columns. If the code walks the steps in another order, say so in the report; reordering is the owner's call.

## Lanes: what belongs where

| `lane` | on the page | a piece here is | typical main file |
|---|---|---|---|
| `front` | Frontstage | what the person sees and does: a section or a state of a screen, a message they receive. Not a page file: a page where they check, send and approve is three pieces that share one file | the page or component |
| `back` | Backstage | what the team does by hand or in a back office | the admin screen, the script they run, or nothing (a manual routine) |
| `api` | Support · API | a route with its rule on the server | the route file |
| `data` | Support · Data | a table or tables that move together, a migration, a file store | the schema or migration |
| `ai` | Support · AI | a call to a model, or a check of that call | the file that makes the call |
| `external` | Support · External services | a service the product depends on: payments, e-mail, storage, hosting, a courier | the file that talks to it |
| `tool` | Foundation | a working tool that is not part of the service: the CI gate, the local stack, a test suite | the script or config |

- A piece is something the owner would name: "A paid order is never lost", not `payment-events.ts`. A whole product has 30 to 70 pieces; the number follows the rules, never the reverse. Group tables that always move together; split a file that holds two rules the owner cares about.
- The same file can be the main file of pieces in different lanes or columns.
- A piece sits in the column where the person first needs it.
- `inventory` lists outside services found in the dependencies and outside addresses named in the code. A service reached by a plain HTTP call has no package: look in both lists, and search the code for the name the team uses.

## Notes: the cell with nothing in it

Every column times every lane has a piece or a note. A note is one or two sentences that tell something true about that step:

- nothing happens there: "No AI at this step.";
- it happens, drawn in another column: "The menu comes from the menu API (step 1).";
- it happens outside the code: "Bruno checks each invoice by hand on Fridays."

Never write a note to avoid reading the code: if a table is written at that step, it is a piece.

## The AI flow (`flows`)

Only when the product calls a model. One flow per process that runs from a trigger to a delivery.

| `kind` | on the page | it is |
|---|---|---|
| `trigger` | Trigger | what starts it (a click, a payment, an upload, a schedule) |
| `code` | Code | a step with no model: reading, assembling, sending |
| `ai` | AI call | a paid call to a model |
| `judge` | Check | a check of the step before it: code first, a model only for what code cannot judge |
| `person` | Person | a person approves or corrects |

- `onfail`: what happens when that step rejects or fails ("Rejected: dropped; fewer than three ideas are shown."). A check with no `onfail` leaves the reader without the answer to "and then?".
- `notes`: the choices and their reasons, each with a title: why this order, how a rejection travels back, what tracks cost, what was left out. A note may carry a list, a small table or a sketch of code (marked as a sketch).
- `approved: false` until the owner says yes; the page shows a banner, and the pieces of the flow that are not built are proposals at level 0.
- The tool only signals `ai-without-check`. Whether a check is good, and on which sample it was tried, is an evaluation question (Hamel Husain and Shreya Shankar: look at the data first, cheapest evaluator first).

## The graph (`deps`)

`deps` lists the pieces this one needs to work: the screen needs its route, the route its table, the flow step the one before. Keep it to what breaks if the other is removed, three or four at most. A piece nothing points to and that points to nothing is suspect: either it is a working tool or a link is missing.
