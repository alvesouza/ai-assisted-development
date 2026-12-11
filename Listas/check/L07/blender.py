"""L07 Questions 2 and 5 (Pragmatic Programmer Ex 17 and Ex 41): a blender with the Answer-17 contract
checked at run time, plus a test jig that reads a one-letter command language from stdin.
Commands: digit d -> set_speed(d); F fill; E empty; s print speed; f print full; whitespace ignored.
Exit status: 0 if every command honoured the contract, 1 on a contract violation, 2 on a bad directive.
Run: echo F1210E | python blender.py"""
import sys


class ContractError(Exception):
    """A pre- or postcondition or the class invariant does not hold."""


def require(cond: bool, what: str) -> None:
    # Explicit check instead of `assert`: `python -O` strips asserts, contracts must stay on.
    if not cond:
        raise ContractError(what)


class Blender:
    """Ten speeds (0 = off); never runs empty; speed changes one unit at a time."""

    def __init__(self) -> None:
        self._speed, self._full = 0, False
        self._invariant()

    def _invariant(self) -> None:
        require(0 <= self._speed < 10, f"invariant: speed {self._speed} out of 0..9")
        require(self._speed == 0 or self._full, "invariant: running while empty")

    def get_speed(self) -> int:
        return self._speed

    def is_full(self) -> bool:
        return self._full

    def set_speed(self, x: int) -> None:
        require(0 <= x < 10, f"pre set_speed: {x} out of 0..9")
        require(abs(self._speed - x) <= 1, f"pre set_speed: {self._speed}->{x} changes by more than one")
        require(x == 0 or self._full, "pre set_speed: cannot run empty")   # added to Answer 17's pre
        self._speed = x
        require(self._speed == x, "post set_speed")
        self._invariant()

    def fill(self) -> None:
        require(not self._full, "pre fill: already full")
        self._full = True
        require(self._full, "post fill")
        self._invariant()

    def empty(self) -> None:
        require(self._full, "pre empty: already empty")
        require(self._speed == 0, "pre empty: still running")              # added to Answer 17's pre
        self._full = False
        require(not self._full, "post empty")
        self._invariant()


def jig(script: str) -> int:
    """Drive a fresh Blender with `script`; return the exit status described in the module doc."""
    b = Blender()
    try:
        for c in script:
            if c.isspace():
                continue
            if c.isdigit():
                b.set_speed(int(c))
            elif c == "F":
                b.fill()
            elif c == "E":
                b.empty()
            elif c == "s":
                print("SPEED:", b.get_speed())
            elif c == "f":
                print("FULL", b.is_full())
            else:
                print(f"unknown test directive {c!r}", file=sys.stderr)
                return 2
    except ContractError as e:
        print("CONTRACT VIOLATION:", e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(jig(sys.stdin.read()))
