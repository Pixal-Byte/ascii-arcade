import asyncio

import pytest
from textual.app import App, ComposeResult
from textual.widgets import Static

from aarcade import BaseScreen


class ContentScreen(BaseScreen):
    def compose_content(self) -> ComposeResult:
        yield Static("screen content")


class RootScreenApp(App):
    def get_default_screen(self) -> ContentScreen:
        return ContentScreen(id="root")


class StackedScreenApp(RootScreenApp):
    def on_mount(self) -> None:
        self.push_screen(ContentScreen(id="child"))


def test_base_screen_requires_content_implementation() -> None:
    with pytest.raises(NotImplementedError, match="compose_content"):
        list(BaseScreen().compose())


def test_escape_on_root_screen_does_not_pop() -> None:
    async def run_test() -> None:
        app = RootScreenApp()
        async with app.run_test() as pilot:
            root_screen = app.screen
            await pilot.press("escape")
            assert app.screen is root_screen

    asyncio.run(run_test())


def test_escape_returns_to_previous_screen() -> None:
    async def run_test() -> None:
        app = StackedScreenApp()
        async with app.run_test() as pilot:
            assert app.screen.id == "child"
            await pilot.press("escape")
            assert app.screen.id == "root"

    asyncio.run(run_test())
