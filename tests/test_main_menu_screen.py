import asyncio

from textual.app import App
from textual.widgets import ListView, Static

from aarcade import GameMetadata, GamePlaceholderScreen, MainMenuScreen

GAMES = (
    GameMetadata("First Game", "The first test game.", "games.first:run"),
    GameMetadata("Second Game", "The second test game.", "games.second:run"),
)


class MainMenuApp(App):
    def get_default_screen(self) -> MainMenuScreen:
        return MainMenuScreen(GAMES)


class EmptyMainMenuApp(App):
    def get_default_screen(self) -> MainMenuScreen:
        return MainMenuScreen(())


def test_main_menu_highlights_first_game() -> None:
    async def run_test() -> None:
        app = MainMenuApp()
        async with app.run_test() as pilot:
            game_list = app.screen.query_one("#game-list", ListView)
            assert game_list.index == 0
            assert [
                widget.content for widget in game_list.children[0].query(Static)
            ] == ["First Game", "The first test game."]
            await pilot.press("down")
            assert game_list.index == 1
            await pilot.press("up")
            assert game_list.index == 0

    asyncio.run(run_test())


def test_enter_opens_placeholder_for_selected_game() -> None:
    async def run_test() -> None:
        app = MainMenuApp()
        async with app.run_test() as pilot:
            await pilot.press("down", "enter")
            assert isinstance(app.screen, GamePlaceholderScreen)
            assert [widget.content for widget in app.screen.query(Static)] == [
                "Second Game",
                "The second test game.",
                "Gameplay is not implemented yet.",
            ]

    asyncio.run(run_test())


def test_escape_returns_with_selection_preserved() -> None:
    async def run_test() -> None:
        app = MainMenuApp()
        async with app.run_test() as pilot:
            menu = app.screen
            await pilot.press("down", "enter", "escape")
            assert app.screen is menu
            assert menu.query_one("#game-list", ListView).index == 1

    asyncio.run(run_test())


def test_empty_menu_has_no_selectable_or_activatable_item() -> None:
    async def run_test() -> None:
        app = EmptyMainMenuApp()
        async with app.run_test() as pilot:
            assert app.screen.query_one("#empty-state", Static).content == (
                "No games are available."
            )
            assert not app.screen.query(ListView).nodes
            await pilot.press("enter")
            assert len(app.screen_stack) == 1

    asyncio.run(run_test())
