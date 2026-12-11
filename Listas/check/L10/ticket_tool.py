"""L10 Question 8: a least-privilege replacement for a run_sql MCP tool.

The function is what you would register with `@mcp.tool()` (official `mcp` SDK, FastMCP);
the SDK is not needed to test the logic. Run: python ticket_tool.py
"""
import re
import sqlite3

TICKET_ID = re.compile(r"T-\d{1,8}")
PUBLIC_FIELDS = ("id", "title", "status")


def make_db() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE tickets (id TEXT PRIMARY KEY, title TEXT, status TEXT,"
               " owner TEXT, internal_notes TEXT, reporter_email TEXT)")
    db.executemany("INSERT INTO tickets VALUES (?, ?, ?, ?, ?, ?)", [
        ("T-1", "Login page 500", "open", "alice", "db password rotated", "x@example.com"),
        ("T-2", "Billing export slow", "closed", "bob", "customer is VIP", "y@example.com"),
    ])
    return db


def get_ticket(db: sqlite3.Connection, user: str, ticket_id: str) -> dict:
    """Return id, title and status of one ticket the calling user owns. Read-only.

    user: identity taken from the authenticated MCP session (OAuth token), never from the model.
    ticket_id: model-supplied argument; must look like T-123.
    Raises ValueError on a malformed id and LookupError when the ticket is missing or not the
    user's (same error for both, so the tool does not reveal which ids exist).
    """
    if not TICKET_ID.fullmatch(ticket_id):
        raise ValueError("ticket_id must look like T-123")
    row = db.execute(
        "SELECT id, title, status FROM tickets WHERE id = ? AND owner = ?", (ticket_id, user)
    ).fetchone()
    if row is None:
        raise LookupError("no such ticket")
    return dict(zip(PUBLIC_FIELDS, row))


if __name__ == "__main__":
    db = make_db()
    assert get_ticket(db, "alice", "T-1") == {"id": "T-1", "title": "Login page 500", "status": "open"}
    for bad in ("T-1; DROP TABLE tickets", "1", "T-123456789", "t-1"):
        try:
            get_ticket(db, "alice", bad)
            raise AssertionError(bad)
        except ValueError:
            pass
    try:                                    # object-level authorization: bob's ticket
        get_ticket(db, "alice", "T-2")
        raise AssertionError("alice read bob's ticket")
    except LookupError:
        pass
    assert db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 2   # nothing dropped
    print("ticket tool: 7 checks passed")
