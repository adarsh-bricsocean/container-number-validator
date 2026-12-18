# container-number-validator

Validate ISO 6346 shipping container numbers and decode ISO size/type
codes, from Python or the command line. No dependencies.

A container number has 11 characters: a 3-letter owner code, a category
identifier (`U` freight container, `J` detachable container-related
equipment, `Z` trailer/chassis), a 6-digit serial number, and a check
digit calculated from the first ten characters. This library parses those
parts, verifies the check digit (including the rule that a remainder of
10 is written as check digit `0`), and decodes common size/type codes
such as `22G1` (20 ft general purpose) and `45R1` (40 ft high-cube reefer).

## Features

- Parse a container number into owner code, category, serial number and
  check digit.
- Calculate and verify the ISO 6346 check digit (correct letter values —
  multiples of 11 skipped — and 2⁰…2⁹ weighting).
- Tolerant input: lower-case, spaces and hyphens are normalized.
- Decode common ISO size/type codes: `22G1`, `42G1`, `45G1`, `22R1`,
  `42R1`, `45R1`, `22U1`, `42U1`, `22P1`, `42P1`, and more.
- `container-check` CLI: validate one or many numbers, read from stdin,
  decode `--type` codes, optional `--json` output, exit code `0`/`1`.
- Zero runtime dependencies; Python 3.10+.

## Install

```bash
git clone <this-repository>
cd container-number-validator
pip install .
```

For development (includes pytest):

```bash
pip install -e '.[dev]'
python -m pytest
```

## CLI usage

Validate one or more numbers:

```console
$ container-check CSQU3054383 MSKU1234565 CSQU3054384
CSQU3054383: VALID (owner=CSQ, category=U (freight container), serial=305438, check digit=3)
MSKU1234565: VALID (owner=MSK, category=U (freight container), serial=123456, check digit=5)
CSQU3054384: INVALID (check digit mismatch: expected 3, got 4)
```

The exit code is `0` when everything is valid and `1` otherwise, so it
drops straight into shell scripts and CI checks.

Decode size/type codes:

```console
$ container-check --type 22G1 --type 45R1
22G1: 20 ft, 8 ft 6 in high, general purpose container
45R1: 40 ft high cube, 9 ft 6 in high, refrigerated (reefer) container
```

With no arguments, numbers are read from stdin, one per line:

```console
$ printf 'CSQU3054383\nFCIU1234560\n' | container-check
CSQU3054383: VALID (owner=CSQ, category=U (freight container), serial=305438, check digit=3)
FCIU1234560: VALID (owner=FCI, category=U (freight container), serial=123456, check digit=0)
```

Add `--json` for machine-readable output.

## Library usage

```python
from container_number_validator import (
    calculate_check_digit,
    decode_size_type,
    is_valid,
    parse_container_number,
    validate,
)

is_valid("CSQU3054383")                 # True
is_valid("CSQU3054384")                 # False (wrong check digit)

container = parse_container_number("CSQU3054383")
container.owner_code                    # 'CSQ'
container.category                      # 'U'
container.category_description          # 'freight container'
container.serial_number                 # '305438'
container.check_digit                   # 3

calculate_check_digit("CSQU305438")     # 3
calculate_check_digit("FCIU123456")     # 0 (remainder 10 -> 0)

result = validate("CSQU3054384")
result.valid                            # False
result.expected_check_digit             # 3
result.errors                           # ('check digit mismatch: expected 3, got 4',)

decode_size_type("45R1").description
# '40 ft high cube, 9 ft 6 in high, refrigerated (reefer) container'
```

See [`examples/example.py`](examples/example.py) for a runnable example:

```console
$ python examples/example.py
CSQU3054383: VALID
MSKU1234565: VALID
CSQU3054384: INVALID
  check digit mismatch: expected 3, got 4
not-a-container: INVALID
  invalid container number format: expected 3 letters, category U/J/Z, 6 digits and a check digit, got 'not-a-container'

Parsed: owner=CSQ category=U (freight container) serial=305438 check digit=3
is_valid('CSQU3054383') = True
calculate_check_digit('FCIU123456') = 0

22G1: 20 ft, 8 ft 6 in high, general purpose container
45G1: 40 ft high cube, 9 ft 6 in high, general purpose container
45R1: 40 ft high cube, 9 ft 6 in high, refrigerated (reefer) container
42U1: 40 ft, 8 ft 6 in high, open top container
```

## How the check digit works

Each letter has a value (A=10, B=12, C=13, …, Z=38 — multiples of 11 are
skipped), each digit keeps its face value, the first ten values are
multiplied by weights 1, 2, 4, …, 512, summed, and divided by 11. The
remainder is the check digit, except that a remainder of 10 is written
as `0`. Note that this means some serial numbers produce a check digit
that cannot distinguish every typo — a limitation of the standard
itself, not of this library.

Validation here checks format and check digit only. It does not verify
that an owner code is registered or that a container exists.

## Roadmap

- More size/type codes and subtype detail (door/opening variants).
- Optional owner-code lookup against a bundled reference list.
- Batch validation from CSV files in the CLI.

## Contributing

Issues and pull requests are welcome. Please add tests for any change
(`python -m pytest`) and keep the library dependency-free.

## Licence

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 Adarsh Tiwari.
