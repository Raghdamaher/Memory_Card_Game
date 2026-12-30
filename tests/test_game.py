
import unittest
from collections import Counter
from unittest.mock import patch

from board import Board
from card import Card
from game import Game, SelectResult
from player import validate_name

class FakeBoard:
    """A board with a fixed card order, used to test game logic."""

    def __init__(self):
        self.size = 12
        self.cards = [
            Card("Lion", "lion.png"),
            Card("Lion", "lion.png"),

            Card("Tiger", "tiger.png"),
            Card("Tiger", "tiger.png"),

            Card("Bear", "bear.png"),
            Card("Bear", "bear.png"),

            Card("Cat", "cat.png"),
            Card("Cat", "cat.png"),

            Card("Fox", "fox.png"),
            Card("Fox", "fox.png"),

            Card("Elephant", "elephant.png"),
            Card("Elephant", "elephant.png"),
        ]

    def get_card(self, position):
        if 0 <= position < len(self.cards):
            return self.cards[position]
        return None

    def is_valid_selection(self, position):
        card = self.get_card(position)

        if card is None:
            return False

        return not card.is_matched and not card.is_revealed

    def is_complete(self):
        return all(card.is_matched for card in self.cards)

    def reset(self):
        for card in self.cards:
            card.reset()


class TestGame(unittest.TestCase):

    def setUp(self):
        self.fake_board = FakeBoard()

        with patch("game.Board", return_value=self.fake_board):
            self.game = Game(3, 4)

    def test_first_card_selection(self):
        result = self.game.select_card(0)

        self.assertEqual(result, SelectResult.FIRST)
        self.assertEqual(len(self.game.selected_cards), 1)
        self.assertTrue(self.fake_board.cards[0].is_revealed)
        self.assertEqual(self.game.attempts, 0)

    def test_matching_cards(self):
        self.game.select_card(0)
        result = self.game.select_card(1)

        self.assertEqual(result, SelectResult.MATCH)
        self.assertEqual(self.game.matched_pairs, 1)
        self.assertEqual(self.game.attempts, 1)
        self.assertEqual(len(self.game.selected_cards), 0)
        self.assertTrue(self.fake_board.cards[0].is_matched)
        self.assertTrue(self.fake_board.cards[1].is_matched)

    def test_mismatching_cards(self):
        self.game.select_card(0)
        result = self.game.select_card(2)

        self.assertEqual(result, SelectResult.MISMATCH)
        self.assertEqual(self.game.attempts, 1)
        self.assertEqual(self.game.matched_pairs, 0)
        self.assertEqual(len(self.game.selected_cards), 2)

    def test_cannot_select_third_card(self):
        self.game.select_card(0)
        self.game.select_card(2)

        result = self.game.select_card(1)

        self.assertEqual(result, SelectResult.IGNORED)
        self.assertFalse(self.fake_board.cards[1].is_revealed)
        self.assertEqual(len(self.game.selected_cards), 2)

    def test_hide_mismatched_cards(self):
        self.game.select_card(0)
        self.game.select_card(2)

        self.game.hide_mismatched_cards()

        self.assertFalse(self.fake_board.cards[0].is_revealed)
        self.assertFalse(self.fake_board.cards[2].is_revealed)
        self.assertEqual(len(self.game.selected_cards), 0)

    def test_cannot_select_revealed_card(self):
        self.game.select_card(0)

        result = self.game.select_card(0)

        self.assertEqual(result, SelectResult.IGNORED)
        self.assertEqual(len(self.game.selected_cards), 1)

    def test_cannot_select_matched_card(self):
        self.game.select_card(0)
        self.game.select_card(1)

        result = self.game.select_card(0)

        self.assertEqual(result, SelectResult.IGNORED)

    def test_invalid_position(self):
        self.assertEqual(
            self.game.select_card(-1),
            SelectResult.IGNORED
        )

        self.assertEqual(
            self.game.select_card(12),
            SelectResult.IGNORED
        )

    def test_game_completion(self):
        # Match all 6 pairs (12 cards).
        for position in range(0, 12, 2):
            self.game.select_card(position)
            self.game.select_card(position + 1)

        self.assertTrue(self.game.is_game_over())
        self.assertEqual(self.game.matched_pairs, 6)

    def test_restart(self):
        self.game.select_card(0)
        self.game.select_card(1)

        self.game.restart()

        self.assertEqual(self.game.attempts, 0)
        self.assertEqual(self.game.matched_pairs, 0)
        self.assertEqual(len(self.game.selected_cards), 0)
        self.assertIsNone(self.game.start_time)
        self.assertIsNone(self.game.end_time)

        for card in self.fake_board.cards:
            self.assertFalse(card.is_revealed)
            self.assertFalse(card.is_matched)

    def test_score_calculation(self):
        self.game.attempts = 3
        self.game.matched_pairs = 2
        self.game.start_time = 10
        self.game.end_time = 20

        # 1500 - 10 seconds - 1 mismatch * 15
        self.assertEqual(self.game.score(), 1475)

    def test_match_and_mismatch_points(self):
        with patch("game.time.monotonic", return_value=100):
            self.game.select_card(0)
            self.game.select_card(2)  # mismatch
            self.assertEqual(self.game.score(), 1485)
            self.game.hide_mismatched_cards()

            self.game.select_card(0)
            self.game.select_card(1)  # match keeps the score
            self.assertEqual(self.game.score(), 1485)

    def test_score_is_never_negative(self):
        self.game.attempts = 100
        self.game.start_time = 0
        self.game.end_time = 999

        self.assertEqual(self.game.score(), 0)

    def test_timer_starts_and_stops(self):

        # Timer starts when the first card is selected.
        with patch("game.time.monotonic", return_value=100):
            self.game.select_card(0)

        # Match all remaining cards at time 130.
        with patch("game.time.monotonic", return_value=130):
            for position in range(1, 12):
                self.game.select_card(position)

        # Timer should stop at 130.
        with patch("game.time.monotonic", return_value=500):
            self.assertEqual(self.game.elapsed_time(), 30)

    def test_ignored_click_does_not_start_timer(self):
        self.game.select_card(-1)

        self.assertIsNone(self.game.start_time)


class TestBoard(unittest.TestCase):
    """Tests the real Board."""

    def test_every_value_appears_twice(self):
        for rows, cols in [(3, 4), (4, 4), (4, 6)]:

            with self.subTest(rows=rows, cols=cols):
                board = Board(rows, cols)

                counts = Counter(
                    card.value for card in board.cards
                )

                self.assertEqual(len(board.cards), rows * cols)
                self.assertTrue(
                    all(count == 2 for count in counts.values())
                )

    def test_odd_size_is_rejected(self):
        with self.assertRaises(ValueError):
            Board(3, 3)

class TestValidateName(unittest.TestCase):

    def test_spaces_are_trimmed(self):
        self.assertEqual(validate_name("  Raghda  "), "Raghda")

    def test_allowed_names(self):
        for name in ["Player 1", "Ali_2", "Mona-S", "رغدة"]:
            with self.subTest(name=name):
                self.assertEqual(validate_name(name), name)

    def test_blank_name_is_rejected(self):
        for name in ["", "   "]:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    validate_name(name)

    def test_length_limit(self):
        self.assertEqual(validate_name("a" * 20), "a" * 20)
        with self.assertRaises(ValueError):
            validate_name("a" * 21)

    def test_symbols_are_rejected(self):
        for name in ["Ali!", "<admin>", "a@b"]:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    validate_name(name)
if __name__ == "__main__":
    unittest.main()
