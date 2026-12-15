import pytest

from kanadojo.romaji import normalize, syllables, to_romaji


@pytest.mark.parametrize(
    ("kana", "expected"),
    [
        ("ねこ", "neko"),
        ("がっこう", "gakkou"),
        ("じてんしゃ", "jitensha"),
        ("ちょっと", "chotto"),
        ("マッチ", "matchi"),
        ("コーヒー", "koohii"),
        ("チェック", "chekku"),
        ("シェフ", "shefu"),
        ("ジェット", "jetto"),
        ("パーティー", "paatii"),
        ("フォーク", "fooku"),
        ("ウィンドウ", "windou"),
        ("きんえん", "kin'en"),
        ("ほんや", "hon'ya"),
    ],
)
def test_to_romaji(kana, expected):
    assert to_romaji(kana) == expected


def test_every_kana_character_converts():
    hiragana = [chr(c) for c in range(ord("ぁ"), ord("ゖ") + 1)]
    katakana = [chr(c) for c in range(ord("ァ"), ord("ヶ") + 1)]
    for char in hiragana + katakana + ["ー", "・"]:
        to_romaji(char)


def test_syllables_breakdown():
    assert syllables("チェック") == [("チェ", "che"), ("ッ", "k"), ("ク", "ku")]
    assert syllables("コーヒー") == [
        ("コ", "ko"),
        ("ー", "o"),
        ("ヒ", "hi"),
        ("ー", "i"),
    ]


@pytest.mark.parametrize(
    ("typed", "expected"),
    [
        ("kōhii", "koohii"),
        ("sya", "sha"),
        ("jya", "ja"),
        ("zi", "ji"),
        ("kinen", "kin'en"),
        ("macchi", "matchi"),
        ("  NEKO ", "neko"),
    ],
)
def test_normalize_accepts_alternative_spellings(typed, expected):
    assert normalize(typed) == normalize(expected)


def test_normalize_rejects_wrong_answer():
    assert normalize("nako") != normalize("neko")
