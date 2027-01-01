"""Command-line entrypoint for ASCII Arcade."""

import sys
from collections.abc import Sequence

from textual.app import App

from .game_launch import create_game_screen
from .game_metadata import GameMetadata
from .main_menu_screen import MainMenuScreen

BUILT_IN_GAMES = (
    GameMetadata(
        "Klondike Solitaire",
        "Play a single-player game of Klondike Solitaire.",
        "aarcade.klondike:start",
    ),
)


class ArcadeApp(App):
    """Run the main menu for a sequence of available games."""

    def __init__(self, games: Sequence[GameMetadata]) -> None:
        super().__init__()
        self.games = tuple(games)

    def get_default_screen(self) -> MainMenuScreen:
        return MainMenuScreen(self.games)

    def launch_game(self, game: GameMetadata) -> None:
        """Launch a selected game's initial screen."""
        self.push_screen(create_game_screen(game))


def main(argv: Sequence[str] | None = None) -> int:
    """Start the application, rejecting unsupported command-line arguments."""
    if argv is None:
        argv = sys.argv[1:]
    if argv:
        print("usage: ascii-arcade", file=sys.stderr)
        return 2

    ArcadeApp(BUILT_IN_GAMES).run()
    return 0
