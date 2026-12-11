"""L12 Question 10: validate a model's structured answer with the standard library only.

Run: python Listas/check/L12/structured_output.py  (asserts the outcome of every sample output).
"""
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Answer:
    answer: str
    citations: list[str]
    confidence: float


def parse(raw: str, allowed_sources: set[str]) -> Answer:
    """Parse and validate one model output.

    raw: the text the model returned; allowed_sources: ids of the chunks retrieved for this request.
    Raises ValueError (json.JSONDecodeError is a subclass) on any violation. Unknown extra fields are
    ignored on purpose, so this reader stays forward compatible with a later schema version.
    """
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("top level must be a JSON object")
    for key in ("answer", "citations", "confidence"):
        if key not in data:
            raise ValueError(f"missing field: {key}")
    text, cites, conf = data["answer"], data["citations"], data["confidence"]
    if not isinstance(text, str) or not text.strip():
        raise ValueError("answer must be a non-empty string")
    if not isinstance(cites, list) or not cites or not all(isinstance(c, str) for c in cites):
        raise ValueError("citations must be a non-empty list of strings")
    # bool is a subclass of int in Python: reject it explicitly
    if isinstance(conf, bool) or not isinstance(conf, (int, float)) or not 0 <= conf <= 1:
        raise ValueError("confidence must be a number in [0, 1]")
    unknown = set(cites) - allowed_sources
    if unknown:
        raise ValueError(f"cited passages that were not retrieved: {sorted(unknown)}")
    return Answer(text, cites, float(conf))


RETRIEVED = {"docs/auth.md#L40", "docs/errors.md#L12"}
SAMPLES = {
    "R1": '{"answer": "Refresh the token.", "citations": ["docs/auth.md#L40"], "confidence": 0.8}',
    "R2": '```json\n{"answer": "Refresh the token.", "citations": ["docs/auth.md#L40"], "confidence": 0.8}\n```',
    "R3": '{"answer": "Refresh the token.", "citations": ["docs/auth.md#L40"], "confidence": "0.8"}',
    "R4": '{"answer": "Refresh the token.", "citations": ["docs/auth.md#L40"], "confidence": true}',
    "R5": '{"answer": "Refresh the token.", "citations": ["docs/billing.md#L3"], "confidence": 0.8}',
    "R6": '{"answer": "Refresh the token.", "citations": ["docs/errors.md#L12"], "confidence": 1, "follow_up": ["Rotate the key?"]}',
    "R7": '{"answer": "Refresh the token.", "citations": [], "confidence": 0.8}',
}
EXPECTED = {"R1": True, "R2": False, "R3": False, "R4": False, "R5": False, "R6": True, "R7": False}

if __name__ == "__main__":
    for name, raw in SAMPLES.items():
        try:
            a = parse(raw, RETRIEVED)
            ok, msg = True, f"accepted {a}"
        except ValueError as e:
            ok, msg = False, f"rejected: {type(e).__name__}: {str(e).splitlines()[0]}"
        print(name, msg)
        assert ok == EXPECTED[name], name
    print("structured_output: all 7 outcomes as expected")
