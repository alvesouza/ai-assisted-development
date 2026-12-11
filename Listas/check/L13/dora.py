"""L13 Question 3: DORA metrics from a deploy log, overall and by origin (agent vs human).

Run: python Listas/check/L13/dora.py
"""
from io import StringIO

import pandas as pd

LOG = """id,origin,first_commit,deployed,failed,restored
D1,human,2026-11-02 09:00,2026-11-02 15:00,0,
D2,agent,2026-11-02 10:00,2026-11-03 10:00,1,2026-11-03 11:30
D3,human,2026-11-03 08:00,2026-11-03 12:00,0,
D4,agent,2026-11-04 09:00,2026-11-04 13:00,0,
D5,agent,2026-11-05 14:00,2026-11-06 10:00,0,
D6,human,2026-11-06 09:00,2026-11-09 09:00,1,2026-11-09 13:00
D7,agent,2026-11-09 10:00,2026-11-09 12:00,1,2026-11-09 12:30
D8,human,2026-11-10 09:00,2026-11-10 17:00,0,
D9,agent,2026-11-11 09:00,2026-11-12 09:00,0,
D10,agent,2026-11-12 13:00,2026-11-13 09:00,0,
"""
WEEKS = 2.0   # observation window: 2026-11-02 to 2026-11-15


def dora(df: pd.DataFrame) -> pd.Series:
    """Deployment frequency, median lead time (h), change fail rate, median restore time (h)."""
    lead_h = (df.deployed - df.first_commit).dt.total_seconds() / 3600
    restore_h = (df.restored - df.deployed).dt.total_seconds() / 3600
    return pd.Series({
        "n": len(df),
        "deploys_per_week": len(df) / WEEKS,
        "lead_median_h": lead_h.median(),
        "change_fail_rate": df.failed.mean(),
        "restore_median_h": restore_h[df.failed == 1].median(),
    })


def table() -> pd.DataFrame:
    df = pd.read_csv(StringIO(LOG), parse_dates=["first_commit", "deployed", "restored"])
    rows = {"all": dora(df)}
    rows.update({o: dora(g) for o, g in df.groupby("origin")})
    return pd.DataFrame(rows).T


if __name__ == "__main__":
    t = table()
    print(t.round(4).to_string())
    expected = {
        "all":   (10, 5.0, 14.0, 0.3, 1.5),
        "agent": (6, 3.0, 20.0, 2 / 6, 1.0),
        "human": (4, 2.0, 7.0, 0.25, 4.0),
    }
    for row, vals in expected.items():
        got = t.loc[row, ["n", "deploys_per_week", "lead_median_h", "change_fail_rate", "restore_median_h"]]
        assert all(abs(g - v) < 1e-9 for g, v in zip(got, vals)), (row, list(got), vals)
    print("dora: all values as expected")
