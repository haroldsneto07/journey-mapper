# The research library

Nine files carried in `references/library/`: six Deep Research reports collected in November 2026 (in Portuguese, each claim with its source and a tag: primary, secondary, inference) and three older method guides (in English). They are the background of the rules in `sources.md`.

How to use it:

- Read this index, then open only the file whose "open when" matches the task. Never load the whole folder.
- Where a report contradicts an older guide, the report wins.
- The guides were written for other teams and products; take the method, leave their product details. Before following a rule that names a version, an API or a model, check the version installed in the repo and the current official docs.
- The repo's own rules (`AGENTS.md`, `CLAUDE.md`, CONTRIBUTING) and the steps of this skill win over a library file. When a library rule decides something, name the file in the report.

| file | covers | open when |
|---|---|---|
| `architect/service-blueprinting-CORE.md` | Service blueprinting (Shostack, Bitner, Stickdorn): front stage, back stage, support processes, the lines | Drawing the columns and lanes of an unusual service, or explaining the blueprint to the user |
| `deep-research/06-mestre-matt-pocock.md` | How Matt Pocock works with coding agents: interview, spec, vertical slices, decision records | Writing the interview of a map from zero, or the next steps as slices |
| `deep-research/21-mestre-jesse-vincent.md` | How Jesse Vincent (Superpowers) works: approved design before code, plans, review between tasks | A user who wants to build before approving the map |
| `deep-research/23-mestre-simon-willison.md` | How Simon Willison works with agents: interactive explanations, evidence, manual testing | Explaining why the map is kept in the repo and why levels need proof |
| `deep-research/25-mestre-addy-osmani.md` | Addy Osmani's engineering habits for agents: verification, evidence of the real flow | Deciding what counts as `live` proof |
| `deep-research/27-mestre-evals-de-ia.md` | Hamel Husain and Eugene Yan on evaluating AI features: error analysis first, cheapest check first | Drawing an AI flow and its checks |
| `deep-research/34-skills-arquitetura-e-entrada.md` | Agent skills for understanding a repo and drawing its architecture: what to adopt, adapt or write | Comparing this map with other repo-mapping approaches |
| `dev-sprint/continuous-discovery.md` | Teresa Torres's continuous discovery, as an implementation guide | A map from zero where the customer's steps are still assumptions |
| `dev-sprint/cross-plugin-handoffs.md` | Hand-off protocol: message shape, acknowledgement, quality gates, anti-patterns | Taking a design hand-off (a blueprint, a prototype) as the source of the columns |
