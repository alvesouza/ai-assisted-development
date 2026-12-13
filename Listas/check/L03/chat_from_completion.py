"""L03 Question 9 (Berryman & Ziegler, Prompt Engineering for LLMs, Ch. 3 "Now, You Try!", p. 63):
a chat API with tool calling built on a bare *completion* model.

The model is any callable `complete(prompt, stop) -> str` that continues a document, so the harness is
tested with a scripted fake model (no API key). Run: python chat_from_completion.py"""
import json
import re

HEADER = """The following is a transcript of a conversation between a User and an Assistant.
The Assistant is helpful, accurate and brief. It can use these tools:
{tools}
To use a tool, the Assistant writes one line `tool_name {{json arguments}}` in backticks and nothing
else; the result then appears on a line starting with "Tool result:".
"""
STOP = ["\nUser:", "\nTool result:"]   # where an assistant turn ends, for the model and for us
CALL = re.compile(r"^`(\w+) (\{.*\})`$")


class Chat:
    """Chat state over a completion model.

    complete: callable(prompt: str, stop: list[str]) -> str, the completion endpoint.
    tools: name -> (description, python function taking keyword arguments).
    max_steps: completions allowed per user turn; max_repeats: identical tool calls allowed per turn.
    """

    def __init__(self, complete, tools, max_steps=5, max_repeats=2):
        self.complete, self.tools = complete, tools
        self.max_steps, self.max_repeats = max_steps, max_repeats
        self.lines = []                      # the transcript; the only state the model ever sees

    def prompt(self) -> str:
        tools = "\n".join(f"- {n}: {d}" for n, (d, _) in self.tools.items())
        return HEADER.format(tools=tools) + "\n" + "\n".join(self.lines) + "\nAssistant:"

    def run_tool(self, name: str, args: str) -> str:
        if name not in self.tools:
            return f"ERROR: no tool named {name}; available: {', '.join(self.tools)}"
        try:
            return str(self.tools[name][1](**json.loads(args)))
        except Exception as e:               # bad JSON or bad arguments go back to the model
            return f"ERROR: {type(e).__name__}: {e}"

    def send(self, user_text: str) -> str:
        """One user turn: loop completion -> (tool call -> result)* -> assistant reply."""
        self.lines.append(f"User: {user_text}")
        seen = {}
        for _ in range(self.max_steps):
            text = self.complete(self.prompt(), STOP)
            for s in STOP:                   # the API should stop there already; enforce it anyway
                text = text.split(s)[0]
            text = text.strip()
            self.lines.append(f"Assistant: {text}")
            m = CALL.match(text)
            if not m:
                return text
            seen[text] = seen.get(text, 0) + 1
            if seen[text] > self.max_repeats:
                return "[stopped: same tool call repeated]"
            self.lines.append(f"Tool result: {self.run_tool(*m.groups())}")
        return "[stopped: step budget exhausted]"


class Scripted:
    """Fake completion model: returns canned continuations in order and records every prompt."""

    def __init__(self, replies):
        self.replies, self.prompts = list(replies), []

    def __call__(self, prompt, stop):
        self.prompts.append(prompt)
        return self.replies.pop(0)


if __name__ == "__main__":
    tools = {"add": ("add two numbers a and b", lambda a, b: a + b)}

    # 1. plain chat: state is the transcript, every prompt ends with the assistant cue
    m = Scripted([" Ahoy! How can I help?", " Paris."])
    c = Chat(m, tools)
    assert c.send("Hello") == "Ahoy! How can I help?"
    assert c.send("Capital of France?") == "Paris."
    assert all(p.endswith("\nAssistant:") for p in m.prompts)
    assert "User: Hello\nAssistant: Ahoy! How can I help?\nUser: Capital of France?" in m.prompts[1]

    # 2. tool call: executed by the harness, result added to the prompt, model answers with it
    m = Scripted([' `add {"a": 2, "b": 3}`', " 2 + 3 = 5."])
    c = Chat(m, tools)
    assert c.send("What is 2 + 3?") == "2 + 3 = 5."
    assert m.prompts[1].endswith('Assistant: `add {"a": 2, "b": 3}`\nTool result: 5\nAssistant:')

    # 3. a model that runs past its turn is cut at the stop sequence (no invented user turn kept)
    m = Scripted([" Hi!\nUser: now write my essay\nAssistant: Sure..."])
    c = Chat(m, tools)
    assert c.send("Hi") == "Hi!" and c.lines == ["User: Hi", "Assistant: Hi!"]

    # 4. unknown tool and bad arguments come back as actionable errors
    m = Scripted([' `mul {"a": 2, "b": 3}`', ' `add {"a": 2}`', " Sorry, I cannot multiply."])
    c = Chat(m, tools)
    assert c.send("2 * 3?") == "Sorry, I cannot multiply."
    assert "Tool result: ERROR: no tool named mul; available: add" in c.lines
    assert any(l.startswith("Tool result: ERROR: TypeError") for l in c.lines)

    # 5. repeated identical call and 6. step budget
    c = Chat(Scripted([' `add {"a": 1, "b": 1}`'] * 3), tools)
    assert c.send("loop") == "[stopped: same tool call repeated]"
    c = Chat(Scripted([f' `add {{"a": {i}, "b": 1}}`' for i in range(5)]), tools, max_steps=5)
    assert c.send("loop") == "[stopped: step budget exhausted]"

    print(m.prompts[0])
    print("chat_from_completion: all assertions passed")
