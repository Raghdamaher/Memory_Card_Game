import random
from pathlib import Path

from card import Card


class Board:
    def __init__(self, rows, cols,rng=None):
        self.rows = rows
        self.cols = cols
        self.size = rows * cols
        self.cards = []
        self.rng = rng or random.Random()

        self.images_dir = Path(__file__).parent / "images"
        self.create_cards()
        self.shuffle_cards()
    
    def create_cards(self):
        # Sorted, so the same seed gives the same board on any computer.

        image_files = list(self.images_dir.glob("*.png"))  
        if self.size % 2 != 0:
            raise ValueError("Board size must be even.")
        num_pairs = self.size // 2

        if len(image_files) < num_pairs:
            raise ValueError("Not enough images for this difficulty.")

        for image_path in self.rng.sample(image_files, num_pairs):
            for _ in range(2):
                self.cards.append(Card(image_path.stem, str(image_path)))
    def shuffle_cards(self):
        """Shuffle until no matching cards are side by side."""
        self.rng.shuffle(self.cards)
        while self.size > 2 and self.has_adjacent_pair():
            self.rng.shuffle(self.cards)

    def has_adjacent_pair(self):
        for i, card in enumerate(self.cards):
            if (i + 1) % self.cols != 0 and card.value == self.cards[i + 1].value:
                return True
            if i + self.cols < self.size and card.value == self.cards[i + self.cols].value:
                return True
        return False

    def get_card(self, position):
        if 0 <= position < len(self.cards):
            return self.cards[position]
        return None

    def is_valid_selection(self, position):
        card = self.get_card(position)
        return (card is not None # card can be None if the position is invalid, out of range, or the GUI passes an incorrect index.
                and not card.is_matched
                and not card.is_revealed)

    def is_complete(self):
        return all(card.is_matched for card in self.cards)

    def reset(self):
        for card in self.cards:
            card.reset()
        self.shuffle_cards()