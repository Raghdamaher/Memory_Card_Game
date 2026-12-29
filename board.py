import random
from pathlib import Path

from card import Card


class Board:
    def __init__(self, rows, cols, rng=None):
        self.rows = rows
        self.cols = cols
        self.size = rows * cols
        self.cards = []
        self.rng = rng or random.Random()

        if self.size % 2 != 0:
            raise ValueError("Board size must be even.")

        self.images_dir = Path(__file__).parent / "images"
        self.create_cards()
        self.shuffle_cards()

    def create_cards(self):
        # Sorted, so the same seed gives the same board on any computer.
        image_files = sorted(self.images_dir.glob("*.png"))
        num_pairs = self.size // 2

        if len(image_files) < num_pairs:
            raise ValueError("Not enough images for this difficulty.")

        for image_path in self.rng.sample(image_files, num_pairs):
            for _ in range(2):
                self.cards.append(Card(image_path.stem, str(image_path)))

    def shuffle_cards(self):
        self.rng.shuffle(self.cards)

    def get_card(self, position):
        if 0 <= position < len(self.cards):
            return self.cards[position]
        return None

    def is_valid_selection(self, position):
        card = self.get_card(position)
        return (card is not None
                and not card.is_matched
                and not card.is_revealed)

    def get_unmatched_cards(self):
        return [card for card in self.cards if not card.is_matched]

    def is_complete(self):
        return all(card.is_matched for card in self.cards)

    def reset(self):
        for card in self.cards:
            card.reset()
        self.shuffle_cards()