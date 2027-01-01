import asyncio
from copy import deepcopy

import pytest
from textual.app import App
from textual.widgets import Static

from aarcade.cli import BUILT_IN_GAMES, ArcadeApp
from aarcade.klondike import SUITS, Card, IllegalMove, KlondikeGame, KlondikeScreen
from aarcade.main_menu_screen import MainMenuScreen


def ordered_deck() -> list[Card]:
    return [Card(rank, suit) for suit in SUITS for rank in range(1, 14)]


def test_initial_deal_has_seven_columns_and_only_top_cards_face_up() -> None:
    game = KlondikeGame(ordered_deck())

    assert [len(column) for column in game.tableau] == list(range(1, 8))
    assert len(game.stock) == 24
    assert len(game.waste) == 0
    assert all(
        [card.face_up for card in column] == [False] * (index) + [True]
        for index, column in enumerate(game.tableau)
    )
    assert (
        len(
            {(card.rank, card.suit) for column in game.tableau for card in column}
            | {(card.rank, card.suit) for card in game.stock}
        )
        == 52
    )


def test_stock_draw_and_unlimited_recycle_preserve_order() -> None:
    game = KlondikeGame(ordered_deck())
    draw_order = [card.code for card in reversed(game.stock)]

    assert [game.draw_or_recycle() for _ in range(24)] == [
        f"Drew {code}." for code in draw_order
    ]
    assert [card.code for card in game.waste] == draw_order
    assert game.stock == []

    assert game.draw_or_recycle() == "Recycled the waste into the stock."
    assert game.waste == []
    assert [card.code for card in reversed(game.stock)] == draw_order
    assert game.draw_or_recycle() == f"Drew {draw_order[0]}."
    assert [game.draw_or_recycle() for _ in range(23)] == [
        f"Drew {code}." for code in draw_order[1:]
    ]
    assert game.draw_or_recycle() == "Recycled the waste into the stock."
    assert game.draw_or_recycle() == f"Drew {draw_order[0]}."


def test_tableau_run_move_reveals_the_card_beneath_it() -> None:
    game = KlondikeGame(ordered_deck())
    game.tableau[0] = [Card(5, "H"), Card(8, "S", True), Card(7, "H", True)]
    game.tableau[1] = [Card(9, "H", True)]

    moved = game.move(("tableau", 0), 1, ("tableau", 1))

    assert moved.code == "8S"
    assert [card.code for card in game.tableau[1]] == ["9H", "8S", "7H"]
    assert all(card.face_up for card in game.tableau[1])
    assert game.tableau[0] == [Card(5, "H", True)]


def test_king_run_can_move_to_an_empty_tableau_column() -> None:
    game = KlondikeGame(ordered_deck())
    game.tableau[0] = [Card(13, "S", True), Card(12, "H", True)]
    game.tableau[4] = []

    game.move(("tableau", 0), 0, ("tableau", 4))

    assert [card.code for card in game.tableau[4]] == ["KS", "QH"]
    assert game.tableau[0] == []


def test_invalid_tableau_run_cannot_be_moved() -> None:
    game = KlondikeGame(ordered_deck())
    game.tableau[0] = [Card(8, "S", True), Card(6, "H", True)]
    game.tableau[1] = [Card(9, "H", True)]
    before = deepcopy((game.tableau, game.foundations))

    with pytest.raises(IllegalMove, match="Selected tableau cards"):
        game.move(("tableau", 0), 0, ("tableau", 1))

    assert (game.tableau, game.foundations) == before


@pytest.mark.parametrize(
    ("source", "card_index", "destination"),
    [
        (("tableau", 0), 0, ("tableau", 1)),
        (("tableau", 0), 0, ("foundation", 0)),
    ],
)
def test_illegal_move_preserves_every_pile(
    source: tuple[str, int],
    card_index: int,
    destination: tuple[str, int],
) -> None:
    game = KlondikeGame(ordered_deck())
    game.tableau[0] = [Card(7, "H", True)]
    game.tableau[1] = [Card(8, "H", True)]
    before = deepcopy((game.stock, game.waste, game.tableau, game.foundations))

    with pytest.raises(IllegalMove):
        game.move(source, card_index, destination)

    assert (game.stock, game.waste, game.tableau, game.foundations) == before


def test_foundations_build_by_suit_and_top_card_can_return_to_tableau() -> None:
    game = KlondikeGame(ordered_deck())
    game.foundations[0] = [Card(1, "S", True)]
    game.waste = [Card(2, "S", True)]
    game.tableau[0] = [Card(3, "H", True)]

    game.move(("waste", 0), None, ("foundation", 0))
    assert [card.code for card in game.foundations[0]] == ["AS", "2S"]
    game.move(("foundation", 0), None, ("tableau", 0))

    assert [card.code for card in game.tableau[0]] == ["3H", "2S"]
    assert [card.code for card in game.foundations[0]] == ["AS"]


def test_game_screen_selects_and_moves_a_tableau_run() -> None:
    class KlondikeApp(App):
        def get_default_screen(self) -> KlondikeScreen:
            return KlondikeScreen()

    async def run_test() -> None:
        app = KlondikeApp()
        async with app.run_test() as pilot:
            screen = app.screen
            screen.game.tableau[0] = [
                Card(8, "S", True),
                Card(7, "H", True),
            ]
            screen.game.tableau[1] = [Card(9, "H", True)]
            screen.tableau_cursor[0] = 0
            screen.focus_index = 6
            screen._refresh()

            await pilot.press("enter", "right", "enter")

            assert [card.code for card in screen.game.tableau[1]] == [
                "9H",
                "8S",
                "7H",
            ]
            assert screen.selected is None
            assert "Moved 8S." in screen.query_one("#status", Static).content

    asyncio.run(run_test())


