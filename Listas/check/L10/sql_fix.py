"""L10 Question 7: string-built SQL (as an agent wrote it) versus a parameterized query.

Run: python sql_fix.py  -> asserts pass silently, prints a summary line.
"""
import sqlite3


def make_db() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, email TEXT, owner TEXT)")
    db.executemany("INSERT INTO customers (name, email, owner) VALUES (?, ?, ?)", [
        ("Ann Lee", "ann@example.com", "alice"),
        ("Sean O'Brien", "sean@example.com", "alice"),
        ("Raj Patel", "raj@example.com", "bob"),
    ])
    return db


# --- as generated: the user-controlled name is pasted into the SQL text ---------------------
def find_customers_generated(db, owner: str, name: str):
    sql = f"SELECT id, name, email FROM customers WHERE owner = '{owner}' AND name = '{name}'"
    return db.execute(sql).fetchall()


# --- fixed: placeholders; the driver sends name and owner as data, never as SQL --------------
def find_customers(db, owner: str, name: str):
    sql = "SELECT id, name, email FROM customers WHERE owner = ? AND name = ?"
    return db.execute(sql, (owner, name)).fetchall()


if __name__ == "__main__":
    db = make_db()
    # Ordinary input works in both versions.
    assert find_customers_generated(db, "alice", "Ann Lee") == [(1, "Ann Lee", "ann@example.com")]
    assert find_customers(db, "alice", "Ann Lee") == [(1, "Ann Lee", "ann@example.com")]
    # A legitimate apostrophe changes the structure of the generated statement: the quote closes
    # the string literal early and the rest of the input is parsed as SQL. Here it is a syntax
    # error; a crafted value would instead be valid SQL that widens the WHERE clause.
    try:
        find_customers_generated(db, "alice", "Sean O'Brien")
        raise AssertionError("expected a syntax error")
    except sqlite3.OperationalError as e:
        generated_error = str(e)
    # The parameterized version treats the whole value as data.
    assert find_customers(db, "alice", "Sean O'Brien") == [(2, "Sean O'Brien", "sean@example.com")]
    # Ownership filter still applies: bob's customer is not visible to alice.
    assert find_customers(db, "alice", "Raj Patel") == []
    print("generated version fails on O'Brien with:", generated_error)
    print("fixed version: 3 checks passed")
