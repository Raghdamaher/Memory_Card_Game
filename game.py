
import time
from enum import Enum, auto
from board import Board


# Board size -> difficulty multiplier
MULTIPLIERS = {
    12: 1,
    16: 2,
    24: 3
}


class SelectResult(Enum):
    IGNORED = auto()
    FIRST = auto()
    MATCH = auto()
    MISMATCH = auto()


class Game:
    def __init__(self, rows, cols):
        self.board = Board(rows, cols)
        self.attempts = 0
        self.matched_pairs = 0
        self.selected_cards = []

        # Timer attributes
        self.start_time = None
        self.end_time = None

    def select_card(self, position):

        # Prevent selecting a third card while waiting
        # for the two mismatched cards to be hidden.
        waiting_to_hide = len(self.selected_cards) == 2

        if waiting_to_hide or not self.board.is_valid_selection(position):
            return SelectResult.IGNORED

        card = self.board.get_card(position)

        # Start the timer when the player selects the first valid card.
        if self.start_time is None:
            self.start_time = time.monotonic()

        card.reveal()
        self.selected_cards.append(card)

        if len(self.selected_cards) == 1:
            return SelectResult.FIRST

        # Count one attempt after selecting the second card.
        self.attempts += 1

        return self.check_match()

    def check_match(self):

        card1, card2 = self.selected_cards

        if card1.value != card2.value:
            return SelectResult.MISMATCH

        card1.match()
        card2.match()

        self.matched_pairs += 1
        self.selected_cards.clear()

        # Stop the timer when all cards are matched.
        if self.board.is_complete():
            self.end_time = time.monotonic()

        return SelectResult.MATCH

    def hide_mismatched_cards(self):

        for card in self.selected_cards:
            card.hide()

        self.selected_cards.clear()

    def is_game_over(self):
        return self.board.is_complete()

    def elapsed_time(self):
        # Return zero if the game hasn't started.
        if self.start_time is None:
            return 0

        # Use end_time if the game is finished,
        # otherwise calculate the current elapsed time.
        end = (
            self.end_time
            if self.end_time is not None
            else time.monotonic()
        )

        return int(end - self.start_time)

    def score(self):
        mistakes = self.attempts - self.matched_pairs

        points = (
            self.matched_pairs * 100
            - mistakes * 10
            - self.elapsed_time()
        )

        # Prevent negative scores and apply difficulty multiplier.
        return max(0, points) * MULTIPLIERS[self.board.size]

    def restart(self):
        self.board.reset()

        self.attempts = 0
        self.matched_pairs = 0
        self.selected_cards.clear()

        # Reset timer for the new game.
        self.start_time = None
        self.end_time = None
