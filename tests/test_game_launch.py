import asyncio
from types import SimpleNamespace

import pytest
from textual.app import ComposeResult
from textual.widgets import Static

from aarcade import BaseScreen, GameLaunchError, GameMetadata
from aarcade.cli import ArcadeApp
from aarcade.game_launch import create_game_screen

GAME = GameMetadata("Test Game", "A test game.", "test_game_module:start")


class GameRootScreen(BaseScreen):
    def compose_content(self) -> ComposeResult:
        yield Static("test game")


def test_selected_game_entrypoint_is_loaded_and_pushed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    imported: list[str] = []
    invoked: list[bool] = []

    def start_game() -> GameRootScreen:
        invoked.append(True)
        return GameRootScreen()

    def import_module(module_path: str) -> SimpleNamespace:
        imported.append(module_path)
        return SimpleNamespace(start=start_game)

    monkeypatch.setattr("aarcade.game_launch.import_module", import_module)

    async def run_test() -> None:
        app = ArcadeApp((GAME,))
        async with app.run_test() as pilot:
            menu = app.screen
            assert imported == []
            assert invoked == []

            await pilot.press("enter")

            assert imported == ["test_game_module"]
            assert invoked == [True]
            assert isinstance(app.screen, GameRootScreen)
            assert len(app.screen_stack) == 2
            await pilot.press("escape")
            assert app.screen is menu

    asyncio.run(run_test())


@pytest.mark.parametrize(
    ("failure_mode", "cause_type"),
    [
        ("import", ImportError),
        ("attribute", AttributeError),
    ],
)
def test_entrypoint_resolution_errors_include_game_context_and_cause(
    monkeypatch: pytest.MonkeyPatch,
    failure_mode: str,
    cause_type: type[Exception],
) -> None:
    def import_module(_module: str) -> SimpleNamespace:
        if failure_mode == "import":
            raise ImportError("module missing")
        return SimpleNamespace()

    monkeypatch.setattr("aarcade.game_launch.import_module", import_module)

    with pytest.raises(GameLaunchError) as error:
        create_game_screen(GAME)

    assert GAME.name in str(error.value)
    assert GAME.entrypoint in str(error.value)
    assert isinstance(error.value.__cause__, cause_type)


@pytest.mark.parametrize(
    ("target", "expected_return"),
    [
        (42, "not callable"),
        (lambda: object(), "expected BaseScreen"),
    ],
)
def test_invalid_entrypoint_targets_raise_game_launch_error(
    monkeypatch: pytest.MonkeyPatch, target: object, expected_return: str
) -> None:
    monkeypatch.setattr(
        "aarcade.game_launch.import_module",
        lambda _module: SimpleNamespace(start=target),
    )

    with pytest.raises(GameLaunchError, match=expected_return) as error:
        create_game_screen(GAME)

    assert GAME.name in str(error.value)
    assert GAME.entrypoint in str(error.value)


def test_entrypoint_callable_exceptions_are_not_wrapped(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    failure = RuntimeError("game initialization failed")

    def start_game() -> None:
        raise failure

    monkeypatch.setattr(
        "aarcade.game_launch.import_module",
        lambda _module: SimpleNamespace(start=start_game),
    )

    with pytest.raises(RuntimeError) as error:
        create_game_screen(GAME)

    assert error.value is failure
