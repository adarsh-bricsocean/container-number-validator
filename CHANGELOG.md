# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-19

### Added

- ISO 6346 container number parsing: owner code, category identifier
  (U/J/Z), serial number and check digit.
- Check-digit calculation and verification, including the
  remainder-10-to-0 rule.
- Decoding of common ISO size/type codes (22G1, 42G1, 45G1, 22R1, 42R1,
  45R1, 22U1, 42U1, 22P1, 42P1 and more).
- `container-check` command-line tool: validate one or many numbers,
  read numbers from stdin, decode `--type` codes, optional `--json` output.
