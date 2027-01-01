"""
db.py – SQLite schema and helper queries.

Tables
------
runs          One row per pytest session (HTML report ingestion).
test_results  One row per test case per run.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "results.db"


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS runs (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                report_file TEXT    NOT NULL,
                generated   TEXT    NOT NULL,
                total       INTEGER NOT NULL DEFAULT 0,
                passed      INTEGER NOT NULL DEFAULT 0,
                failed      INTEGER NOT NULL DEFAULT 0,
                skipped     INTEGER NOT NULL DEFAULT 0,
                errors      INTEGER NOT NULL DEFAULT 0,
                duration_s  REAL    NOT NULL DEFAULT 0,
                imported_at TEXT    NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS test_results (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id      INTEGER NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
                test_id     TEXT    NOT NULL,
                class_name  TEXT    NOT NULL,
                test_name   TEXT    NOT NULL,
                result      TEXT    NOT NULL CHECK(result IN
                                ('Passed','Failed','Error','Skipped',
                                 'XFailed','XPassed','Rerun')),
                duration    TEXT    NOT NULL,
                duration_ms REAL    NOT NULL DEFAULT 0,
                log         TEXT    NOT NULL DEFAULT ''
            );

            CREATE INDEX IF NOT EXISTS idx_results_run   ON test_results(run_id);
            CREATE INDEX IF NOT EXISTS idx_results_result ON test_results(result);
        """)


# ---------------------------------------------------------------------------
# Read helpers
# ---------------------------------------------------------------------------

def get_all_runs(conn: sqlite3.Connection):
    return conn.execute("""
        SELECT * FROM runs ORDER BY id DESC
    """).fetchall()


def get_run(conn: sqlite3.Connection, run_id: int):
    return conn.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()


def get_latest_run(conn: sqlite3.Connection):
    return conn.execute("SELECT * FROM runs ORDER BY id DESC LIMIT 1").fetchone()


def get_results(conn: sqlite3.Connection, run_id: int,
                result_filter: str = "", search: str = ""):
    params: list = [run_id]
    where = "WHERE r.run_id = ?"

    if result_filter:
        where += " AND r.result = ?"
        params.append(result_filter)

    if search:
        where += " AND (r.test_name LIKE ? OR r.class_name LIKE ?)"
        params += [f"%{search}%", f"%{search}%"]

    return conn.execute(f"""
        SELECT r.*
        FROM   test_results r
        {where}
        ORDER BY r.result DESC, r.class_name, r.test_name
    """, params).fetchall()


def get_class_summary(conn: sqlite3.Connection, run_id: int):
    """Passed/Failed count per test class for the doughnut chart."""
    return conn.execute("""
        SELECT
            class_name,
            COUNT(*)                                    AS total,
            SUM(CASE WHEN result='Passed'  THEN 1 ELSE 0 END) AS passed,
            SUM(CASE WHEN result='Failed'  THEN 1 ELSE 0 END) AS failed,
            SUM(CASE WHEN result='Error'   THEN 1 ELSE 0 END) AS errors,
            SUM(CASE WHEN result='Skipped' THEN 1 ELSE 0 END) AS skipped
        FROM test_results
        WHERE run_id = ?
        GROUP BY class_name
        ORDER BY class_name
    """, (run_id,)).fetchall()


def get_result_distribution(conn: sqlite3.Connection, run_id: int):
    return conn.execute("""
        SELECT result, COUNT(*) AS cnt
        FROM   test_results
        WHERE  run_id = ?
        GROUP BY result
    """, (run_id,)).fetchall()


def result_trend(conn: sqlite3.Connection, limit: int = 10):
    """Pass rate over the last N runs."""
    return conn.execute("""
        SELECT id, generated, passed, failed, errors, total,
               ROUND(CAST(passed AS REAL) / NULLIF(total,0) * 100, 1) AS pass_rate
        FROM   runs
        ORDER BY id DESC
        LIMIT  ?
    """, (limit,)).fetchall()
