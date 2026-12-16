# Contributing to OpsPulse

## Conventional Commits

Write commit messages in English. Choose the type based on what changed and
use an imperative verb such as `add`, `fix` or `remove`. Keep each commit focused
on one change so reviewers can understand it and revert it independently.

### Message format

```text
<type>[optional scope][!]: <short description>

[optional body]

[optional footers]
```

Omit the square brackets. A scope names the affected component, for example
`api`, `db`, `docker`, `terraform` or `monitoring`. Use a body when the reason
for the change would be hard to infer from the diff.

### Choosing a type

These are the types we use in OpsPulse. The examples illustrate planned work.

| Type | When to use it | Example |
| --- | --- | --- |
| `feat` | Add a capability | `feat(api): allow agents to close tickets` |
| `fix` | Correct a bug | `fix(api): reject empty ticket titles` |
| `docs` | Change documentation only | `docs: add conventional commits guide` |
| `test` | Add or update tests | `test(api): cover invalid ticket priorities` |
| `ci` | Change pipeline behavior | `ci: run pytest on pull requests` |
| `build` | Change dependencies or image builds | `build(docker): pin the Python base image` |
| `refactor` | Restructure code without changing behavior | `refactor(api): extract ticket validation` |
| `perf` | Improve performance | `perf(db): index tickets by status` |
| `chore` | Maintain the repository | `chore: ignore local Terraform state files` |

For example, adding a regression test alone is a `test` change. If the same
commit also fixes the underlying bug, use `fix`.

### Breaking changes

Use `!` before the colon or a `BREAKING CHANGE:` footer to flag an incompatible
change. For OpsPulse, prefer both and explain how callers should migrate.

```text
feat(api)!: replace ticket priority labels with numeric levels

Use the same priority scale across the API and the reporting dashboard.

BREAKING CHANGE: Send priority as 1, 2 or 3 instead of low, medium or high.
```

### Before committing

Review the staged files and their contents in Git Bash. Check for credentials,
private keys and unrelated edits.

```bash
git diff --cached --stat
git diff --cached
```

Reference: [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/).
