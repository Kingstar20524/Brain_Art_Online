# ==============================================================
#  HANGMAN : words and rules
# ==============================================================
"""Hangman rules. The words and their hints come from words.txt."""

import random
from pathlib import Path

WORD_FILE = Path(__file__).resolve().parent.parent / "words.txt"
LIVES = 6


def clean(word):
    """Return a usable secret word, or None."""
    word = word.strip().lower()
    return word if 3 <= len(word) <= 15 and word.isascii() and word.isalpha() else None


def load_words(path=WORD_FILE):
    """Read (word, hint) pairs. Blank lines, comments and bad lines are skipped."""
    pairs = []
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        word, _, hint = line.partition(",")
        if not line.startswith("#") and clean(word):
            pairs.append((clean(word), hint.strip() or "no hint"))
    return pairs


def random_word():
    """The file is read every time, so new words work without a restart."""
    return random.choice(load_words())


def solved(word, guessed):
    return set(word) <= guessed
