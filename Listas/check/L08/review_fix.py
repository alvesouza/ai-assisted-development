"""L08 Q10: the agent's cancel_order (as in the statement) against the reviewed fix.

Each scenario from the review findings is run on both versions; the asserts record what was observed.
Run: python review_fix.py
"""
import sqlite3

REFUNDS = []


def refund(amount):
    REFUNDS.append(amount)


def make_db():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute("CREATE TABLE orders (id TEXT PRIMARY KEY, owner_id TEXT, status TEXT, total REAL)")
    db.executemany("INSERT INTO orders VALUES (?,?,?,?)",
                   [("A1", "alice", "paid", 40.0), ("B1", "bob", "paid", 25.0)])
    db.commit()
    return db


# ---- the agent's version (statement, lines 1-12) ----
def cancel_order_agent(db, user, order_id: str) -> dict:
    order = db.execute(
        f"SELECT id, owner_id, status, total FROM orders WHERE id = '{order_id}'").fetchone()
    if order is None:
        return {"ok": False}
    if order["status"] == "shipped":
        return {"ok": False, "reason": "already shipped"}
    db.execute("UPDATE orders SET status = 'cancelled' WHERE id = ?", (order_id,))
    refund(order["total"])
    db.commit()
    return {"ok": True}


# ---- the fix proposed in the model answer ----
def cancel_order(db, user, order_id: str) -> dict:
    with db:                                            # one transaction; rolls back on error
        cur = db.execute(
            "UPDATE orders SET status = 'cancelled' "
            "WHERE id = ? AND owner_id = ? AND status = 'paid'",
            (order_id, user))
        if cur.rowcount == 0:
            return {"ok": False, "reason": "not found or not cancellable"}
        total = db.execute("SELECT total FROM orders WHERE id = ?", (order_id,)).fetchone()["total"]
    refund(total)                                       # only after the state change is committed
    return {"ok": True}


if __name__ == "__main__":
    # F2: another user's order
    db = make_db(); REFUNDS.clear()
    assert cancel_order_agent(db, "mallory", "A1") == {"ok": True} and REFUNDS == [40.0]
    db = make_db(); REFUNDS.clear()
    assert cancel_order(db, "mallory", "A1")["ok"] is False and REFUNDS == []
    # F3: cancelling twice
    db = make_db(); REFUNDS.clear()
    cancel_order_agent(db, "alice", "A1"); cancel_order_agent(db, "alice", "A1")
    assert REFUNDS == [40.0, 40.0]
    db = make_db(); REFUNDS.clear()
    cancel_order(db, "alice", "A1"); r = cancel_order(db, "alice", "A1")
    assert REFUNDS == [40.0] and r["ok"] is False
    # F1: a quote in order_id changes the agent's SQL (raises here); the fix treats it as data
    db = make_db()
    try:
        cancel_order_agent(db, "alice", "A1'")
        raise AssertionError("expected a SQL syntax error")
    except sqlite3.OperationalError as e:
        print("agent version, quote in id ->", type(e).__name__, e)
    assert cancel_order(db, "alice", "A1'")["ok"] is False
    print("all scenarios observed as described")
