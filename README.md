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

## Scoring System

The scoring system evaluates the player's performance based on two factors: completion time and the number of incorrect matches (mismatches).

Each difficulty level has a different starting score:

| Difficulty | Number of Cards | Starting Score |
|---|---:|---:|
| Easy | 12 | 1,500 |
| Medium | 16 | 4,000 |
| Hard | 24 | 12,000 |

### Scoring Formula

```python
score = max(0, starting_score - elapsed_time - (15 * mismatches))
```

### How Is the Score Calculated?

- **Starting Score:** The player starts with a predefined score depending on the selected difficulty.
- **Timer Start:** The timer does not start when the game window opens. It starts automatically when the player makes their first valid card selection (first click). Time spent before the first click is not counted.
- **Time Penalty:** One point is deducted for every second elapsed from the first valid click until the final pair is matched.
- **Mismatch Penalty:** 15 points are deducted for every incorrect pair of cards (two cards with different values).
- **Successful Matches:** Correctly matching two cards does not directly increase or decrease the score. It simply avoids a mismatch penalty.
- **Minimum Score:** The final score can never drop below zero. If the calculated score is negative, it is set to zero.

### How Are Mismatches Calculated?

A mismatch occurs when the player selects two cards with different values.

The number of mismatches is calculated using:

```python
mismatches = attempts - matched_pairs
```

Where:
- `attempts`: Total number of pairs the player has selected.
- `matched_pairs`: Number of successfully matched pairs.

Each attempt consists of selecting two cards.

### Example: Easy Difficulty

Suppose a player:
- Completes the game in 60 seconds (counted from the first valid card selection).
- Makes 4 mismatches.
- Successfully matches all 6 pairs.

The calculation is:

```python
starting_score = 1500
elapsed_time = 60
attempts = 10
matched_pairs = 6

mismatches = attempts - matched_pairs
mismatches = 10 - 6 = 4

score = max(0, 1500 - 60 - (15 * 4))
score = 1380
```

**Final Score: 1,380 points**

### Scoring Strategy

The scoring system encourages players to balance speed and accuracy:

- Complete the game faster to reduce time penalties.
- Avoid incorrect matches to reduce mismatch penalties.
- Find the right balance between speed and accuracy.

Higher difficulty levels provide higher starting scores to reflect the increased number of cards and the greater challenge.

**The fewer mistakes and the less time a player takes, the higher their final score.**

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
