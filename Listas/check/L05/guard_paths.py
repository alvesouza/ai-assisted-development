#!/usr/bin/env python3
"""L05 Question 10: Claude Code PreToolUse hook that blocks writes to committed tests and generated files.
Contract: the hook gets the tool call as JSON on stdin; exit 2 blocks the call and stderr is shown to the
model; exit 0 lets it run. Wire it in .claude/settings.json under hooks.PreToolUse with matcher
"Edit|Write|Bash". Run `python guard_paths.py --selftest` to test it."""
import json, re, sys

PROTECTED = re.compile(r"(^|[\\/])(tests[\\/]|CLAUDE\.md$|AGENTS\.md$)")
WRITES_IN_BASH = re.compile(r"(>|\btee\b|\bsed\s+-i\b|\brm\b|\bmv\b|\bcp\b|\bgit\s+checkout\b)[^|;&]*"
                            r"(\btests[\\/]|CLAUDE\.md|AGENTS\.md)")


def decide(call: dict) -> tuple[int, str]:
    """Return (exit code, message) for one PreToolUse payload."""
    tool, inp = call.get("tool_name", ""), call.get("tool_input", {})
    if tool in ("Edit", "Write", "MultiEdit"):
        path = inp.get("file_path", "")
        if PROTECTED.search(path):
            what = "a committed test" if re.search(r"tests[\\/]", path) else "a generated file"
            return 2, (f"Blocked: {path} is {what}. Tests are the spec: change the implementation, not the "
                       "test. If the test itself is wrong, stop and explain why to the user. Generated files "
                       "(CLAUDE.md, AGENTS.md) come from rules/: edit the rule pack and run tools/sync_rules.py.")
    if tool == "Bash" and WRITES_IN_BASH.search(inp.get("command", "")):
        return 2, "Blocked: this command writes to tests/ or a generated file. Use the implementation files."
    return 0, ""


def main() -> int:
    code, msg = decide(json.load(sys.stdin))
    if msg:
        print(msg, file=sys.stderr)
    return code


def selftest() -> None:
    import subprocess
    cases = [({"tool_name": "Edit", "tool_input": {"file_path": "tests/test_billing.py"}}, 2),
             ({"tool_name": "Write", "tool_input": {"file_path": "C:\\repo\\tests\\conftest.py"}}, 2),
             ({"tool_name": "Edit", "tool_input": {"file_path": "CLAUDE.md"}}, 2),
             ({"tool_name": "Edit", "tool_input": {"file_path": "src/billing.py"}}, 0),
             ({"tool_name": "Edit", "tool_input": {"file_path": "src/contests/rank.py"}}, 0),
             ({"tool_name": "Bash", "tool_input": {"command": "pytest -q tests/"}}, 0),
             ({"tool_name": "Bash", "tool_input": {"command": "sed -i 's/42/41/' tests/test_billing.py"}}, 2),
             ({"tool_name": "Bash", "tool_input": {"command": "echo x > tests/data.txt"}}, 2),
             ({"tool_name": "Bash", "tool_input": {"command": "git checkout -- tests/"}}, 2),
             ({"tool_name": "Read", "tool_input": {"file_path": "tests/test_billing.py"}}, 0)]
    for payload, want in cases:
        r = subprocess.run([sys.executable, __file__], input=json.dumps(payload), capture_output=True, text=True)
        assert r.returncode == want, (payload, r.returncode, r.stderr)
        assert (r.stderr != "") == (want == 2)
    print(f"guard_paths: {len(cases)} payloads, all assertions passed")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        sys.exit(main())
