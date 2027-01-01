"""Klondike Solitaire game state and terminal screen."""

from __future__ import annotations

import random
from dataclasses import dataclass, replace
from typing import TypeAlias

from textual.app import ComposeResult
from textual.binding import Binding
from textual.widgets import Static

from .base_screen import BaseScreen

SUITS = ("S", "H", "D", "C")
RANKS = tuple(range(1, 14))
Pile: TypeAlias = tuple[str, int]


@dataclass(frozen=True)
class Card:
    rank: int
    suit: str
    face_up: bool = False

    def __post_init__(self) -> None:
        if self.rank not in RANKS or self.suit not in SUITS:
            raise ValueError("Cards require a standard rank and suit.")

    @property
    def colour(self) -> str:
        return "red" if self.suit in ("H", "D") else "black"

    @property
    def code(self) -> str:
        rank = {1: "A", 11: "J", 12: "Q", 13: "K"}.get(self.rank, str(self.rank))
        return f"{rank}{self.suit}"


class IllegalMove(ValueError):
    """Raised when a requested card move violates Klondike rules."""


class KlondikeGame:
    """The card state and move rules for one Klondike deal."""

    def __init__(self, deck: list[Card] | None = None) -> None:
        cards = (
            deck
            if deck is not None
            else [Card(rank, suit) for suit in SUITS for rank in RANKS]
        )
        if len(cards) != 52 or len({(card.rank, card.suit) for card in cards}) != 52:
            raise ValueError("A Klondike deal requires a standard 52-card deck.")
        cards = [replace(card, face_up=False) for card in cards]
        if deck is None:
            random.shuffle(cards)

        self.tableau: list[list[Card]] = [[] for _ in range(7)]
        for column_index, column in enumerate(self.tableau):
            for _ in range(column_index + 1):
                column.append(cards.pop(0))
            column[-1] = replace(column[-1], face_up=True)
        self.stock = cards
        self.waste: list[Card] = []
        self.foundations: list[list[Card]] = [[] for _ in SUITS]

    @property
    def won(self) -> bool:
        return sum(len(pile) for pile in self.foundations) == 52

    def draw_or_recycle(self) -> str:
        if self.stock:
            card = replace(self.stock.pop(), face_up=True)
            self.waste.append(card)
            return f"Drew {card.code}."
        if self.waste:
            self.stock = [replace(card, face_up=False) for card in reversed(self.waste)]
            self.waste.clear()
            return "Recycled the waste into the stock."
        return "The stock and waste are empty."

    def move(self, source: Pile, card_index: int | None, destination: Pile) -> Card:
        """Move a selected card or tableau run, raising IllegalMove if invalid."""
        source_kind, source_index = source
        destination_kind, destination_index = destination
        if source == destination:
            raise IllegalMove("Choose a different destination.")
        if source_kind == "stock":
            raise IllegalMove("Cards cannot be moved directly from the stock.")
        if destination_kind not in ("tableau", "foundation"):
            raise IllegalMove("Choose a tableau column or foundation.")

        cards = self._cards_to_move(source_kind, source_index, card_index)
        head = cards[0]
        if destination_kind == "tableau":
            target = self.tableau[destination_index]
            if target:
                top = target[-1]
                if (
                    not top.face_up
                    or head.rank != top.rank - 1
                    or head.colour == top.colour
                ):
                    raise IllegalMove(
                        "Tableau cards must descend and alternate colours."
                    )
            elif head.rank != 13:
                raise IllegalMove("Only a King can start an empty column.")
        else:
            target = self.foundations[destination_index]
            if len(cards) != 1:
                raise IllegalMove("Only one card can be moved to a foundation.")
            if target:
                top = target[-1]
                if head.suit != top.suit or head.rank != top.rank + 1:
                    raise IllegalMove("Foundations build up by suit from Ace.")
            elif head.rank != 1 or head.suit != SUITS[destination_index]:
                raise IllegalMove("A foundation must start with its matching Ace.")

        self._remove_source(source_kind, source_index, card_index)
        target.extend(replace(card, face_up=True) for card in cards)
        return head

    def _cards_to_move(
        self, kind: str, pile_index: int, card_index: int | None
    ) -> list[Card]:
        if kind == "tableau":
            column = self.tableau[pile_index]
            if card_index is None or not 0 <= card_index < len(column):
                raise IllegalMove("Select a face-up tableau card.")
            if not column[card_index].face_up:
                raise IllegalMove("Face-down cards cannot be moved.")
            cards = column[card_index:]
            if any(not card.face_up for card in cards):
                raise IllegalMove("Face-down cards cannot be moved.")
            if any(
                upper.rank != lower.rank + 1 or upper.colour == lower.colour
                for upper, lower in zip(cards, cards[1:])
            ):
                raise IllegalMove(
                    "Selected tableau cards must descend and alternate colours."
                )
            return cards
        if card_index is not None:
            raise IllegalMove("Only tableau cards can be selected within a pile.")
        if kind == "waste" and self.waste:
            return [self.waste[-1]]
        if kind == "foundation" and self.foundations[pile_index]:
            return [self.foundations[pile_index][-1]]
        if kind in ("waste", "foundation"):
            raise IllegalMove("That pile is empty.")
        raise IllegalMove("That is not a movable pile.")

    def _remove_source(
        self, kind: str, pile_index: int, card_index: int | None
    ) -> None:
        if kind == "tableau":
            column = self.tableau[pile_index]
            del column[card_index:]
            if column and not column[-1].face_up:
                column[-1] = replace(column[-1], face_up=True)
        elif kind == "waste":
            self.waste.pop()
        else:
            self.foundations[pile_index].pop()


