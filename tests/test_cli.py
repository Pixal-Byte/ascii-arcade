import asyncio

import pytest
from textual.widgets import Static

from aarcade.cli import ArcadeApp, main
from aarcade.main_menu_screen import MainMenuScreen


def test_app_starts_with_empty_main_menu() -> None:
    async def run_test() -> None:
        app = ArcadeApp(())
        async with app.run_test():
            assert isinstance(app.screen, MainMenuScreen)
            assert app.screen.games == ()
            assert (
                app.screen.query_one("#empty-state", Static).content
                == "No games are available."
            )

    asyncio.run(run_test())


def test_main_starts_app_without_arguments(monkeypatch: pytest.MonkeyPatch) -> None:
    started: list[ArcadeApp] = []
    monkeypatch.setattr(ArcadeApp, "run", lambda self: started.append(self))

    assert main([]) == 0
    assert len(started) == 1
    assert isinstance(started[0].get_default_screen(), MainMenuScreen)
    assert started[0].get_default_screen().games == ()


@pytest.mark.parametrize("argument", ["unexpected", "-h", "--help"])
def test_main_rejects_arguments_without_starting_app(
    argument: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    started: list[ArcadeApp] = []
    monkeypatch.setattr(ArcadeApp, "run", lambda self: started.append(self))

    assert main([argument]) == 2
    assert not started
    assert capsys.readouterr().err == "usage: ascii-arcade\n"
