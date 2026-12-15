import pytest

from kanadojo.wordlist import WordListError, load_words


def write(path, text, encoding="utf-8"):
    path.write_text(text, encoding=encoding)
    return path


def test_reads_csv_with_byte_order_mark(tmp_path):
    path = write(tmp_path / "w.csv", "kana,english\nねこ,cat\n", "utf-8-sig")
    words, warnings = load_words([path])
    assert [w.kana for w in words] == ["ねこ"]
    assert warnings == []


def test_warns_about_skipped_rows(tmp_path):
    path = write(tmp_path / "w.csv", "kana,english\n猫,cat\nいぬ,\nねこ,cat\n\n")
    words, warnings = load_words([path])
    assert [w.kana for w in words] == ["ねこ"]
    assert len(warnings) == 2
    assert "w.csv:2:" in warnings[0] and "not kana" in warnings[0]
    assert "w.csv:3:" in warnings[1] and "no english" in warnings[1]


def test_romaji_column_overrides_generated_reading(tmp_path):
    path = write(
        tmp_path / "w.csv",
        "kana,english,romaji\nわたしは,I (topic),watashiwa\nねこ,cat,\n",
    )
    words, _ = load_words([path])
    assert [w.romaji for w in words] == ["watashiwa", "neko"]


def test_directory_loads_all_csv_files(tmp_path):
    write(tmp_path / "a.csv", "kana,english\nねこ,cat\n")
    write(tmp_path / "b.csv", "kana,english\nいぬ,dog\nねこ,cat\n")
    words, _ = load_words([tmp_path])
    assert [w.kana for w in words] == ["ねこ", "いぬ"]


def test_missing_header_is_an_error(tmp_path):
    path = write(tmp_path / "w.csv", "ねこ,cat\n")
    with pytest.raises(WordListError, match="header"):
        load_words([path])
