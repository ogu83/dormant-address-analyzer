import pytest

from app.cli import build_parser


def test_address_mode():
    parser = build_parser()
    args = parser.parse_args(["--address", "1ABC", "--cutoff", "2016-03-31"])
    assert args.address == "1ABC"
    assert args.cutoff == "2016-03-31"


def test_file_mode():
    parser = build_parser()
    args = parser.parse_args(["--file", "addresses.txt", "--cutoff", "2016-03-31"])
    assert args.file == "addresses.txt"


def test_address_and_file_are_mutually_exclusive():
    parser = build_parser()
    with pytest.raises(SystemExit):
        parser.parse_args(["--address", "1ABC", "--file", "f.txt", "--cutoff", "2016-03-31"])


def test_cutoff_is_required():
    parser = build_parser()
    with pytest.raises(SystemExit):
        parser.parse_args(["--address", "1ABC"])


def test_one_of_address_or_file_is_required():
    parser = build_parser()
    with pytest.raises(SystemExit):
        parser.parse_args(["--cutoff", "2016-03-31"])


def test_optional_flags_default_false():
    parser = build_parser()
    args = parser.parse_args(["--address", "1ABC", "--cutoff", "2016-03-31"])
    assert args.verbose is False
    assert args.no_dedup is False


def test_json_and_output_flags():
    parser = build_parser()
    args = parser.parse_args([
        "--address", "1ABC", "--cutoff", "2016-03-31",
        "--json", "out.json", "--output", "out.csv",
    ])
    assert args.json == "out.json"
    assert args.output == "out.csv"
