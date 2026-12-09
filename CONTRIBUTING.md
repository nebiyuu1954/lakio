- **Status:** proposed
- **Last reviewed:** 2026-12-09
- **Owner:** Nebiyu

# Contributing Guide

## Commits and Workflow

Lakio follows the commit style of [Plunk](docs/research/plunk/README.md) (checked against Plunk commit `7e18c17`, 2026-12-06), adapted to one owner working on `main`.

### Who commits

- **Only the owner commits and pushes.** AI agents never run `git commit`, `git push`, `git branch`, `git checkout -b`, or any command that rewrites history. When work is ready, an agent says so and stops. It does not write `git add` or `git commit` commands or commit messages: the owner groups the changes and writes the messages in their own commit tool (Git Desk's Plan commits), which follows the rules in this section.
- **No branches.** All work lands on `main`. Plunk works on a `next` branch and merges outside pull requests into it; Lakio has no outside contributors, so it skips that step.
- **Check before committing.** Run `python check.py` from the repository root. It must pass before work is reported as ready.

### Message format

```
type(scope): Short summary of the outcome

Why the change was needed and what was wrong before. What happens now,
in plain words, including anything a user or API caller will notice.

Closes #12
```

- **Subject:** `type(scope): Summary`, at most 72 characters (Plunk's median is about 60). Write the summary as an outcome in the imperative ("Keep an explicit startDate on every cursor page", "Self-host Inter on the dashboard"), not as a list of files or "updated X". Start it with a capital letter, as Plunk's recent commits do, and end it without a full stop.
- **Body:** a blank line after the subject, then short prose paragraphs wrapped near 72 characters. Explain the problem first, then the new behavior. Name security advisories or issues it fixes. Keep lists for genuinely separate items.
- **Trailers:** `Closes #<issue>` when an issue exists. Never add `Co-Authored-By`, `Signed-off-by`, or any line crediting an AI or a tool: the owner is the only author.
- **Breaking changes:** add `!` after the scope (`feat(api)!: ...`) and explain the break in the body.

### Types

| Type | Use it for | Shown in release notes (Plunk's release-please setup) |
| :--- | :--- | :--- |
| `feat` | New behavior a user or API caller can see | Yes, "Features" |
| `fix` | Wrong behavior made right, including security fixes | Yes, "Bug Fixes" |
| `perf` | Faster or cheaper with the same behavior | Yes |
| `refactor` | Code restructured with no behavior change | Yes |
| `docs` | Documentation only | Yes |
| `test` | Tests only | No |
| `build` | Dependencies and build setup; use `build(deps)` for version bumps | No |
| `chore` | Tooling, scripts, housekeeping | No |
| `style` | Formatting only | No |

### Scopes

Name the area the change touches, matching folder and feature names: `auth`, `workspaces`, `invitations`, `api-keys`, `audit`, `rbac`, `dashboard`, `ui`, `email`, `domains`, `billing`, `security`, `deps`. For docs, use the docs folder: `product`, `roadmap`, `architecture`, `adr`, `features`, `development`. Two scopes may be joined with a comma (`docs(product,roadmap)`). Leave the scope out only when a change truly spans everything.

### Batches

- One focused change per commit: a feature, a fix, or one docs area. Do not mix a bug fix into a restyle.
- Order batches so each commit builds and passes on its own: docs and shared building blocks first, then the screens or endpoints that use them, then their tests (or tests with the code they prove).
- A fix found while doing other work gets its own commit.

### Plunk's automation, for later

Plunk runs tests, lint, and type checks on every push and pull request to `next` ([CI](docs/research/plunk/README.md)), and release-please turns the commit types above into release pull requests, version numbers, and a changelog; publishing a release builds the Docker images. Lakio has none of this yet. When CI is added, it should run `python check.py` on every push to `main`, and the commit types above already fit release-please.

## Where Decisions Live

- Architectural choices are recorded in [`docs/architecture/decisions/`](docs/architecture/decisions/README.md).
- Technical specifications under [`docs/architecture/backend/`](docs/architecture/backend/application-structure.md) elaborate accepted or proposed ADRs and must stay synchronized whenever an ADR changes or is superseded.

## Explain-Back Rule

After implementing any feature (especially security-critical paths covering authentication, tenancy, webhooks, or billing):

1. Review the entire diff line by line.
2. Rewrite or re-implement the critical 20% yourself if any part is unclear.
3. Update relevant domain docs before merging.

## Testing & Standards Expectations

- Follow the code, naming, and test rules in [`docs/development/standards-and-testing.md`](docs/development/standards-and-testing.md).
- Run `python check.py` from the repository root before opening a PR. It runs every backend gate plus `frontend/npm run check` and exits non-zero on failure.
