"""L04 Question 9: a task-shaped, token-efficient search tool over an issue tracker.
The data store is an in-memory fake (deterministic) so the tool logic is testable without a network.
Run: python issues_tool.py  (self-test, stdlib only)."""

STATES = ("open", "closed", "all")
MAX_LIMIT = 50

# Fake tracker: 120 issues, deterministic content.
ISSUES = [{"number": n, "title": f"{'Login fails' if n % 7 == 0 else 'Slow export'} on build {n}",
           "state": "closed" if n % 3 == 0 else "open",
           "labels": ["bug"] if n % 2 else ["perf"],
           "assignee": ("alice", "bob", None)[n % 3],
           "body": f"Steps to reproduce for issue {n}. " * 20,
           "id": f"6f1c2a9e-{n:04d}-4b7d-9e3a-0c5d2b1f{n:04d}"}
          for n in range(1, 121)]


def issues_search(query: str, state: str = "open", limit: int = 10, cursor: str | None = None,
                  response_format: str = "concise") -> str:
    """Search issues whose title contains `query` (case-insensitive).
    Use to find existing issues before filing a new one or to list work on a topic.
    state: "open" (default), "closed" or "all". limit: 1-50 results per page (default 10).
    cursor: pass the value given at the end of a previous page to get the next page.
    response_format: "concise" (one line per issue, default) or "detailed" (adds body excerpt and URL).
    Returns text; errors start with "Error:" and say how to fix the call."""
    if not query.strip():
        return "Error: query is empty. Pass words from the issue title, e.g. query=\"login\"."
    if state not in STATES:
        return f"Error: state must be one of {', '.join(STATES)}; got '{state}'."
    if not 1 <= limit <= MAX_LIMIT:
        return f"Error: limit must be 1-{MAX_LIMIT}; got {limit}. Use cursor to page instead of a larger limit."
    if response_format not in ("concise", "detailed"):
        return f"Error: response_format must be 'concise' or 'detailed'; got '{response_format}'."
    try:
        start = int(cursor) if cursor else 0
    except ValueError:
        return f"Error: cursor '{cursor}' is not valid. Use the cursor value printed at the end of a previous page."
    hits = [i for i in ISSUES if query.lower() in i["title"].lower() and state in ("all", i["state"])]
    if not hits:
        return f"No {state if state != 'all' else ''} issues match '{query}'. Try fewer words or state=\"all\".".replace("  ", " ")
    page = hits[start:start + limit]
    lines = []
    for i in page:
        line = (f"#{i['number']} [{i['state']}] {i['title']} (labels: {', '.join(i['labels'])}; "
                f"assignee: {i['assignee'] or 'none'})")
        if response_format == "detailed":
            line += f"\n    {i['body'][:200]}...\n    https://tracker.example/issues/{i['number']}"
        lines.append(line)
    end = start + len(page)
    footer = f"Showing {start + 1}-{end} of {len(hits)}."
    if end < len(hits):
        footer += f" More results: call again with cursor=\"{end}\"."
    return "\n".join(lines + [footer])


if __name__ == "__main__":
    r = issues_search("login")
    assert r.splitlines()[0] == "#7 [open] Login fails on build 7 (labels: bug; assignee: bob)", r.splitlines()[0]
    assert r.endswith("Showing 1-10 of 12.  More results: call again with cursor=\"10\".".replace("  ", " "))
    r2 = issues_search("login", cursor="10")
    assert r2.endswith("Showing 11-12 of 12.") and len(r2.splitlines()) == 3
    assert issues_search("login", state="all").endswith("Showing 1-10 of 17. More results: call again with cursor=\"10\".")
    assert issues_search("login", limit=500).startswith("Error: limit must be 1-50; got 500.")
    assert issues_search("login", state="Open").startswith("Error: state must be one of open, closed, all; got 'Open'.")
    assert issues_search("   ").startswith("Error: query is empty.")
    assert issues_search("login", cursor="abc").startswith("Error: cursor 'abc' is not valid.")
    assert issues_search("kernel panic") == "No open issues match 'kernel panic'. Try fewer words or state=\"all\"."
    assert "6f1c2a9e" not in issues_search("export", limit=50)          # no opaque UUIDs in the output
    concise, detailed = issues_search("export", limit=5), issues_search("export", limit=5, response_format="detailed")
    print(f"concise {len(concise)} chars, detailed {len(detailed)} chars")
    assert len(detailed) > 3 * len(concise)
    print("issues_tool: all assertions passed")
