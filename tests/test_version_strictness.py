# =============================================================================
# URTC-UPDATER - Strict version strings and the edges of the header patterns
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
from __future__ import annotations

import pytest

from urtc_updater.version_parse import Version, parse_version

THREE = r"^v=(\d+)\.(\d+)\.(\d+)"
THREE_OR_FOUR = r"^v=(\d+)\.(\d+)\.(\d+)(?:\.(\d+))?"


@pytest.mark.parametrize(
    "bad",
    [
        "1_0.2.3",  # int() reads an underscore as a separator
        "1.2.-3",  # a sign is not a digit
        "+1.2.3",
        " 1.2.3",
        "1.2.3 ",
        "1.2.3\n",  # a final line break
        "\u0661.\u0662.\u0663",  # Arabic-Indic digits: int() reads them, a version does not have them
        "1.2.\uff13",  # a full-width digit
        "1..3",
        "1.2.3.",
        ".1.2.3",
        "1.2.3.4.",
        "1.2.0x3",
    ],
)
def test_from_string_takes_plain_ascii_digits_only(bad):
    with pytest.raises(ValueError):
        Version.from_string(bad)


def test_from_string_keeps_leading_zeros_as_numbers_and_the_four_part_flag():
    parsed = Version.from_string("00.01.002")
    assert (parsed.major, parsed.minor, parsed.patch, parsed.build) == (0, 1, 2, 0)
    assert str(parsed) == "0.1.2"
    assert Version.from_string("0.1.2.0").has_build is True
    assert Version.from_string("0.1.2").has_build is False


def test_the_message_of_a_refused_version_quotes_the_text():
    with pytest.raises(ValueError) as caught:
        Version.from_string("1_0.2.3")
    assert "'1_0.2.3'" in str(caught.value)


def test_the_order_does_not_look_at_the_printed_form():
    assert Version.from_string("0.10.0") > Version.from_string("0.9.9")
    assert Version.from_string("0.9.10") > Version.from_string("0.9.9")
    assert not Version.from_string("0.8.0") < Version.from_string("0.8.0.0")
    assert Version.from_string("0.8.0") <= Version.from_string("0.8.0.0")


def test_parse_version_returns_none_instead_of_raising():
    assert parse_version("", THREE) is None
    assert parse_version("v=1.2", THREE) is None
    assert parse_version("v=1.2.x", THREE) is None
    assert parse_version("nothing here", {"major": r"^a=(\d+)", "minor": r"^b=(\d+)", "patch": r"^c=(\d+)"}) is None


def test_a_pattern_with_fewer_than_three_groups_is_no_version():
    assert parse_version("v=1.2.3", r"^v=(\d+\.\d+\.\d+)") is None
    assert parse_version("v=1.2.3", r"^v=(\d+)\.(\d+)\.\d+") is None


def test_a_pattern_is_matched_line_by_line_and_the_first_match_wins():
    text = "x\nv=1.2.3\nv=9.9.9\n"
    assert str(parse_version(text, THREE)) == "1.2.3"
    assert parse_version("  v=1.2.3", THREE) is None  # anchored at the start of a line, not of the text
    assert str(parse_version("a\r\nv=1.2.3\r\n", THREE)) == "1.2.3"


def test_the_optional_fourth_group_is_read_only_when_it_took_part():
    assert str(parse_version("v=1.2.3", THREE_OR_FOUR)) == "1.2.3"
    assert str(parse_version("v=1.2.3.0", THREE_OR_FOUR)) == "1.2.3.0"
    assert str(parse_version("v=1.2.3.7", THREE_OR_FOUR)) == "1.2.3.7"
    assert str(parse_version("v=1.2.3.x", THREE_OR_FOUR)) == "1.2.3"


def test_a_dict_pattern_reads_each_field_from_its_own_line():
    fields = {
        "major": r"^M=(\d+)",
        "minor": r"^m=(\d+)",
        "patch": r"^p=(\d+)",
        "build": r"^b=(\d+)",
    }
    assert str(parse_version("p=3\nm=2\nM=1\n", fields)) == "1.2.3"
    assert str(parse_version("M=1\nm=2\np=3\nb=5\n", fields)) == "1.2.3.5"
    assert str(parse_version("M=1\nm=2\np=3\nb=x\n", fields, four_part=True)) == "1.2.3"
    assert parse_version("M=1\nm=2\n", fields) is None
    assert str(parse_version("M=1\nm=2\np=3\nb=0\n", fields, four_part=True)) == "1.2.3.0"


def test_a_huge_part_is_a_number_not_an_overflow():
    parsed = parse_version("v=1.2.123456789012345678901234567890", THREE)
    assert parsed is not None and parsed.patch == 123456789012345678901234567890
