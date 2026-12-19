"""Metadata contract for registered games."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GameMetadata:
    """Describe a game without loading its entrypoint."""

    name: str
    short_description: str
    entrypoint: str

    def __post_init__(self) -> None:
        for field_name in ("name", "short_description", "entrypoint"):
            value = getattr(self, field_name)
            if not isinstance(value, str):
                raise TypeError(f"{field_name} must be a string")
            if not value.strip():
                raise ValueError(f"{field_name} must be a non-empty string")

        module_path, separator, callable_name = self.entrypoint.partition(":")
        module_parts = module_path.split(".")
        if (
            not separator
            or ":" in callable_name
            or any(not part.isidentifier() for part in module_parts)
            or not callable_name.isidentifier()
        ):
            raise ValueError(
                "entrypoint must have the form 'dotted.module.path:callable'"
            )
