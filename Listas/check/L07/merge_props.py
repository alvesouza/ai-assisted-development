"""L07 Question 10: example and property-based tests (Hypothesis) for merging two sorted lists,
run against a correct merge and against a plausible agent bug (duplicates across the inputs are lost).
Run with an interpreter that has hypothesis installed: python merge_props.py"""
from hypothesis import given, settings, strategies as st

sorted_lists = st.lists(st.integers(-1000, 1000)).map(sorted)


def merge(a: list[int], b: list[int]) -> list[int]:
    """Merge two ascending lists into one ascending list containing every element of both."""
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i]); i += 1
        else:
            out.append(b[j]); j += 1
    return out + a[i:] + b[j:]


def merge_buggy(a: list[int], b: list[int]) -> list[int]:
    """Plausible agent version: equal heads are emitted once, so duplicates across a and b are lost.
    It passes the duplicate-free examples below."""
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if a[i] < b[j]:
            out.append(a[i]); i += 1
        elif a[i] > b[j]:
            out.append(b[j]); j += 1
        else:
            out.append(a[i]); i += 1; j += 1
    return out + a[i:] + b[j:]


EXAMPLES = [(([1, 3, 5], [2, 4, 6]), [1, 2, 3, 4, 5, 6]),     # the examples an agent is typically shown
            (([1, 2], [3]), [1, 2, 3])]
EDGE = [(([], []), []), (([], [1]), [1]), (([2, 2], [2]), [2, 2, 2]), (([1], [-5, 7, 9]), [-5, 1, 7, 9])]


def properties(f):
    """Build the three properties for implementation f."""
    @settings(max_examples=300, derandomize=True, database=None)
    @given(sorted_lists, sorted_lists)
    def matches_reference(a, b):
        assert f(a, b) == sorted(a + b)          # one property implies the next two; kept for clearer failures

    @settings(max_examples=300, derandomize=True, database=None)
    @given(sorted_lists, sorted_lists)
    def keeps_length(a, b):
        assert len(f(a, b)) == len(a) + len(b)

    @settings(max_examples=300, derandomize=True, database=None)
    @given(sorted_lists, sorted_lists)
    def is_sorted(a, b):
        r = f(a, b)
        assert all(x <= y for x, y in zip(r, r[1:]))
    return matches_reference, keeps_length, is_sorted


if __name__ == "__main__":
    for (a, b), want in EXAMPLES + EDGE:
        assert merge(a, b) == want
    assert all(merge_buggy(a, b) == want for (a, b), want in EXAMPLES)          # the bug passes the examples
    assert merge_buggy([2, 2], [2]) == [2, 2]                                  # an edge example catches it
    for prop in properties(merge):
        prop()
    failures = []
    for prop in properties(merge_buggy):
        try:
            prop()
        except AssertionError as e:
            failures.append(prop.__name__)
            print(prop.__name__, "->", [n for n in getattr(e, "__notes__", []) if "Falsifying" in n or "a=" in n or "b=" in n])
    print("buggy merge fails properties:", failures)
    assert failures == ["matches_reference", "keeps_length"]                    # still sorted, just short
    print("merge_props: all assertions passed")
