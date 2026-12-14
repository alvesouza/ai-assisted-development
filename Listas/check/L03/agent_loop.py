"""Deck class-03, worked example 1 (originally Question 9 of the previous list L03; today's L03 Q9
is Berryman & Ziegler Ch. 3, a chat API on a completion model): a minimal coding-agent loop with a
step budget, truncated tool output, a repeated-call guard and a permission gate. The model is any
callable, so the loop is tested with a scripted fake model (no API key needed). Not run by
L03-check.py. Run: python agent_loop.py"""
import subprocess, sys

MAX_OUT = 2000          # characters of tool output returned to the model


def run_bash(cmd: str, allow) -> str:
    """Run cmd if the permission gate `allow(cmd)` says yes; return exit code + tail of output."""
    if not allow(cmd):
        return "DENIED by policy. Propose a different command."
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
    out = r.stdout + r.stderr
    if len(out) > MAX_OUT:
        out = f"[truncated: showing last {MAX_OUT} of {len(out)} chars]\n" + out[-MAX_OUT:]
    return f"exit={r.returncode}\n{out}"


def agent(model, task: str, allow, max_steps: int = 10, max_repeats: int = 3):
    """Loop model -> tool calls -> results until the model stops calling tools or a budget trips.
    model(messages) returns {"text": str, "tool_calls": [{"id": str, "cmd": str}]}.
    Returns (status, final_text, messages)."""
    msgs = [{"role": "user", "content": task}]
    seen = {}
    for _ in range(max_steps):
        reply = model(msgs)
        msgs.append({"role": "assistant", "content": reply})
        if not reply["tool_calls"]:
            return "done", reply["text"], msgs
        results = []
        for call in reply["tool_calls"]:
            seen[call["cmd"]] = seen.get(call["cmd"], 0) + 1
            if seen[call["cmd"]] > max_repeats:
                return "stopped: same command repeated", call["cmd"], msgs
            results.append({"tool_use_id": call["id"], "content": run_bash(call["cmd"], allow)})
        msgs.append({"role": "user", "content": results})
    return "stopped: step budget exhausted", "", msgs


def scripted(replies):
    """Fake model that returns the given replies in order (the last one forever)."""
    it = iter(replies)
    last = {}
    def model(_msgs):
        nonlocal last
        last = next(it, last)
        return last
    return model


if __name__ == "__main__":
    py = f'"{sys.executable}"'
    allow = lambda cmd: not cmd.startswith(("rm ", "git push"))
    call = lambda i, c: {"text": "", "tool_calls": [{"id": f"t{i}", "cmd": c}]}

    # 1. normal run: one tool call, then a final answer
    st, text, msgs = agent(scripted([call(1, f'{py} -c "print(6*7)"'),
                                     {"text": "The answer is 42.", "tool_calls": []}]), "compute", allow)
    assert st == "done" and text == "The answer is 42."
    assert "exit=0\n42" in msgs[2]["content"][0]["content"]

    # 2. long output is truncated to MAX_OUT characters plus a marker
    st, _, msgs = agent(scripted([call(1, f'{py} -c "print(\'x\'*50000)"'),
                                  {"text": "ok", "tool_calls": []}]), "spam", allow)
    res = msgs[2]["content"][0]["content"]
    assert "[truncated: showing last 2000 of 50001 chars]" in res and len(res) < MAX_OUT + 100

    # 3. a confused model repeating a failing command is stopped by the repeat guard
    st, cmd, msgs = agent(scripted([call(i, f'{py} -c "import sys; sys.exit(1)"') for i in range(20)]), "fix", allow)
    assert st == "stopped: same command repeated" and len(msgs) == 1 + 2 * 3 + 1

    # 4. distinct commands forever hit the step budget
    st, _, _ = agent(scripted([call(i, f'{py} -c "print({i})"') for i in range(50)]), "loop", allow, max_steps=5)
    assert st == "stopped: step budget exhausted"

    # 5. denied commands never run; the model gets an actionable message
    st, _, msgs = agent(scripted([call(1, "rm -rf build"), {"text": "ok", "tool_calls": []}]), "clean", allow)
    assert msgs[2]["content"][0]["content"].startswith("DENIED by policy")
    print("agent_loop: all assertions passed")
