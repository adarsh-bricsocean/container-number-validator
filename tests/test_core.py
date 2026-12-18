import pytest

from container_number_validator import (
    calculate_check_digit,
    is_valid,
    parse_container_number,
    validate,
)
from container_number_validator.core import LETTER_VALUES


def test_letter_values_skip_multiples_of_eleven():
    assert LETTER_VALUES["A"] == 10
    assert LETTER_VALUES["B"] == 12  # 11 skipped
    assert LETTER_VALUES["K"] == 21
    assert LETTER_VALUES["L"] == 23  # 22 skipped
    assert LETTER_VALUES["V"] == 34  # 33 skipped
    assert LETTER_VALUES["Z"] == 38


def test_wikipedia_example_is_valid():
    # CSQU3054383 is the worked example in the ISO 6346 literature.
    assert is_valid("CSQU3054383")
    assert calculate_check_digit("CSQU305438") == 3


@pytest.mark.parametrize(
    "number",
    [
        "MSKU1234565",
        "TCLU1234568",
        "BEAU1234567",
        "HLXU1234561",
        "MSCU1234566",
        "TGHU1234567",
    ],
)
def test_known_valid_numbers(number):
    assert is_valid(number)


def test_remainder_ten_maps_to_check_digit_zero():
    # FCIU123456 sums to a remainder of 10, written as check digit 0.
    assert calculate_check_digit("FCIU123456") == 0
    assert is_valid("FCIU1234560")
    assert not is_valid("FCIU1234561")


def test_wrong_check_digit_is_invalid():
    assert not is_valid("CSQU3054384")
    result = validate("CSQU3054384")
    assert not result.valid
    assert result.expected_check_digit == 3
    assert "expected 3, got 4" in result.errors[0]


def test_parse_parts():
    container = parse_container_number("CSQU3054383")
    assert container.owner_code == "CSQ"
    assert container.category == "U"
    assert container.category_description == "freight container"
    assert container.serial_number == "305438"
    assert container.check_digit == 3
    assert container.has_valid_check_digit
    assert str(container) == "CSQU3054383"


@pytest.mark.parametrize(
    "category,description",
    [
        ("U", "freight container"),
        ("J", "detachable container-related equipment"),
        ("Z", "trailer or chassis"),
    ],
)
def test_categories(category, description):
    check = calculate_check_digit(f"ABC{category}123456")
    container = parse_container_number(f"ABC{category}123456{check}")
    assert container.category_description == description
    assert container.has_valid_check_digit


def test_normalization_spaces_hyphens_and_case():
    assert is_valid("csqu 305438 3")
    assert is_valid("CSQU-305438-3")
    assert str(parse_container_number(" csqu3054383 ")) == "CSQU3054383"


@pytest.mark.parametrize(
    "number",
    [
        "",
        "CSQU305438",       # too short: no check digit
        "CSQU30543833",     # too long
        "CSQ3054383",       # missing category
        "CSQA3054383",      # category must be U, J or Z
        "123U3054383",      # owner code must be letters
        "CSQU30543A3",      # serial must be digits
        "CSQU305438A",      # check digit must be a digit
    ],
)
def test_invalid_formats(number):
    assert not is_valid(number)
    with pytest.raises(ValueError):
        parse_container_number(number)


def test_calculate_check_digit_rejects_bad_input():
    with pytest.raises(ValueError):
        calculate_check_digit("CSQU30543")  # only 9 characters
    with pytest.raises(ValueError):
        calculate_check_digit("CSQA305438")  # bad category


def test_validate_reports_format_errors_without_raising():
    result = validate("not-a-container")
    assert not result.valid
    assert result.container is None
    assert result.expected_check_digit is None
    assert result.errors
