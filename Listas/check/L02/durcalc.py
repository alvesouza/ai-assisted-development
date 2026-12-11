"""durcalc: reference implementation of the spec in L02 Question 6 (used by Question 7's tests).
Usage: python durcalc.py DURATION   e.g. 1h30m -> prints 5400 (seconds). Exit 0 ok, 2 invalid input."""
import re, sys

UNITS = {"h": 3600, "m": 60, "s": 1}
PATTERN = re.compile(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?")
MAX_SECONDS = 7 * 24 * 3600


def parse_duration(text: str) -> int:
    """Return the number of seconds in `text` (units h, m, s in that order, each at most once).
    Raises ValueError with a message that names the input and shows a valid example."""
    m = PATTERN.fullmatch(text)
    if not text or not m or not any(m.groups()):
        raise ValueError(f"invalid duration '{text}' (expected e.g. 1h30m, 45s)")
    total = sum(int(g) * u for g, u in zip(m.groups(), UNITS.values()) if g)
    if total > MAX_SECONDS:
        raise ValueError(f"duration '{text}' exceeds the maximum of 168h")
    return total


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: durcalc DURATION", file=sys.stderr)
        return 2
    try:
        print(parse_duration(argv[0]))
        return 0
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
