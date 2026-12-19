"""Main menu and UI-only game placeholder screens."""

from collections.abc import Sequence

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import ListItem, ListView, Static

from .base_screen import BaseScreen
from .game_metadata import GameMetadata


class MainMenuScreen(BaseScreen):
    """Display available games and open their placeholder screens."""

    def __init__(self, games: Sequence[GameMetadata]) -> None:
        super().__init__()
        self.games = tuple(games)

    def compose_content(self) -> ComposeResult:
        yield Static("Main Menu", classes="screen-heading")
        if not self.games:
            yield Static("No games are available.", id="empty-state")
            return

        items = [
            ListItem(
                Vertical(
                    Static(game.name, classes="game-name"),
                    Static(game.short_description, classes="game-description"),
                )
            )
            for game in self.games
        ]
        yield ListView(*items, initial_index=0, id="game-list")

    def on_mount(self) -> None:
        if self.games:
            self.query_one("#game-list", ListView).focus()

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        self.app.push_screen(GamePlaceholderScreen(self.games[event.index]))


class GamePlaceholderScreen(BaseScreen):
    """Show game metadata while gameplay is not implemented."""

    def __init__(self, game: GameMetadata) -> None:
        super().__init__()
        self.game = game

    def compose_content(self) -> ComposeResult:
        yield Static(self.game.name, classes="screen-heading")
        yield Static(self.game.short_description)
        yield Static("Gameplay is not implemented yet.")
