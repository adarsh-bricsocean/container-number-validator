import pytest

from container_number_validator import decode_size_type


@pytest.mark.parametrize(
    "code,length,height,container_type",
    [
        ("22G1", "20 ft", "8 ft 6 in", "general purpose"),
        ("42G1", "40 ft", "8 ft 6 in", "general purpose"),
        ("45G1", "40 ft", "9 ft 6 in", "general purpose (high cube)"),
        ("22R1", "20 ft", "8 ft 6 in", "refrigerated (reefer)"),
        ("42R1", "40 ft", "8 ft 6 in", "refrigerated (reefer)"),
        ("45R1", "40 ft", "9 ft 6 in", "refrigerated (reefer, high cube)"),
        ("22U1", "20 ft", "8 ft 6 in", "open top"),
        ("42U1", "40 ft", "8 ft 6 in", "open top"),
        ("22P1", "20 ft", "8 ft 6 in", "flat rack"),
        ("42P1", "40 ft", "8 ft 6 in", "flat rack"),
    ],
)
def test_common_codes(code, length, height, container_type):
    decoded = decode_size_type(code)
    assert decoded.code == code
    assert decoded.length == length
    assert decoded.height == height
    assert decoded.container_type == container_type
    assert code in str(decoded)


def test_description_text():
    assert decode_size_type("22G1").description == (
        "20 ft, 8 ft 6 in high, general purpose container"
    )
    assert decode_size_type("45R1").description == (
        "40 ft high cube, 9 ft 6 in high, refrigerated (reefer) container"
    )


def test_lowercase_and_spaces_are_normalized():
    assert decode_size_type(" 45g1 ").code == "45G1"


def test_generic_code_decoded_from_parts():
    decoded = decode_size_type("22G0")
    assert decoded.length == "20 ft"
    assert decoded.container_type == "general purpose"


@pytest.mark.parametrize("code", ["", "22G", "22G11", "99X1", "2ZG1"])
def test_invalid_codes_raise(code):
    with pytest.raises(ValueError):
        decode_size_type(code)
