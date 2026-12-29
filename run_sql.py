"""Run every query in sql/queries.sql and print the results."""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
connection = sqlite3.connect(ROOT / "data" / "health.db")
for query in (ROOT / "sql" / "queries.sql").read_text(encoding="utf-8").split(";"):
    if query.strip():
        print("\n" + query.strip().splitlines()[0])
        print(pd.read_sql(query, connection).to_string(index=False))
