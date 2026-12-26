
class Card:
    def __init__(self, value, image_path):
        self.value = value
        self.image_path = image_path
        self.is_revealed = False
        self.is_matched = False

    def reveal(self):
        self.is_revealed = True

    def hide(self):
        if not self.is_matched:
            self.is_revealed = False

    def match(self):
        self.is_matched = True
        self.is_revealed = True

    def reset(self):
        self.is_revealed = False
        self.is_matched = False
