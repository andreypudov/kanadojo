"""Convert typed romaji to kana the way a Japanese IME does.

Answers are checked by converting the keystrokes to kana and comparing with
the word, as the macOS and Windows Japanese input methods would. Any spelling
the IME accepts works (si/shi, tu/tsu, zya/jya/ja, xtu, thi), and readings
that the IME would turn into other kana (koohii for コーヒー) do not.
"""

from __future__ import annotations

VOWELS = "aiueo"
# Consonants that type っ when doubled (kk -> っk). Not n: nn types ん.
DOUBLING = "bcdfghjklmpqrstvwxyz"

# Five kana per prefix, for the vowels a, i, u, e, o.
ROWS = {
    "": "あ い う え お",
    "k": "か き く け こ",
    "s": "さ し す せ そ",
    "t": "た ち つ て と",
    "n": "な に ぬ ね の",
    "h": "は ひ ふ へ ほ",
    "m": "ま み む め も",
    "y": "や い ゆ いぇ よ",
    "r": "ら り る れ ろ",
    "w": "わ うぃ う うぇ を",
    "g": "が ぎ ぐ げ ご",
    "z": "ざ じ ず ぜ ぞ",
    "d": "だ ぢ づ で ど",
    "b": "ば び ぶ べ ぼ",
    "p": "ぱ ぴ ぷ ぺ ぽ",
    "c": "か し く せ こ",
    "q": "くぁ くぃ く くぇ くぉ",
    "f": "ふぁ ふぃ ふ ふぇ ふぉ",
    "v": "ゔぁ ゔぃ ゔ ゔぇ ゔぉ",
    "x": "ぁ ぃ ぅ ぇ ぉ",
    "l": "ぁ ぃ ぅ ぇ ぉ",
    "sh": "しゃ し しゅ しぇ しょ",
    "ch": "ちゃ ち ちゅ ちぇ ちょ",
    "j": "じゃ じ じゅ じぇ じょ",
    "ts": "つぁ つぃ つ つぇ つぉ",
    "th": "てゃ てぃ てゅ てぇ てょ",
    "dh": "でゃ でぃ でゅ でぇ でょ",
    "tw": "とぁ とぃ とぅ とぇ とぉ",
    "dw": "どぁ どぃ どぅ どぇ どぉ",
    "wh": "うぁ うぃ う うぇ うぉ",
}
# Kana before a small ゃ ゅ ょ when typing <prefix>y<vowel>: kya -> きゃ.
YOON_STEMS = {
    "k": "き", "s": "し", "t": "ち", "n": "に", "h": "ひ", "m": "み",
    "r": "り", "g": "ぎ", "z": "じ", "d": "ぢ", "b": "び", "p": "ぴ",
    "j": "じ", "c": "ち", "f": "ふ", "v": "ゔ", "x": "", "l": "",
}  # fmt: skip
SMALL_Y = dict(zip(VOWELS, "ゃぃゅぇょ"))
EXTRA = {
    "wyi": "ゐ", "wye": "ゑ", "xn": "ん",
    "xtu": "っ", "ltu": "っ", "xtsu": "っ", "ltsu": "っ",
    "xwa": "ゎ", "lwa": "ゎ", "xka": "ゕ", "lka": "ゕ", "xke": "ゖ", "lke": "ゖ",
    "-": "ー", "/": "・",
}  # fmt: skip


def _build_table() -> dict[str, str]:
    table = {}
    for prefix, kana in ROWS.items():
        for vowel, piece in zip(VOWELS, kana.split()):
            table[prefix + vowel] = piece
    for prefix, stem in YOON_STEMS.items():
        for vowel, small in SMALL_Y.items():
            table.setdefault(prefix + "y" + vowel, stem + small)
    table.update(EXTRA)
    return table


TABLE = _build_table()
MAX_KEY = max(map(len, TABLE))

# Spellings shown to the user, where several keystroke sequences type the
# same kana. Every other kana uses the first spelling found in TABLE.
PREFERRED = [
    "shi", "chi", "tsu", "fu", "ji",
    "sha", "shu", "she", "sho", "cha", "chu", "che", "cho",
    "ja", "ju", "je", "jo", "wo", "di", "du", "xtu",
]  # fmt: skip
SPELLING = {TABLE[keys]: keys for keys in PREFERRED}
for _keys, _kana in TABLE.items():
    SPELLING.setdefault(_kana, _keys)


def is_kana(text: str) -> bool:
    return bool(text) and all(
        "ぁ" <= c <= "ゖ" or "ァ" <= c <= "ヶ" or c in "ー・" for c in text
    )


def to_hiragana(text: str) -> str:
    return "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in text)


def to_kana(romaji: str) -> str:
    """Convert keystrokes to hiragana, left to right like an IME.

    nn and n' type ん, as does n before a consonant or at the end, so
    konnichiha types こんいちは and こんにちは needs konnnichiha.
    Letters that do not form kana are kept, so the result will not match.
    """
    out: list[str] = []
    i = 0
    while i < len(romaji):
        c = romaji[i]
        nxt = romaji[i + 1 : i + 2]
        if c == "n":
            if nxt in ("n", "'"):
                out.append("ん")
                i += 2
                continue
            if not nxt or nxt not in VOWELS + "y":
                out.append("ん")
                i += 1
                continue
        elif c in DOUBLING and nxt == c:
            out.append("っ")
            i += 1
            continue

        for size in range(MAX_KEY, 0, -1):
            kana = TABLE.get(romaji[i : i + size])
            if kana:
                out.append(kana)
                i += size
                break
        else:
            out.append(c)
            i += 1
    return "".join(out)


def matches(answer: str, kana: str) -> bool:
    """Return True if typing answer into an IME produces kana."""
    typed = answer.strip().lower().replace(" ", "")
    target = to_hiragana(kana)
    return to_kana(typed) == target


def keystrokes(kana: str) -> list[tuple[str, str]]:
    """Split kana into (kana, keys) pieces: チェック -> チェ=che, ッ=k, ク=ku.

    ッ maps to the consonant it doubles, or xtu where nothing can be doubled.
    ん maps to nn where a single n would join the next syllable.
    """
    hira = to_hiragana(kana)
    pieces: list[list[str]] = []
    i = 0
    while i < len(hira):
        for size in (2, 1):
            chunk = hira[i : i + size]
            if len(chunk) == size and chunk in SPELLING:
                pieces.append([kana[i : i + size], SPELLING[chunk]])
                i += size
                break
        else:
            raise ValueError(f"not kana: {kana[i]!r}")

    following = ""
    for piece in reversed(pieces):
        char = to_hiragana(piece[0])
        if char == "っ":
            first = following[:1]
            piece[1] = first if first and first in DOUBLING else "xtu"
        elif char == "ん":
            first = following[:1]
            piece[1] = "nn" if first and first in VOWELS + "yn" else "n"
        following = piece[1]
    return [(piece, keys) for piece, keys in pieces]


def typing(kana: str) -> str:
    """Return one keystroke sequence that types kana: コーヒー -> ko-hi-."""
    return "".join(keys for _, keys in keystrokes(kana))
