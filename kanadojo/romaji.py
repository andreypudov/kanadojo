"""Convert kana to Hepburn romaji and compare typed answers."""

from __future__ import annotations

BASE = {
    "あ": "a", "い": "i", "う": "u", "え": "e", "お": "o",
    "か": "ka", "き": "ki", "く": "ku", "け": "ke", "こ": "ko",
    "さ": "sa", "し": "shi", "す": "su", "せ": "se", "そ": "so",
    "た": "ta", "ち": "chi", "つ": "tsu", "て": "te", "と": "to",
    "な": "na", "に": "ni", "ぬ": "nu", "ね": "ne", "の": "no",
    "は": "ha", "ひ": "hi", "ふ": "fu", "へ": "he", "ほ": "ho",
    "ま": "ma", "み": "mi", "む": "mu", "め": "me", "も": "mo",
    "や": "ya", "ゆ": "yu", "よ": "yo",
    "ら": "ra", "り": "ri", "る": "ru", "れ": "re", "ろ": "ro",
    "わ": "wa", "ゐ": "i", "ゑ": "e", "を": "o", "ん": "n",
    "が": "ga", "ぎ": "gi", "ぐ": "gu", "げ": "ge", "ご": "go",
    "ざ": "za", "じ": "ji", "ず": "zu", "ぜ": "ze", "ぞ": "zo",
    "だ": "da", "ぢ": "ji", "づ": "zu", "で": "de", "ど": "do",
    "ば": "ba", "び": "bi", "ぶ": "bu", "べ": "be", "ぼ": "bo",
    "ぱ": "pa", "ぴ": "pi", "ぷ": "pu", "ぺ": "pe", "ぽ": "po",
    "ゔ": "vu",
    "ぁ": "a", "ぃ": "i", "ぅ": "u", "ぇ": "e", "ぉ": "o",
    "ゃ": "ya", "ゅ": "yu", "ょ": "yo", "ゎ": "wa", "ゕ": "ka", "ゖ": "ke",
}  # fmt: skip

SMALL_Y = {"ゃ": "a", "ゅ": "u", "ょ": "o"}
SMALL_VOWELS = {"ぁ": "a", "ぃ": "i", "ぅ": "u", "ぇ": "e", "ぉ": "o"}
# Stems for vowel kana combined with a small vowel: ウィ -> wi, イェ -> ye.
VOWEL_STEMS = {"う": "w", "い": "y"}
VOWELS = "aiueo"
# Kana after which ん is written n' to keep the reading unambiguous (kin'en).
APOSTROPHE_AFTER_N = "あいうえおやゆよ"

# Applied in order to both the typed answer and the expected reading, so
# Kunrei-shiki spellings, macrons and IME-style input are all accepted.
ALIASES = [
    ("ā", "aa"), ("ī", "ii"), ("ū", "uu"), ("ē", "ee"), ("ō", "ou"),
    ("'", ""), ("cch", "tch"), ("jy", "j"), ("oo", "ou"),
    ("tsu", "tu"), ("fu", "hu"),
    ("shi", "si"), ("sh", "sy"),
    ("chi", "ti"), ("ch", "ty"),
    ("ji", "zi"), ("j", "zy"),
]  # fmt: skip


def is_kana(text: str) -> bool:
    return bool(text) and all(
        "ぁ" <= c <= "ゖ" or "ァ" <= c <= "ヶ" or c in "ー・" for c in text
    )


def to_hiragana(text: str) -> str:
    return "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in text)


def syllables(kana: str) -> list[tuple[str, str]]:
    """Split kana into (kana, romaji) pieces: チェック -> チェ=che, ッ=k, ク=ku.

    ッ maps to the consonant it doubles and ー to the vowel it lengthens.
    """
    hira = to_hiragana(kana)
    pieces: list[tuple[str, str]] = []
    pending_sokuon: list[int] = []
    i = 0

    while i < len(hira):
        c = hira[i]
        nxt = hira[i + 1] if i + 1 < len(hira) else ""

        if c == "・":
            i += 1
            continue
        if c == "ー":
            prev = pieces[-1][1] if pieces else ""
            vowel = prev[-1] if prev and prev[-1] in VOWELS else ""
            pieces.append((kana[i], vowel))
            i += 1
            continue
        if c == "っ":
            pending_sokuon.append(len(pieces))
            pieces.append((kana[i], ""))
            i += 1
            continue

        romaji = BASE[c]
        step = 1
        if nxt in SMALL_Y and c not in SMALL_Y and romaji.endswith("i"):
            stem = romaji[:-1]
            glide = "" if stem in ("sh", "ch", "j") else "y"
            romaji = stem + glide + SMALL_Y[nxt]
            step = 2
        elif nxt in SMALL_VOWELS and c not in SMALL_VOWELS and c != "ん":
            stem = romaji[:-1] or VOWEL_STEMS.get(c, "")
            romaji = stem + SMALL_VOWELS[nxt]
            step = 2
        elif c == "ん" and nxt and nxt in APOSTROPHE_AFTER_N:
            romaji = "n'"

        for index in pending_sokuon:
            if romaji.startswith("ch"):
                double = "t"
            elif romaji[0] not in VOWELS:
                double = romaji[0]
            else:
                double = ""
            pieces[index] = (pieces[index][0], double)
        pending_sokuon.clear()

        pieces.append((kana[i : i + step], romaji))
        i += step

    return pieces


def to_romaji(kana: str) -> str:
    return "".join(romaji for _, romaji in syllables(kana))


def normalize(answer: str) -> str:
    text = answer.strip().lower().replace(" ", "")
    for old, new in ALIASES:
        text = text.replace(old, new)
    return text
