import time
from enum import Enum, auto

from board import Board
from player import validate_name

# Difficulty name -> (rows, columns)
DIFFICULTIES = {"Easy": (3, 4), "Medium": (4, 4), "Hard": (4, 6)}

# Board size -> score multiplier
# Board size -> starting score
START_SCORES = {12: 1500, 16: 4000, 24: 12000}


class SelectResult(Enum):
    IGNORED = auto()
    FIRST = auto()
    MATCH = auto()
    MISMATCH = auto()


class Game:
    """One round of the memory game."""

    def __init__(self, rows, cols):
        self.points = 0
        names = {size: name for name, size in DIFFICULTIES.items()}
        if (rows, cols) not in names:
            raise ValueError("Unknown difficulty.")

        self.difficulty = names[(rows, cols)]
        self.board = Board(rows, cols)
        self.attempts = 0
        self.matched_pairs = 0
        self.selected_cards = []
        self.start_time = None
        self.end_time = None

    def select_card(self, position):
        """Try to reveal a card and report what happened."""
        # Two selected cards means a mismatch is waiting to hide.
        waiting_to_hide = len(self.selected_cards) == 2
        if waiting_to_hide or not self.board.is_valid_selection(position):
            return SelectResult.IGNORED

        # The timer starts on the first valid click.
        if self.start_time is None:
            self.start_time = time.monotonic()

        card = self.board.get_card(position)
        card.reveal()
        self.selected_cards.append(card)

        if len(self.selected_cards) == 1:
            return SelectResult.FIRST

        self.attempts += 1
        return self.check_match()

    def check_match(self):
        """Compare the two selected cards."""
        card1, card2 = self.selected_cards
        if card1.value != card2.value:
            self.points = max(0, self.points - 50)
            return SelectResult.MISMATCH

        self.points += 100
        card1.match()
        card2.match()
        self.matched_pairs += 1
        self.selected_cards.clear()

        if self.is_game_over():
            self.end_time = time.monotonic()
        return SelectResult.MATCH

    def hide_mismatched_cards(self):
        """Hide the two mismatched cards, if there are any."""
        if len(self.selected_cards) != 2:
            return
        for card in self.selected_cards:
            card.hide()
        self.selected_cards.clear()

    def is_game_over(self):
        return self.board.is_complete()

    def remaining_pairs(self):
        return self.board.size // 2 - self.matched_pairs

    def elapsed_time(self):
        """Whole seconds since the first click; frozen at completion."""
        if self.start_time is None:
            return 0
        end = self.end_time if self.end_time is not None else time.monotonic()
        return int(end - self.start_time)

    def score(self):
        """Start high; lose 1 per second and 15 per mismatch."""
        mistakes = self.attempts - self.matched_pairs
        points = (START_SCORES[self.board.size]
                  - self.elapsed_time()
                  - mistakes * 15)
        return max(0, points)
    def result(self, name):
        """Return the record of a completed game."""
        if not self.is_game_over():
            raise ValueError("The game is not finished.")
        return {"name": validate_name(name),
                "difficulty": self.difficulty,
                "attempts": self.attempts,
                "time": self.elapsed_time(),
                "score": self.score()}

    def restart(self):
        self.points = 0
        self.board.reset()
        self.attempts = 0
        self.matched_pairs = 0
        self.selected_cards.clear()
        self.start_time = None
        self.end_time = None