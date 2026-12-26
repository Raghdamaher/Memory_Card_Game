
import random
from pathlib import Path
from card import Card


class Board:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.size = rows * cols
        self.cards = []

        if self.size % 2 != 0:
            raise ValueError("Board size must be even.")

        self.images_dir = Path(__file__).parent / "images"

        self.create_cards()
        self.shuffle_cards()

    def create_cards(self):
        image_files = list(self.images_dir.glob("*.png"))

        num_pairs = self.size // 2

        if len(image_files) < num_pairs:
            raise ValueError("Not enough images for this difficulty.")
# Randomly select unique images based on the number of pairs needed.
        selected_images = random.sample(image_files, num_pairs)

        for image_path in selected_images:
            animal_name = image_path.stem

            self.cards.append(Card(animal_name, str(image_path)))
            self.cards.append(Card(animal_name, str(image_path)))

    def shuffle_cards(self):
        random.shuffle(self.cards)

    def get_card(self, position):
        if 0 <= position < len(self.cards):
            return self.cards[position]

        return None

    def is_valid_selection(self, position):
        if position < 0 or position >= len(self.cards):
            return False

        card = self.cards[position]

        if card.is_matched or card.is_revealed:
            return False

        return True

    def get_unmatched_cards(self):
        return [
            card for card in self.cards
            if not card.is_matched
        ]

    def is_complete(self):
        return all(card.is_matched for card in self.cards)
# Shuffle the cards to randomize their positions for a new game.
    def reset(self):
        for card in self.cards:
            card.reset()

        self.shuffle_cards()
