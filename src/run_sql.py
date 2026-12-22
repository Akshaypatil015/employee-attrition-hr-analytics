"""Execute all SQL analysis scripts against the SQLite database.

Runs every ``0*.sql`` analytical query file in ``sql/`` (skipping ``01_schema.sql``),
prints clean formatted tables to the console, and returns a dictionary of result
DataFrames so other scripts or notebooks can reuse them.
"""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import pandas as pd

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
SQL_DIR: Path = PROJECT_ROOT / "sql"
SQLITE_DB_PATH: Path = PROJECT_ROOT / "data" / "processed" / "hr_analytics.db"

logger = logging.getLogger(__name__)


def run_all_queries(
    db_path: Path = SQLITE_DB_PATH,
    sql_dir: Path = SQL_DIR,
    print_output: bool = True,
) -> dict[str, pd.DataFrame]:
    """Execute analytical SQL files and return their results as DataFrames.

    Args:
        db_path: Path to the SQLite database created by ``load_clean.py``.
        sql_dir: Directory containing numbered ``.sql`` files.
        print_output: If True, print each query title and formatted result table.

    Returns:
        Dictionary mapping SQL filename stem to the query result DataFrame.

    Raises:
        FileNotFoundError: If the SQLite database or SQL directory does not exist.
    """
    if not db_path.exists():
        raise FileNotFoundError(
            f"SQLite database not found at {db_path}. Run src/load_clean.py first."
        )
    if not sql_dir.exists():
        raise FileNotFoundError(f"SQL directory not found at {sql_dir}.")

    query_files = sorted(
        p for p in sql_dir.glob("*.sql") if not p.name.startswith("01_schema")
    )

    results: dict[str, pd.DataFrame] = {}
    with sqlite3.connect(db_path) as conn:
        for sql_file in query_files:
            query_text = sql_file.read_text(encoding="utf-8")
            df = pd.read_sql_query(query_text, conn)
            results[sql_file.stem] = df
            if print_output:
                print(f"\n{'=' * 72}")
                print(f"QUERY: {sql_file.name}")
                print(f"{'=' * 72}")
                print(df.to_string(index=False))

    return results


def main() -> None:
    """CLI entrypoint to run all SQL analysis queries."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    run_all_queries()


if __name__ == "__main__":
    main()
