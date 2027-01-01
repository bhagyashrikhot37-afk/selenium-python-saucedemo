"""
app.py – Flask dashboard for Selenium test results stored in SQLite.

Routes
------
GET  /                    redirect to latest run
GET  /run/<id>            run overview + test table
GET  /run/<id>/api/data   JSON for charts (result distribution, class summary, trend)
POST /ingest              re-import reports/report.html
"""

import json
from pathlib import Path

from flask import Flask, render_template, redirect, url_for, request, jsonify, flash

from db import (
    get_conn, init_db, get_all_runs, get_run, get_latest_run,
    get_results, get_class_summary, get_result_distribution, result_trend,
)
from ingest import ingest

REPORTS_DIR = Path(__file__).parent.parent / "reports"

app = Flask(__name__)
app.secret_key = "saucedemo-dashboard-secret"


# ---------------------------------------------------------------------------
# Ensure DB and initial data exist on startup
# ---------------------------------------------------------------------------
def _bootstrap():
    init_db()
    with get_conn() as conn:
        latest = get_latest_run(conn)
    if latest is None:
        html = REPORTS_DIR / "report.html"
        if html.exists():
            ingest(html)


_bootstrap()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    with get_conn() as conn:
        latest = get_latest_run(conn)
    if latest:
        return redirect(url_for("run_detail", run_id=latest["id"]))
    return render_template("empty.html")


@app.route("/run/<int:run_id>")
def run_detail(run_id: int):
    result_filter = request.args.get("result", "")
    search = request.args.get("search", "")

    with get_conn() as conn:
        run = get_run(conn, run_id)
        if run is None:
            return "Run not found", 404
        results = get_results(conn, run_id, result_filter, search)
        all_runs = get_all_runs(conn)

    pass_rate = (
        round(run["passed"] / run["total"] * 100, 1) if run["total"] else 0
    )

    return render_template(
        "dashboard.html",
        run=run,
        results=results,
        all_runs=all_runs,
        current_run_id=run_id,
        result_filter=result_filter,
        search=search,
        pass_rate=pass_rate,
        result_options=["Passed", "Failed", "Error", "Skipped"],
    )


@app.route("/run/<int:run_id>/api/data")
def run_api_data(run_id: int):
    with get_conn() as conn:
        distribution = get_result_distribution(conn, run_id)
        class_summary = get_class_summary(conn, run_id)
        trend = result_trend(conn)

    return jsonify({
        "distribution": [dict(r) for r in distribution],
        "class_summary": [dict(r) for r in class_summary],
        "trend": [dict(r) for r in trend],
    })


@app.post("/ingest")
def do_ingest():
    html = REPORTS_DIR / "report.html"
    if not html.exists():
        flash("reports/report.html not found – run pytest first.", "error")
        return redirect(url_for("index"))
    run_id = ingest(html)
    flash(f"Run #{run_id} imported successfully.", "success")
    return redirect(url_for("run_detail", run_id=run_id))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
