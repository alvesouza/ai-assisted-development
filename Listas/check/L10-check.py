"""L10 check: runs every program in Listas/check/L10/ (each asserts its own results).

The L10 answer key has no other numbers. Run from anywhere: python Listas/check/L10-check.py
"""
import runpy
from pathlib import Path

here = Path(__file__).resolve().parent / "L10"
for name in ("sql_fix.py", "ticket_tool.py", "camel_sketch.py"):
    runpy.run_path(str(here / name), run_name="__main__")
print("L10-check: all programs passed")
