"""L03 Question 10: an exact-match edit tool, edit(path, old, new), with errors an agent can act on.
Run: python edit_tool.py  (self-test in a temporary directory)."""
import pathlib, tempfile


def edit(path: str, old: str, new: str) -> str:
    """Replace the single occurrence of `old` in file `path` by `new`.
    Returns "OK: ..." or "ERROR: ..." text for the model; never raises for expected misuse."""
    p = pathlib.Path(path)
    if not p.is_file():
        return f"ERROR: {path} does not exist. Use write() to create a file, or list the directory first."
    if old == new:
        return "ERROR: old and new are identical; nothing to change."
    text = p.read_text(encoding="utf-8")
    n = text.count(old)
    if n == 0:
        return (f"ERROR: old text not found in {path}. Read the file again (it may have changed) and copy "
                "the text exactly, including indentation.")
    if n > 1:
        lines = [i + 1 for i, l in enumerate(text.splitlines()) if old.splitlines()[0] in l]
        return (f"ERROR: old text occurs {n} times in {path} (lines {lines}). Include more surrounding "
                "lines so it is unique.")
    p.write_text(text.replace(old, new, 1), encoding="utf-8")
    line = text[: text.index(old)].count("\n") + 1
    return f"OK: replaced 1 occurrence at line {line} of {path}."


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d, "calc.py")
        f.write_text("def add(a, b):\n    return a - b\n\ndef sub(a, b):\n    return a - b\n", encoding="utf-8")
        assert edit(str(f), "    return a - b\n", "    return a + b\n").startswith("ERROR: old text occurs 2 times")
        assert f.read_text().count("a - b") == 2                       # nothing changed on error
        r = edit(str(f), "def add(a, b):\n    return a - b", "def add(a, b):\n    return a + b")
        assert r == f"OK: replaced 1 occurrence at line 1 of {f}."
        assert f.read_text().startswith("def add(a, b):\n    return a + b")
        assert edit(str(f), "return a * b", "x").startswith("ERROR: old text not found")
        assert edit(str(pathlib.Path(d, "nope.py")), "a", "b").startswith("ERROR: ")
        assert edit(str(f), "add", "add").startswith("ERROR: old and new are identical")
    print("edit_tool: all assertions passed")
