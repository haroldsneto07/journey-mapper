# Input: a repo, local or in the cloud

The strongest evidence: the code says what exists, the PRs say how far it got.

## Local path

1. `inventory` from the repo root (or `--repo <path>`). It lists, with `path:line`: dependencies per manifest, screens (route declarations), API routes, tables, outside services and AI SDKs named in the dependencies, outside addresses named in the code (a service used with no package shows up here), environment variable names (never values; `.env*` files are never opened), documents by kind, branches, and PRs when `gh` answers (`--no-gh` to skip).
2. The stack is what the manifests say. An example anyone gives (a README, the user, this skill) is a shape, never the content: `tech-not-in-stack` fails a built piece that names a framework no manifest lists.
3. Then open the files. The inventory is a list of places to read, not a description: a route file can hold three rules the owner cares about, a table can be written from a place no route names.

## Cloud URL (GitHub, GitLab, Bitbucket, any git host)

1. `fetch <url>` clones it with a shallow history into a cache (`~/.cache/journey-mapper/repos/<host>/<owner>/<name>`, or `--dest DIR`) and prints the folder; a second `fetch` updates the same clone. Pass that folder as `--repo` to every other command.
2. Keep the map outside the cache: `--data journey-map/journey-map.json` in the current folder, and set `project.repo` to the web URL so files, PRs and commits become links.
3. A private repo needs the user's own git credentials. For GitHub: `gh auth login` then `gh auth setup-git`. Never ask for a token in the chat; if cloning fails, say so and ask the user to clone it themselves and give you the path.
4. Record the source: `{"kind": "repo", "ref": "<url> @ <commit>", "read": "<date>", "note": "branch main, shallow clone"}`. The commit is the one `fetch` printed.

## Pull requests

- GitHub with `gh` logged in: `sync` reads them itself (inside the clone, or from `project.repo`).
- Anything else (GitLab, Bitbucket, Azure DevOps, a GitHub connector or MCP server): fetch the list with the tool you have and save a JSON array in the shape `[{"number": 7, "title": "…", "state": "OPEN|MERGED|CLOSED", "additions": 0, "deletions": 0, "changedFiles": 0}]` (GitLab: `opened` is OPEN, `merged` is MERGED, `closed` is CLOSED), then `sync --from that-file.json`.
- No PR history at all (direct commits, a fresh import): code on the main branch is level 3 with `"existing": true`.

## What to watch

- Merge commits named "Merge pull request #N" tie code to a PR even when the PR list is missing: use them to fill `prs`, and say in `unverified` that the PR state was read from git, not from the host.
- An open PR's files exist only on its branch: cite them as `[path, "<branch>"]`. After the merge, `sync` points them at the main branch.
- A closed PR that was never merged proves nothing; its code is not in the product. If something on the map was built only there, it is still level 0 or 1.
- A shallow clone may lack old history: `stamp` still works (last commit of a file), and `existing` covers code older than the clone's depth.
