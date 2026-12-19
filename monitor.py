
import os
import json
import hashlib
from datetime import datetime

MONITOR_FOLDER = "monitored_files"
BASELINE_FILE = "baseline.json"
ALERT_FILE = "alerts.log"
RESULT_FILE = "scan_results.json"


def calculate_hash(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def get_current_files():
    files = {}

    os.makedirs(MONITOR_FOLDER, exist_ok=True)

    for filename in os.listdir(MONITOR_FOLDER):
        file_path = os.path.join(MONITOR_FOLDER, filename)

        if os.path.isfile(file_path):
            files[filename] = calculate_hash(file_path)

    return files


def create_baseline():
    files = get_current_files()

    with open(BASELINE_FILE, "w") as file:
        json.dump({"files": files}, file, indent=4)

    print("Baseline created successfully!")
    print("Total files monitored:", len(files))


def check_integrity():

    if not os.path.exists(BASELINE_FILE):
        print("Please create a baseline first!")
        return

    with open(BASELINE_FILE, "r") as file:
        baseline_data = json.load(file)

    # Supports both old and new baseline formats
    baseline = baseline_data.get("files", baseline_data)

    current = get_current_files()

    events = []
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Detect modified and new files
    for filename, current_hash in current.items():

        if filename not in baseline:
            alert_type = "NEW FILE DETECTED"

        elif baseline[filename] != current_hash:
            alert_type = "FILE MODIFIED"

        else:
            continue

        events.append({
            "filename": filename,
            "alert_type": alert_type,
            "timestamp": now
        })

    # Detect deleted files
    for filename in baseline:
        if filename not in current:
            events.append({
                "filename": filename,
                "alert_type": "FILE DELETED",
                "timestamp": now
            })

    # Save latest scan results
    stats = {
        "total": len(current),
        "modified": sum(e["alert_type"] == "FILE MODIFIED" for e in events),
        "new": sum(e["alert_type"] == "NEW FILE DETECTED" for e in events),
        "deleted": sum(e["alert_type"] == "FILE DELETED" for e in events),
        "safe": sum(
            filename in baseline and baseline[filename] == file_hash
            for filename, file_hash in current.items()
        )
    }

    result = {
        "scan_time": now,
        "stats": stats,
        "events": events
    }

    with open(RESULT_FILE, "w") as file:
        json.dump(result, file, indent=4)

    # Keep historical alert log
    if events:
        with open(ALERT_FILE, "a") as file:
            for event in events:
                file.write(
                    f'{event["timestamp"]} | '
                    f'{event["alert_type"]}: {event["filename"]}\n'
                )

    print("\n===== SECURITY SCAN SUMMARY =====")
    print("Total files:", stats["total"])
    print("Safe files:", stats["safe"])
    print("Modified files:", stats["modified"])
    print("New files:", stats["new"])
    print("Deleted files:", stats["deleted"])

    if not events:
        print("No security changes detected.")

    return result


if __name__ == "__main__":
    check_integrity()
