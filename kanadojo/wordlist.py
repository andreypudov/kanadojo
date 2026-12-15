"""Load word dictionaries from CSV files."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from .romaji import is_kana, to_romaji

REQUIRED_COLUMNS = ("kana", "english")


@dataclass(frozen=True)
class Word:
    kana: str
    english: str
    romaji: str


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
            reader = csv.DictReader(handle)
            try:
                columns = reader.fieldnames or []
                rows = list(reader)
            except UnicodeDecodeError as error:
                raise WordListError(f"{path}: not UTF-8 text") from error

            missing = [name for name in REQUIRED_COLUMNS if name not in columns]
            if missing:
                raise WordListError(
                    f"{path}: header must contain {','.join(REQUIRED_COLUMNS)}"
                    f" (found: {','.join(columns) or 'nothing'})"
                )

            for line, row in enumerate(rows, start=2):
                kana = (row.get("kana") or "").strip()
                english = (row.get("english") or "").strip()
                romaji = (row.get("romaji") or "").strip().lower()
                where = f"{path}:{line}"

                if not kana and not english:
                    continue
                if not is_kana(kana):
                    warnings.append(f"{where}: skipped {kana!r} (not kana only)")
                    continue
                if not english:
                    warnings.append(f"{where}: skipped {kana!r} (no english)")
                    continue
                if (kana, english) in seen:
                    continue

                seen.add((kana, english))
                words.append(Word(kana, english, romaji or to_romaji(kana)))

    return words, warnings
