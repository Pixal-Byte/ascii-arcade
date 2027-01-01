import asyncio

import pytest
from textual.widgets import Static

from aarcade.cli import BUILT_IN_GAMES, ArcadeApp, main
from aarcade.klondike import KlondikeScreen
from aarcade.main_menu_screen import MainMenuScreen


def test_app_starts_with_klondike_main_menu() -> None:
    async def run_test() -> None:
        app = ArcadeApp(BUILT_IN_GAMES)
        async with app.run_test():
            assert isinstance(app.screen, MainMenuScreen)
            assert app.screen.games == BUILT_IN_GAMES
            assert len(app.screen.games) == 1
            assert [game.name for game in app.screen.games] == ["Klondike Solitaire"]
            assert (
                app.screen.query_one("#game-list")
                .children[0]
                .query_one(".game-name", Static)
                .content
                == "Klondike Solitaire"
            )

    asyncio.run(run_test())


def test_installed_command_game_entrypoint_launches_and_returns_to_menu() -> None:
    async def run_test() -> None:
        app = ArcadeApp(BUILT_IN_GAMES)
        async with app.run_test() as pilot:
            menu = app.screen
            await pilot.press("enter")
            assert isinstance(app.screen, KlondikeScreen)
            assert len(app.screen_stack) == 2
            await pilot.press("escape")
            assert app.screen is menu

    asyncio.run(run_test())


def test_main_starts_app_without_arguments(monkeypatch: pytest.MonkeyPatch) -> None:
    started: list[ArcadeApp] = []
    monkeypatch.setattr(ArcadeApp, "run", lambda self: started.append(self))

    assert main([]) == 0
    assert len(started) == 1
    assert isinstance(started[0].get_default_screen(), MainMenuScreen)
    assert started[0].get_default_screen().games == BUILT_IN_GAMES


@pytest.mark.parametrize("argument", ["unexpected", "-h", "--help"])
def test_main_rejects_arguments_without_starting_app(
    argument: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    started: list[ArcadeApp] = []
    monkeypatch.setattr(ArcadeApp, "run", lambda self: started.append(self))

    assert main([argument]) == 2
    assert not started
    assert capsys.readouterr().err == "usage: ascii-arcade\n"