def test_invalid_screen_move_preserves_state_and_shows_feedback() -> None:
    class KlondikeApp(App):
        def get_default_screen(self) -> KlondikeScreen:
            return KlondikeScreen()

    async def run_test() -> None:
        app = KlondikeApp()
        async with app.run_test() as pilot:
            screen = app.screen
            screen.game.waste = [Card(7, "H", True)]
            screen.game.foundations[0] = [Card(1, "S", True)]
            screen.focus_index = 1
            screen._refresh()
            before = deepcopy(
                (
                    screen.game.stock,
                    screen.game.waste,
                    screen.game.tableau,
                    screen.game.foundations,
                )
            )

            await pilot.press("enter", "right", "enter")

            assert (
                screen.game.stock,
                screen.game.waste,
                screen.game.tableau,
                screen.game.foundations,
            ) == before
            assert "Illegal move:" in screen.query_one("#status", Static).content

    asyncio.run(run_test())


def test_win_escape_returns_to_menu() -> None:
    async def run_test() -> None:
        app = ArcadeApp(BUILT_IN_GAMES)
        async with app.run_test() as pilot:
            await pilot.press("enter")
            screen = app.screen
            for index, suit in enumerate(SUITS):
                screen.game.foundations[index] = [
                    Card(rank, suit, True)
                    for rank in range(1, 13 if suit == "S" else 14)
                ]
            screen.game.waste = [Card(13, "S", True)]
            screen.focus_index = 1
            screen._refresh()

            await pilot.press("enter", "right", "enter")

            assert screen.game.won
            assert "You win!" in screen.query_one("#status", Static).content
            assert "ALL 52 CARDS" in screen.query_one("#victory", Static).content
            await pilot.press("escape")
            assert isinstance(app.screen, MainMenuScreen)

    asyncio.run(run_test())


def test_won_game_can_start_a_fresh_deal() -> None:
    class KlondikeApp(App):
        def get_default_screen(self) -> KlondikeScreen:
            return KlondikeScreen()

    async def run_test() -> None:
        app = KlondikeApp()
        async with app.run_test() as pilot:
            screen = app.screen
            for index, suit in enumerate(SUITS):
                screen.game.foundations[index] = [
                    Card(rank, suit, True)
                    for rank in range(1, 13 if suit == "S" else 14)
                ]
            screen.game.waste = [Card(13, "S", True)]
            screen.focus_index = 1
            screen._refresh()
            await pilot.press("enter", "right", "enter")

            assert screen.game.won
            await pilot.press("n")
            assert not screen.game.won
            assert len(screen.game.stock) == 24
            assert screen.query_one("#victory", Static).content == ""

    asyncio.run(run_test())


def test_stock_is_initial_focus_and_new_game_key_does_not_restart_early() -> None:
    class KlondikeApp(App):
        def get_default_screen(self) -> KlondikeScreen:
            return KlondikeScreen()

    async def run_test() -> None:
        app = KlondikeApp()
        async with app.run_test() as pilot:
            screen = app.screen
            original_game = screen.game
            board = screen.render_board()

            assert screen.focus_index == 0
            assert ">STOCK<" in board
            assert "[##]" in board
            assert screen.game.tableau[0][-1].code in board
            tableau_rows = board.split("\nTABLEAU\n", 1)[1]
            assert screen.game.tableau[1][0].code not in tableau_rows
            await pilot.press("n")
            assert screen.game is original_game

    asyncio.run(run_test())


def test_empty_tableau_columns_show_slot_and_focus() -> None:
    screen = KlondikeScreen()
    screen.game.tableau[0] = []
    screen.game.tableau[2] = []

    board = screen.render_board().split("\nTABLEAU\n", 1)[1].splitlines()
    assert board[1][:6].strip() == "--"
    assert board[1][12:18].strip() == "--"

    screen.game.waste = [Card(9, "H", True)]
    screen.selected = (("waste", 0), None)
    screen.focus_index = 8

    board = screen.render_board().split("\nTABLEAU\n", 1)[1].splitlines()
    assert board[1][:6].strip() == "--"
    assert board[1][12:18].strip() == ">--<"


@pytest.mark.parametrize("rank", [11, 12, 13])
def test_focused_face_cards_remain_visible(rank: int) -> None:
    class KlondikeApp(App):
        def get_default_screen(self) -> KlondikeScreen:
            return KlondikeScreen()

    async def run_test() -> None:
        app = KlondikeApp()
        async with app.run_test():
            screen = app.screen
            card = Card(rank, "S", True)
            screen.game.tableau[0] = [card]
            screen.tableau_cursor[0] = 0
            screen.focus_index = 6
            screen._refresh()

            board = screen.query_one("#board", Static)

            assert screen.selected is None
            assert card.code in board.render().plain

    asyncio.run(run_test())


def test_game_has_no_opponent_or_extra_gameplay_features() -> None:
    game = KlondikeGame(ordered_deck())
    screen = KlondikeScreen()

    assert not any(
        hasattr(game, name)
        for name in ("opponent", "score", "timer", "undo", "hints", "save", "resume")
    )
    assert {binding.key for binding in screen.BINDINGS} == {
        "left",
        "right",
        "up",
        "down",
        "enter",
        "n",
    }
