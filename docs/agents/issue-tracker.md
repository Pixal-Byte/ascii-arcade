# Issue tracker: GitHub

Issues and specs for this repo live as GitHub issues. Use the `gh` CLI for all operations.

## Conventions

- Create issues with `gh issue create --title "..." --body "..."`; use a heredoc for multi-line bodies.
- Read issues with `gh issue view <number> --json number,title,body,labels,comments`.
- List issues with `gh issue list`; filter by state and labels as appropriate.
- Apply or remove labels with `gh issue edit <number> --add-label "..."` / `--remove-label "..."`
- Comment with `gh issue comment <number> --body "..."`; close with `gh issue close <number>`.
- Infer the repository from `git remote -v`; `gh` normally selects it automatically in this clone.
- File issues only in this repository. Before the first issue creation in a session, verify the target with `gh repo view --json nameWithOwner`.

## Pull requests as a triage surface

**PRs as a request surface: no.** Set this to `yes` only if external PRs should enter the triage queue.

## When a skill says "publish to the issue tracker"

Create a GitHub issue.

## When a skill says "fetch the relevant ticket"

Read it with `gh issue view <number>`.
