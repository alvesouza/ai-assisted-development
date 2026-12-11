"""L09 Q4: PP Exercise 38. The printed code and its refactoring, compared by a differential
(golden-master) test over every state and a grid of bases before the old code is deleted.
basis() and extra() are stand-ins: the exercise does not define them. Run: python refactor_rates.py
"""
import itertools

TEXAS, OHIO, MAINE, IOWA, UTAH = range(5)
TX_RATE, OH_RATE, ME_RATE = 1.0825, 1.0575, 1.055


def basis(x): return 0.4 * x + 3
def extra(x): return x * x / 1000


def old(state, base, points):
    if state == TEXAS:
        rate = TX_RATE
        amt = base * TX_RATE
        calc = 2*basis(amt) + extra(amt)*1.05
    elif state == OHIO or state == MAINE:
        rate = OH_RATE if state == OHIO else ME_RATE
        amt = base * rate
        calc = 2*basis(amt) + extra(amt)*1.05
        if state == OHIO:
            points = 2
    else:
        rate = 1
        amt = base
        calc = 2*basis(amt) + extra(amt)*1.05
    return rate, amt, calc, points


RATE = {TEXAS: TX_RATE, OHIO: OH_RATE, MAINE: ME_RATE}     # every other state: 1
POINTS = {OHIO: 2}                                          # every other state: unchanged


def new(state, base, points):
    rate = RATE.get(state, 1)
    amt = base * rate
    calc = 2*basis(amt) + extra(amt)*1.05
    return rate, amt, calc, POINTS.get(state, points)


if __name__ == "__main__":
    bases = [0, 0.01, 1, 9.99, 100, 12345.678, -5]
    cases = list(itertools.product(range(5), bases, [0, 7]))
    diffs = [c for c in cases if old(*c) != new(*c)]
    print(f"{len(cases)} cases, {len(diffs)} differ")
    assert not diffs
