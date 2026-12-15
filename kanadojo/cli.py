"""Command-line interface."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    import readline  # noqa: F401  enables arrow keys and history in input()
except ImportError:
    pass

from .quiz import run
from .wordlist import WordListError, load_words

DEFAULT_DICTIONARIES = Path(__file__).resolve().parent.parent / "dictionaries"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="kanadojo",
        description="Practice reading kana words. Type each word as you would"
        " with a Japanese IME.",
    )
    parser.add_argument(
        "dictionaries", nargs="*", type=Path, metavar="CSV",
        help="dictionary files or directories (default: dictionaries/)",
    )  # fmt: skip
    parser.add_argument(
        "-e", "--english", action="store_true",
        help="show the English translation before answering",
    )  # fmt: skip
    args = parser.parse_args(argv)

    try:
        words, warnings = load_words(args.dictionaries or [DEFAULT_DICTIONARIES])
    except (WordListError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    if not words:
        print("error: no words to practice", file=sys.stderr)
        return 1

    run(words, show_english=args.english)
    return 0
