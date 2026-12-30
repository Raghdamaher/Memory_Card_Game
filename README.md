# Memory Matching Game

A card-matching game written in Python. Flip two cards at a time, find all the pairs, and finish quickly with as few mistakes as possible to earn a high score.

## Features

- **Pair matching:** matched cards stay matched. Mismatched cards are hidden again before the next turn.
- **Flexible board sizes:** supports boards with an even number of cards, such as 3×4, 4×4 and 4×6.
- **Protected input:** clicks on revealed cards, matched cards, invalid positions or a third card are ignored.
- **Attempt counter and timer:** the timer starts with the first valid card and stops when the last pair is found.
- **Scoring:** see [Scoring](#scoring).
- **Restart:** resets the cards, attempts, matched pairs and timer.
- **Player names:** validated before use (see [Player names](#player-names)).
- **Leaderboard:** completed games are saved to a JSON file and ranked separately for each difficulty.

## Installation

### Requirements

- Python 3.8 or later

The leaderboard and the tests use only the Python standard library.

### Setup

1. Clone or download the project.
2. Open a terminal in the project folder.

## Running the application

```bash
python main.py
```

On some systems, use `python3` instead of `python`.

## How to play

1. Select a card to reveal it.
2. Select a second card.
3. If the two cards match, they are marked as matched. If not, they are hidden again.
4. Continue until every pair is found.

## Scoring

```
score = 1500 - elapsed seconds - (15 × mismatches)
```

The score never drops below 0. Matching a pair does not reduce it.

For example, finishing in 60 seconds with 4 mismatches gives 1500 - 60 - 60 = **1380**.

## Player names

- 1 to 20 characters
- Letters (including non-Latin letters such as Arabic), numbers, spaces, `_` and `-`
- Leading and trailing spaces are removed
- Blank names and symbols such as `!`, `@`, `<` and `>` are rejected

## Leaderboard

Results are stored in `scores.json`, in the same folder as `leaderboard.py`. Each entry records the name, difficulty, attempts, time and score.

The leaderboard shows the top 10 results for a difficulty by default, ordered by:

1. Highest score
2. Fastest time
3. Fewest attempts

If the file is missing or cannot be read as JSON, the leaderboard is treated as empty. Incomplete or incorrectly typed entries are skipped.

## Project structure

```
.
├── main.py          # Application entry point
├── game.py          # Game logic: selection, matching, timer, score
├── board.py         # Board creation and card positions
├── card.py          # Card value, image and state
├── player.py        # Player name validation
├── leaderboard.py   # Saving, loading and ranking results
├── test_game.py     # Unit tests
└── scores.json      # Created when the first result is saved
```

## Running the tests

From the project folder:

```bash
python -m unittest -v
```

The tests cover:

- **Game logic:** selection rules, matching, restart, scoring and the timer. A fixed `FakeBoard` makes the card order predictable.
- **Board:** every value appears exactly twice, and odd-sized boards are rejected.
- **Name validation:** trimming, allowed characters, length limit and rejected input.
