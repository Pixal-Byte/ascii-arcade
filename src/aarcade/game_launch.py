"""Runtime loading for registered game entrypoints."""

from importlib import import_module

from .base_screen import BaseScreen
from .game_metadata import GameMetadata


class GameLaunchError(RuntimeError):
    """Raised when a game's entrypoint cannot produce an initial screen."""

    def __init__(self, game: GameMetadata, reason: str) -> None:
        self.game = game
        self.entrypoint = game.entrypoint
        super().__init__(
            f"Could not launch {game.name!r} using entrypoint "
            f"{game.entrypoint!r}: {reason}"
        )


def create_game_screen(game: GameMetadata) -> BaseScreen:
    """Resolve and invoke a game's entrypoint when it is selected."""
    module_path, _, callable_name = game.entrypoint.partition(":")
    try:
        entrypoint = getattr(import_module(module_path), callable_name)
    except Exception as error:
        raise GameLaunchError(game, f"could not resolve entrypoint: {error}") from error

    if not callable(entrypoint):
        raise GameLaunchError(game, "entrypoint target is not callable")

    screen = entrypoint()
    if not isinstance(screen, BaseScreen):
        raise GameLaunchError(
            game,
            f"entrypoint returned {type(screen).__name__}, expected BaseScreen",
        )
    return screen
