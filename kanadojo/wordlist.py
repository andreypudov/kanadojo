"""Load word dictionaries from CSV files."""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path

from .romaji import TILDE, is_typeable

# A note in brackets, which is shown but not typed: （〜を）ください.
NOTE = re.compile(r"[（(][^）)]*[）)]")
# Separates alternative words, any of which is accepted: なん/なに.
ALTERNATIVES = re.compile(r"[/／]")
# Wave dashes that dictionaries use for 〜.
TILDES = str.maketrans({"～": TILDE, "~": TILDE})


@dataclass(frozen=True)
class Word:
    kana: str  # as written in the dictionary, and shown in the quiz
    english: str
    answers: tuple[str, ...]  # what to type, one per alternative


def parse_answers(kana: str) -> tuple[str, ...] | None:
    """Return the typeable words in a dictionary entry, or None if there is
    one with characters that cannot be typed.

    （〜を）おねがいします -> おねがいします, なん/なに -> なん, なに.
    """
    text = NOTE.sub("", kana.translate(TILDES))
    answers = tuple(part.strip() for part in ALTERNATIVES.split(text))
    if not all(is_typeable(answer) for answer in answers):
        return None
    return answers


class WordListError(Exception):
    pass


def find_csv_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_dir():
            found = sorted(path.glob("*.csv"))
            if not found:
                raise WordListError(f"{path}: no .csv files in directory")
            files.extend(found)
        elif path.exists():
            files.append(path)
        else:
            raise WordListError(f"{path}: file not found")
    return files


def load_words(paths: list[Path]) -> tuple[list[Word], list[str]]:
    """Return the words from all CSV files plus warnings for skipped rows."""
    words: list[Word] = []
    warnings: list[str] = []
    seen: set[tuple[str, str]] = set()

    for path in find_csv_files(paths):
        # utf-8-sig strips the byte-order mark that Excel and Numbers add.
        with path.open(encoding="utf-8-sig", newline="") as handle:
            try:
                rows = list(csv.reader(handle))
            except UnicodeDecodeError as error:
                raise WordListError(f"{path}: not UTF-8 text") from error

            # No header row: the first column is kana, the second english, and
            # any others are ignored.
            for line, row in enumerate(rows, start=1):
                kana = row[0].strip() if row else ""
                english = row[1].strip() if len(row) > 1 else ""
                where = f"{path}:{line}"

                if not kana and not english:
                    continue
                answers = parse_answers(kana)
                if answers is None:
                    warnings.append(f"{where}: skipped {kana!r} (not kana)")
                    continue
                if not english:
                    warnings.append(f"{where}: skipped {kana!r} (no english)")
                    continue
                if (kana, english) in seen:
                    continue

                seen.add((kana, english))
                words.append(Word(kana, english, answers))

    return words, warnings
