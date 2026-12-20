"""Command-line entrypoint for ASCII Arcade."""

import sys
from collections.abc import Sequence

from textual.app import App

from .game_metadata import GameMetadata
from .main_menu_screen import MainMenuScreen


class ArcadeApp(App):
    """Run the main menu for a sequence of available games."""

    def __init__(self, games: Sequence[GameMetadata]) -> None:
        super().__init__()
        self.games = tuple(games)

    def get_default_screen(self) -> MainMenuScreen:
        return MainMenuScreen(self.games)


def main(argv: Sequence[str] | None = None) -> int:
    """Start the application, rejecting unsupported command-line arguments."""
    if argv is None:
        argv = sys.argv[1:]
    if argv:
        print("usage: ascii-arcade", file=sys.stderr)
        return 2

    ArcadeApp(()).run()
    return 0
