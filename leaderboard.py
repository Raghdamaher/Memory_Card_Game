import json
from pathlib import Path

DEFAULT_FILE = Path(__file__).parent / "scores.json"
FIELDS = {"name": str, "difficulty": str, "attempts": int,
          "time": int, "score": int}


class Leaderboard:
    """Saves completed games to JSON and ranks them."""

    def __init__(self, file_path=DEFAULT_FILE):
        self.file_path = Path(file_path)

    def load(self):
        """Return saved results, or [] if the file is missing or corrupted."""
        try:
            with open(self.file_path, encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, ValueError):
            return []

        if not isinstance(data, list):
            return []
        return [item for item in data if self._is_valid(item)]

    def add(self, name, difficulty, attempts, time, score):
        results = self.load()
        results.append({"name": name, "difficulty": difficulty,
                        "attempts": attempts, "time": time, "score": score})
        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(results, file, indent=4)

    def top(self, difficulty, limit=10):
        """Highest score first, then faster time, then fewer attempts."""
        results = [r for r in self.load() if r["difficulty"] == difficulty]
        results.sort(key=lambda r: (-r["score"], r["time"], r["attempts"]))
        return results[:limit]

    @staticmethod
    def _is_valid(item):
        return isinstance(item, dict) and all(
            isinstance(item.get(key), kind) for key, kind in FIELDS.items()
        )
    def reset(self):
        """Delete all saved results."""
        self.file_path.unlink(missing_ok=True)