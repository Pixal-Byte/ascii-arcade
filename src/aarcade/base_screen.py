"""Shared base screen for ASCII Arcade views."""

from textual.app import ComposeResult
from textual.binding import Binding
from textual.screen import Screen


class BaseScreen(Screen):
    """Base class for screens that supply their own content."""

    BINDINGS = [
        Binding("escape", "go_back", "Back", show=False),
    ]

    def compose(self) -> ComposeResult:
        """Compose the content provided by a concrete screen."""
        yield from self.compose_content()

    def compose_content(self) -> ComposeResult:
        """Yield the widgets that make up this screen."""
        raise NotImplementedError(
            f"{type(self).__name__} must implement compose_content()."
        )

    def action_go_back(self) -> None:
        """Return to the previous screen when one exists."""
        if len(self.app.screen_stack) > 1:
            self.app.pop_screen()
