"""Interactive quiz rounds."""

from __future__ import annotations

import random

from .romaji import normalize, syllables, to_romaji
from .wordlist import Word

HELP = "Type the reading in romaji.  ? = give up   q = quit"


class Quit(Exception):
    pass


def read_answer() -> str:
    while True:
        try:
            answer = input("> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            raise Quit from None
        if answer:
            return answer


def breakdown(kana: str) -> str:
    parts = []
    for piece, romaji in syllables(kana):
        if piece in "っッ":
            romaji = f"(double {romaji})" if romaji else "(pause)"
        elif piece == "ー":
            romaji = f"(long {romaji})"
        parts.append(f"{piece}={romaji}")
    return "  ".join(parts)


def ask_word(word: Word, position: str, show_english: bool) -> bool:
    """Return True if answered correctly, False if the user gave up."""
    header = f"[{position}]  {word.kana}"
    if show_english:
        header += f"   ({word.english})"
    print(header)

    # A romaji override (e.g. わたしは -> watashiwa) still accepts the literal
    # kana reading, since that is what is being practiced.
    accepted = {normalize(word.romaji), normalize(to_romaji(word.kana))}

    while True:
        answer = read_answer()
        if answer == "q":
            raise Quit
        if answer == "?":
            print(f"  -> {word.romaji}   {word.english}")
            print(f"     {breakdown(word.kana)}\n")
            return False
        if normalize(answer) in accepted:
            print(f"  Correct!  {word.romaji}   {word.english}\n")
            return True
        print("  Try again.")


def play_round(deck: list[Word], show_english: bool) -> tuple[int, list[Word], bool]:
    """Ask every word once. Return (answered, missed, quit)."""
    order = random.sample(deck, len(deck))
    missed: list[Word] = []
    answered = 0

    for number, word in enumerate(order, start=1):
        try:
            correct = ask_word(word, f"{number}/{len(order)}", show_english)
        except Quit:
            return answered, missed, True
        answered += 1
        if not correct:
            missed.append(word)

    return answered, missed, False


def print_summary(answered: int, missed: list[Word]) -> None:
    if not answered:
        return
    print(f"Score: {answered - len(missed)}/{answered}")
    if missed:
        print("Missed:")
        for word in missed:
            print(f"  {word.kana}   {word.romaji}   {word.english}")
    print()


def run(words: list[Word], show_english: bool = False) -> None:
    print(f"{HELP}\n")
    deck = words

    while True:
        answered, missed, quit_ = play_round(deck, show_english)
        print_summary(answered, missed)
        if quit_:
            return

        options = "Enter = new round"
        if missed:
            options += "   m = practice missed words"
        options += "   q = quit"
        try:
            choice = input(f"{options}\n> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if choice == "q":
            return
        deck = missed if choice == "m" and missed else words
        print()