class KlondikeScreen(BaseScreen):
    """Keyboard-only screen for a single Klondike deal."""

    BINDINGS = [
        Binding("left", "focus_left", "Previous pile", show=False),
        Binding("right", "focus_right", "Next pile", show=False),
        Binding("up", "card_up", "Previous card", show=False),
        Binding("down", "card_down", "Next card", show=False),
        Binding("enter", "activate", "Select or move", show=False),
        Binding("n", "new_game", "New game", show=False),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.game = KlondikeGame()
        self.focus_index = 0
        self.tableau_cursor = [len(column) - 1 for column in self.game.tableau]
        self.selected: tuple[Pile, int | None] | None = None
        self.message = "Enter draws from the stock. Select a card, then a destination."

    def compose_content(self) -> ComposeResult:
        yield Static("KLONDIKE SOLITAIRE", classes="screen-heading")
        yield Static(self.render_board(), id="board", markup=False)
        yield Static(self.message, id="status")
        yield Static("", id="victory")

    def action_focus_left(self) -> None:
        self.focus_index = (self.focus_index - 1) % 13
        self._refresh()

    def action_focus_right(self) -> None:
        self.focus_index = (self.focus_index + 1) % 13
        self._refresh()

    def action_card_up(self) -> None:
        self._move_tableau_cursor(-1)

    def action_card_down(self) -> None:
        self._move_tableau_cursor(1)

    def _move_tableau_cursor(self, direction: int) -> None:
        kind, index = self._focused_pile()
        if kind == "tableau":
            visible = [
                i for i, card in enumerate(self.game.tableau[index]) if card.face_up
            ]
            if visible:
                current = self.tableau_cursor[index]
                position = (
                    visible.index(current) if current in visible else len(visible) - 1
                )
                position = max(0, min(len(visible) - 1, position + direction))
                self.tableau_cursor[index] = visible[position]
                self._refresh()

    def action_activate(self) -> None:
        if self.game.won:
            return
        destination = self._focused_pile()
        if self.selected is None:
            if destination[0] == "stock":
                self.message = self.game.draw_or_recycle()
            else:
                self._select_source(destination)
        elif destination == self.selected[0]:
            self.selected = None
            self.message = "Selection cleared."
        else:
            source, card_index = self.selected
            try:
                card = self.game.move(source, card_index, destination)
            except (IllegalMove, IndexError) as error:
                self.message = f"Illegal move: {error}"
            else:
                self.selected = None
                self.message = f"Moved {card.code}."
                self.tableau_cursor = [len(column) - 1 for column in self.game.tableau]
                if self.game.won:
                    self.message = (
                        "You win! Press N for a new deal, or Escape for the menu."
                    )
                    self.query_one("#victory", Static).update(
                        "ALL 52 CARDS ARE ON THE FOUNDATIONS\n"
                        "N: New shuffled game    Escape: Main menu"
                    )
        self._refresh()

    def _select_source(self, pile: Pile) -> None:
        kind, index = pile
        if kind == "tableau":
            card_index: int | None = self.tableau_cursor[index]
            visible = [
                i for i, card in enumerate(self.game.tableau[index]) if card.face_up
            ]
            if card_index not in visible:
                card_index = visible[-1] if visible else None
                if card_index is not None:
                    self.tableau_cursor[index] = card_index
        else:
            card_index = None
        try:
            self.game._cards_to_move(kind, index, card_index)
        except (IllegalMove, IndexError) as error:
            self.message = str(error)
        else:
            self.selected = (pile, card_index)
            self.message = "Choose a destination pile."
        self._refresh()

    def action_new_game(self) -> None:
        if self.game.won:
            self.game = KlondikeGame()
            self.focus_index = 0
            self.tableau_cursor = [len(column) - 1 for column in self.game.tableau]
            self.selected = None
            self.message = "New deal. Enter draws from the stock."
            self.query_one("#victory", Static).update("")
            self._refresh()

    def _focused_pile(self) -> Pile:
        if self.focus_index < 2:
            return ("stock", 0) if self.focus_index == 0 else ("waste", 0)
        if self.focus_index < 6:
            return ("foundation", self.focus_index - 2)
        return ("tableau", self.focus_index - 6)

    def render_board(self) -> str:
        focus = self._focused_pile()
        selected_pile = self.selected[0] if self.selected else None

        def label(pile: Pile, text: str) -> str:
            if pile == focus:
                return f">{text}<"
            if pile == selected_pile:
                return f"*{text}*"
            return f" {text} "

        stock_code = "##" if self.game.stock else "--"
        waste_code = self.game.waste[-1].code if self.game.waste else "--"
        top = [
            label(("stock", 0), "STOCK"),
            label(("waste", 0), "WASTE"),
            *[
                label(("foundation", i), f"FOUNDATION {suit}")
                for i, suit in enumerate(SUITS)
            ],
        ]
        values = [
            f"[{stock_code}]",
            f"[{waste_code}]",
            *[f"[{pile[-1].code if pile else '--'}]" for pile in self.game.foundations],
        ]
        lines = ["  ".join(top), "  ".join(values), "", "TABLEAU"]
        lines.append("".join(f" {i + 1:<6}" for i in range(7)))
        height = max(map(len, self.game.tableau))
        for row in range(height):
            cells: list[str] = []
            for column_index, column in enumerate(self.game.tableau):
                if not column:
                    token = "--"
                    if focus == ("tableau", column_index):
                        token = ">--<"
                elif row >= len(column):
                    token = ""
                elif column[row].face_up:
                    token = column[row].code
                    if self.selected == (("tableau", column_index), row):
                        token = f"{{{token}}}"
                    elif (
                        focus == ("tableau", column_index)
                        and self.tableau_cursor[column_index] == row
                    ):
                        token = f"[{token}]"
                else:
                    token = "##"
                cells.append(f"{token:<6}")
            lines.append("".join(cells))
        lines.append("")
        lines.append(
            "Left/Right: piles   Up/Down: tableau cards   Enter: select/move/draw"
        )
        return "\n".join(lines)

    def _refresh(self) -> None:
        self.query_one("#board", Static).update(self.render_board())
        self.query_one("#status", Static).update(self.message)


def start() -> KlondikeScreen:
    """Create a fresh initial screen for the registered game entrypoint."""
    return KlondikeScreen()
