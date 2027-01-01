# ASCII Arcade

ASCII Arcade is an early-stage Python project for playing arcade games in a terminal UI. It uses [Textual](https://textual.textualize.io/) for its interface and aims for an ASCII-faithful presentation.

The project currently provides a reusable base screen, package metadata, a selectable main menu, deferred launching for registered game entrypoints, and Klondike Solitaire as its first playable game.

## Project direction

- Build the application in Python, using Textual as the TUI framework and Rich for rendering.
- Present game visuals faithfully in the terminal rather than relying on graphical assets.
- Register games explicitly and keep game-specific rules within their game implementation.

## Status

The base screen defines a required content hook and guarded Escape-to-back action. The main menu displays supplied game metadata and launches a selected game's entrypoint. The installed `ascii-arcade` command registers and launches Klondike Solitaire. The game supports keyboard-only card movement, stock recycling, and completion; game discovery and other games are not implemented.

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
