# ASCII Arcade

ASCII Arcade is an early-stage Python project for playing arcade games in a terminal UI. It uses [Textual](https://textual.textualize.io/) for its interface and aims for an ASCII-faithful presentation.

The project currently provides a reusable base screen, package metadata, a selectable main menu, and a UI-only placeholder screen for selected games. It does not yet include a runnable application, gameplay, or a supported game list.

## Project direction

- Build the application in Python, using Textual as the TUI framework and Rich for rendering.
- Present game visuals faithfully in the terminal rather than relying on graphical assets.
- Keep detailed choices about games, controls, and interface behavior open for future design.

## Status

The base screen defines a required content hook and guarded Escape-to-back action. The main menu displays supplied game metadata and opens a placeholder screen; gameplay and root application wiring are not implemented.

## Development

Install the package and development tools with:

```shell
python -m pip install -e ".[dev]"
```

Run tests and checks with:

```shell
pytest
ruff check .
ruff format --check .
```

## Agent guidance

See [AGENTS.md](AGENTS.md) for repository guidance. Matt Pocock engineering skills use the repository-specific issue tracker, triage-label, and domain-doc conventions in [`docs/agents/`](docs/agents/).
