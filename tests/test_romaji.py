import itertools

import pytest

from kanadojo.romaji import keystrokes, matches, to_hiragana, to_kana, typing

ALL_KANA = (
    [chr(c) for c in range(ord("ぁ"), ord("ゖ") + 1)]
    + [chr(c) for c in range(ord("ァ"), ord("ヶ") + 1)]
    + ["ー", "・"]
)


@pytest.mark.parametrize(
    ("kana", "expected"),
    [
        ("ねこ", "neko"),
        ("がっこう", "gakkou"),
        ("じてんしゃ", "jitensha"),
        ("ちょっと", "chotto"),
        ("マッチ", "macchi"),
        ("コーヒー", "ko-hi-"),
        ("チェック", "chekku"),
        ("ジェット", "jetto"),
        ("パーティー", "pa-thi-"),
        ("ウィンドウ", "windou"),
        ("こんにちは", "konnnichiha"),
        ("きんえん", "kinnen"),
        ("ほんや", "honnya"),
        ("をかし", "wokashi"),
        ("はなぢ", "hanadi"),
        ("っあ", "xtua"),
        ("ホテル・ニューオータニ", "hoteru/nyu-o-tani"),
    ],
)
def test_typing(kana, expected):
    assert typing(kana) == expected


def test_typing_round_trips_every_kana_pair():
    for a, b in itertools.product(ALL_KANA, repeat=2):
        assert to_kana(typing(a + b)) == to_hiragana(a + b), a + b


def test_keystrokes_breakdown():
    assert keystrokes("チェック") == [("チェ", "che"), ("ッ", "k"), ("ク", "ku")]
    assert keystrokes("コーヒー") == [
        ("コ", "ko"),
        ("ー", "-"),
        ("ヒ", "hi"),
        ("ー", "-"),
    ]


@pytest.mark.parametrize(
    ("typed", "kana"),
    [
        ("ko-hi-", "コーヒー"),
        ("  KO-HI- ", "コーヒー"),
        ("sinbun", "しんぶん"),
        ("shinbunn", "しんぶん"),
        ("tukue", "つくえ"),
        ("zya", "じゃ"),
        ("jya", "じゃ"),
        ("ja", "じゃ"),
        ("matti", "マッチ"),
        ("maxtuti", "マッチ"),
        ("kin'en", "きんえん"),
        ("konnnitiha", "こんにちは"),
        ("thi-", "ティー"),
        ("dhisuku", "ディスク"),
        ("whisuki-", "ウィスキー"),
        ("fa", "ファ"),
        ("va", "ヴァ"),
        ("la", "ァ"),
        ("ltsu", "ッ"),
    ],
)
def test_accepts_ime_spellings(typed, kana):
    assert matches(typed, kana)


@pytest.mark.parametrize(
    ("typed", "kana"),
    [
        ("koohii", "コーヒー"),  # types こおひい
        ("kōhii", "コーヒー"),
        ("konnichiwa", "こんにちは"),  # types こんにちわ
        ("konnichiha", "こんにちは"),  # types こんいちは
        ("kinen", "きんえん"),  # types きねん
        ("honya", "ほんや"),  # types ほにゃ
        ("matchi", "マッチ"),  # tch does not type っち
        ("okashi", "をかし"),
        ("hanaji", "はなぢ"),
        ("touri", "とおり"),
        ("nako", "ねこ"),
        ("neko", "ねこねこ"),
    ],
)
def test_rejects_what_an_ime_would_not_type(typed, kana):
    assert not matches(typed, kana)


@pytest.mark.parametrize(
    ("typed", "word"),
    [
        ("tshatsu", "Tシャツ"),
        ("Tsyatu", "Tシャツ"),
        ("nensei", "〜ねんせい"),
        ("~nennsei", "〜ねんせい"),
        ("san", "〜さん"),
        ("~san", "〜さん"),
    ],
)
def test_accepts_latin_letters_and_optional_tilde(typed, word):
    assert matches(typed, word)


@pytest.mark.parametrize(
    ("typed", "word"),
    [
        ("shatsu", "Tシャツ"),  # the T must be typed
        ("teshatsu", "Tシャツ"),
        ("nesei", "〜ねんせい"),
        ("~~san", "〜さん"),
    ],
)
def test_rejects_wrong_latin_letters_and_tildes(typed, word):
    assert not matches(typed, word)


def test_typing_keeps_latin_letters_and_drops_tilde():
    assert typing("Tシャツ") == "tshatsu"
    assert typing("〜ねんせい") == "nensei"
    assert keystrokes("Tシャツ") == [("T", "t"), ("シャ", "sha"), ("ツ", "tsu")]
