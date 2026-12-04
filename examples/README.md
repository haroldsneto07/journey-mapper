# Examples

Three maps the skill drew during its own tests, one per kind of input. The products, people and tickets are invented.

| folder | drawn from | live page |
|---|---|---|
| `crumb-and-co/` | a repo with real git history, its pull request list and a Jira export | [index.html](https://haroldsneto07.github.io/journey-mapper/) |
| `bread-club/` | one kickoff meeting transcript, nothing built | [bread-club.html](https://haroldsneto07.github.io/journey-mapper/bread-club.html) |
| `catering/` | a docs folder (PRD, notes, wireframes) and a ClickUp export, no code access | [catering.html](https://haroldsneto07.github.io/journey-mapper/catering.html) |

Each folder holds the `journey-map.json` the agent wrote. To check one yourself, rebuild its inputs from `skills/journey-mapper/evals/` (the bakery app comes from `local-repo-first-map/make-crumb-app.sh`) and run:

```bash
python3 skills/journey-mapper/scripts/journey_map.py check --data examples/bread-club/journey-map.json
```
