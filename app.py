
from flask import Flask, render_template, redirect, url_for
from monitor import check_integrity
import json
import os

app = Flask(__name__)

RESULT_FILE = "scan_results.json"


@app.route("/")
def dashboard():

    stats = {
        "total": 0,
        "safe": 0,
        "modified": 0,
        "new": 0,
        "deleted": 0
    }

    events = []
    scan_time = "Not scanned yet"

    if os.path.exists(RESULT_FILE):
        with open(RESULT_FILE, "r") as file:
            result = json.load(file)

        stats = result.get("stats", stats)
        events = result.get("events", [])
        scan_time = result.get("scan_time", scan_time)

    return render_template(
        "index.html",
        stats=stats,
        alerts=events[::-1],
        scan_time=scan_time
    )


@app.route("/scan", methods=["POST"])
def scan():
    check_integrity()
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
