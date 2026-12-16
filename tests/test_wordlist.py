import pytest

from kanadojo.wordlist import WordListError, load_words


def write(path, text, encoding="utf-8"):
    path.write_text(text, encoding=encoding)
    return path


def test_reads_csv_with_byte_order_mark(tmp_path):
    path = write(tmp_path / "w.csv", "ねこ,cat\n", "utf-8-sig")
    words, warnings = load_words([path])
    assert [w.kana for w in words] == ["ねこ"]
    assert warnings == []


def test_warns_about_skipped_rows(tmp_path):
    path = write(tmp_path / "w.csv", "猫,cat\nいぬ,\nねこ,cat\n\n")
    words, warnings = load_words([path])
    assert [w.kana for w in words] == ["ねこ"]
    assert len(warnings) == 2
    assert "w.csv:1:" in warnings[0] and "not kana" in warnings[0]
    assert "w.csv:2:" in warnings[1] and "no english" in warnings[1]


def test_extra_columns_are_ignored(tmp_path):
    path = write(tmp_path / "w.csv", "ねこ,cat,pet\n")
    words, warnings = load_words([path])
    assert [(w.kana, w.english) for w in words] == [("ねこ", "cat")]
    assert warnings == []


def test_directory_loads_all_csv_files(tmp_path):
    write(tmp_path / "a.csv", "ねこ,cat\n")
    write(tmp_path / "b.csv", "いぬ,dog\nねこ,cat\n")
    words, _ = load_words([tmp_path])
    assert [w.kana for w in words] == ["ねこ", "いぬ"]


def test_row_without_english_column_is_skipped(tmp_path):
    path = write(tmp_path / "w.csv", "ねこ\nいぬ,dog\n")
    words, warnings = load_words([path])
    assert [w.kana for w in words] == ["いぬ"]
    assert len(warnings) == 1 and "w.csv:1:" in warnings[0]


def test_invalid_utf8_is_an_error(tmp_path):
    path = tmp_path / "w.csv"
    path.write_bytes("ねこ,cat\n".encode("shift_jis"))
    with pytest.raises(WordListError, match="UTF-8"):
        load_words([path])
