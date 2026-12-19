# Repository guidance

## Project foundation

- This is a Python terminal application, with Textual as the TUI framework and Rich as its rendering foundation.
- The project direction is an ASCII-faithful terminal presentation of arcade games. Do not assume a particular retro aesthetic, game roster, control scheme, or detailed UI.
- Treat the README as the source for the current high-level project overview. Update it when the project's established direction or implementation status changes.

## Working in the repository

- Keep changes focused on the requested task and consistent with existing project structure and conventions.
- Do not describe planned behavior as implemented. Check the code before documenting features, setup steps, or commands.
- When implementation and tests exist, use the relevant project tooling and tests for the change; do not invent commands or dependencies that the repository does not define.

## Agent skills

### Issue tracker

Issues and specs live in this repository's GitHub Issues; use the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Use the canonical labels `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, and `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Use the single-context layout. See `docs/agents/domain.md`.
