"""Allow ``python -m container_number_validator``."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
