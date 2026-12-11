"""L14 Q10: compliance fitness function for the ADR "All LLM calls go through the gateway".
Fails if any Python file outside gateway/ imports a provider SDK. Usage: python gateway_fitness.py [repo_root]
With no argument it runs on an in-memory sample tree and asserts the expected violations."""
import ast
import pathlib
import sys

PROVIDER_SDKS = {"anthropic", "openai", "google.genai", "mistralai"}
ALLOWED_PREFIX = "gateway/"


def violations(files: dict[str, str]) -> list[str]:
    """files: {posix path: source}. Return 'path:line module' for each forbidden import."""
    out = []
    for path, src in files.items():
        if path.startswith(ALLOWED_PREFIX):
            continue
        for node in ast.walk(ast.parse(src)):
            names = ([a.name for a in node.names] if isinstance(node, ast.Import)
                     else [node.module or ""] if isinstance(node, ast.ImportFrom) else [])
            for n in names:
                if any(n == m or n.startswith(m + ".") for m in PROVIDER_SDKS):
                    out.append(f"{path}:{node.lineno} {n}")
    return out


SAMPLE = {
    "gateway/client.py": "import anthropic\n",
    "tickets/summarise.py": "from gateway.client import complete\n",
    "search/rerank.py": "import json\nfrom openai import OpenAI\n",
    "billing/notes.py": "import anthropic.types as t\n",
}

if __name__ == "__main__":
    if len(sys.argv) > 1:
        root = pathlib.Path(sys.argv[1])
        files = {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8") for p in root.rglob("*.py")}
    else:
        files = SAMPLE
    v = violations(files)
    print("\n".join(v) or "no violations")
    if len(sys.argv) == 1:
        assert v == ["search/rerank.py:2 openai", "billing/notes.py:1 anthropic.types"], v
    sys.exit(1 if v else 0)
