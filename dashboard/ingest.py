"""
ingest.py – parse a pytest-html report.html and insert its data into SQLite.

Usage (standalone):
    python ingest.py ../reports/report.html
"""

import json
import re
import sys
from pathlib import Path
from datetime import datetime

from db import get_conn, init_db


_DURATION_RE = re.compile(
    r"(?:(\d+):(\d+):(\d+))|(?:(\d+)\s*ms)|(?:([\d.]+)\s*s)"
)


def _parse_ms(raw: str) -> float:
    """Convert '00:01:07', '516 ms', '1.3 s' → milliseconds float."""
    raw = raw.strip()
    m = _DURATION_RE.match(raw)
    if not m:
        return 0.0
    hh, mm, ss, ms_only, s_only = m.groups()
    if hh is not None:
        return (int(hh) * 3600 + int(mm) * 60 + int(ss)) * 1000
    if ms_only is not None:
        return float(ms_only)
    if s_only is not None:
        return float(s_only) * 1000
    return 0.0


def _extract_json(html_path: Path) -> dict:
    """Pull the JSON blob from the data-container div."""
    text = html_path.read_text(encoding="utf-8")
    m = re.search(r'data-jsonblob="([^"]+)"', text)
    if not m:
        raise ValueError(f"No data-jsonblob found in {html_path}")
    return json.loads(m.group(1).replace("&#34;", '"'))


def _extract_generated(html_path: Path) -> str:
    text = html_path.read_text(encoding="utf-8")
    m = re.search(r"Report generated on ([\d\w: -]+) by", text)
    return m.group(1).strip() if m else datetime.now().strftime("%d-%b-%Y at %H:%M:%S")


def _class_and_name(test_id: str):
    """
    'tests/test_saucedemo.py::TestLogin::test_valid_login'
    → ('TestLogin', 'test_valid_login')
    """
    parts = test_id.split("::")
    if len(parts) >= 3:
        return parts[-2], parts[-1]
    if len(parts) == 2:
        return parts[-1], parts[-1]
    return test_id, test_id


def ingest(html_path: Path) -> int:
    """
    Parse *html_path* and insert into the DB.
    Returns the new run id.
    """
    init_db()
    data = _extract_json(html_path)
    generated = _extract_generated(html_path)

    tests_flat = []
    for entries in data["tests"].values():
        for entry in entries:
            tests_flat.append(entry)

    passed  = sum(1 for t in tests_flat if t["result"].lower() == "passed")
    failed  = sum(1 for t in tests_flat if t["result"].lower() == "failed")
    skipped = sum(1 for t in tests_flat if t["result"].lower() == "skipped")
    errors  = sum(1 for t in tests_flat if t["result"].lower() == "error")
    total   = len(tests_flat)

    # crude total duration: sum of all test durations in ms → seconds
    total_ms = sum(_parse_ms(t["duration"]) for t in tests_flat)

    with get_conn() as conn:
        cur = conn.execute("""
            INSERT INTO runs (report_file, generated, total, passed, failed,
                              skipped, errors, duration_s)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (str(html_path.name), generated, total,
              passed, failed, skipped, errors, round(total_ms / 1000, 2)))
        run_id = cur.lastrowid

        for t in tests_flat:
            class_name, test_name = _class_and_name(t["testId"])
            conn.execute("""
                INSERT INTO test_results
                    (run_id, test_id, class_name, test_name,
                     result, duration, duration_ms, log)
                VALUES (?,?,?,?,?,?,?,?)
            """, (run_id, t["testId"], class_name, test_name,
                  t["result"], t["duration"],
                  _parse_ms(t["duration"]),
                  t.get("log", "")))

    print(f"[ingest] Run #{run_id} imported – {total} tests ({passed} passed, "
          f"{failed} failed, {skipped} skipped, {errors} errors)")
    return run_id


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("../reports/report.html")
    ingest(path.resolve())
