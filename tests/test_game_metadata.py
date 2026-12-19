from dataclasses import FrozenInstanceError

import pytest

from aarcade import GameMetadata


def test_game_metadata_accepts_valid_values() -> None:
    metadata = GameMetadata(
        name="Example Game",
        short_description="An example game.",
        entrypoint="aarcade.games.example:run",
    )

    assert metadata.name == "Example Game"
    assert metadata.short_description == "An example game."
    assert metadata.entrypoint == "aarcade.games.example:run"


def test_game_metadata_is_immutable() -> None:
    metadata = GameMetadata("Example Game", "An example game.", "games.example:run")

    with pytest.raises(FrozenInstanceError):
        metadata.name = "Changed"


@pytest.mark.parametrize(
    ("field_name", "value"),
    [
        ("name", ""),
        ("name", "  "),
        ("short_description", ""),
        ("short_description", "  "),
        ("entrypoint", ""),
    ],
)
def test_game_metadata_rejects_empty_required_fields(
    field_name: str, value: str
) -> None:
    values = {
        "name": "Example Game",
        "short_description": "An example game.",
        "entrypoint": "games.example:run",
    }
    values[field_name] = value

    with pytest.raises(ValueError, match=field_name):
        GameMetadata(**values)


@pytest.mark.parametrize(
    "entrypoint",
    [
        "games.example",
        ":run",
        "games.example:",
        "a..b:run",
        "games.example:run:again",
        "games.example:run-now",
    ],
)
def test_game_metadata_rejects_malformed_entrypoints(entrypoint: str) -> None:
    with pytest.raises(ValueError, match="entrypoint"):
        GameMetadata("Example Game", "An example game.", entrypoint)


def test_game_metadata_rejects_non_string_fields() -> None:
    with pytest.raises(TypeError, match="name"):
        GameMetadata(None, "An example game.", "games.example:run")
