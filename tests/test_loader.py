import pytest

from app.loader import load_addresses


def test_load_txt_deduplicates_by_default(tmp_path):
    f = tmp_path / "addresses.txt"
    f.write_text(
        "1BoatSLRHtKNngkdXEeobR76b53LETtpyT\n"
        "\n"
        "1BoatSLRHtKNngkdXEeobR76b53LETtpyT\n"
        "1A1zP1eP5QGefi2DMPTfTL5SLmv7Divfna\n",
        encoding="utf-8",
    )
    result = load_addresses(str(f))
    assert result == [
        "1BoatSLRHtKNngkdXEeobR76b53LETtpyT",
        "1A1zP1eP5QGefi2DMPTfTL5SLmv7Divfna",
    ]


def test_load_txt_no_dedup(tmp_path):
    f = tmp_path / "addresses.txt"
    f.write_text("addr1\naddr1\n", encoding="utf-8")
    result = load_addresses(str(f), deduplicate=False)
    assert result == ["addr1", "addr1"]


def test_load_txt_skips_blank_lines(tmp_path):
    f = tmp_path / "addresses.txt"
    f.write_text("\n\naddr1\n\n", encoding="utf-8")
    result = load_addresses(str(f))
    assert result == ["addr1"]


def test_load_csv_with_column(tmp_path):
    f = tmp_path / "addresses.csv"
    f.write_text("btc_address,label\naddr1,foo\naddr2,bar\n", encoding="utf-8")
    result = load_addresses(str(f), column="btc_address")
    assert result == ["addr1", "addr2"]


def test_load_csv_missing_column_raises(tmp_path):
    f = tmp_path / "addresses.csv"
    f.write_text("btc_address,label\naddr1,foo\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Column"):
        load_addresses(str(f), column="wrong_col")


def test_load_csv_without_column_raises(tmp_path):
    f = tmp_path / "addresses.csv"
    f.write_text("btc_address\naddr1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="--column"):
        load_addresses(str(f))


def test_load_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        load_addresses("/nonexistent/path/addresses.txt")


def test_load_txt_preserves_order(tmp_path):
    f = tmp_path / "addresses.txt"
    f.write_text("c\nb\na\n", encoding="utf-8")
    result = load_addresses(str(f))
    assert result == ["c", "b", "a"]
