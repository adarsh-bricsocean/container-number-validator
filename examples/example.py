"""Example usage of container-number-validator.

Run with:  python examples/example.py
(after ``pip install -e .`` from the repository root)
"""

from container_number_validator import (
    calculate_check_digit,
    decode_size_type,
    is_valid,
    parse_container_number,
    validate,
)

numbers = ["CSQU3054383", "MSKU1234565", "CSQU3054384", "not-a-container"]

for number in numbers:
    result = validate(number)
    status = "VALID" if result.valid else "INVALID"
    print(f"{number}: {status}")
    if result.errors:
        print(f"  {result.errors[0]}")

container = parse_container_number("CSQU3054383")
print(
    f"\nParsed: owner={container.owner_code} "
    f"category={container.category} ({container.category_description}) "
    f"serial={container.serial_number} check digit={container.check_digit}"
)
print(f"is_valid('CSQU3054383') = {is_valid('CSQU3054383')}")
print(f"calculate_check_digit('FCIU123456') = {calculate_check_digit('FCIU123456')}")

print()
for code in ["22G1", "45G1", "45R1", "42U1"]:
    print(decode_size_type(code))
