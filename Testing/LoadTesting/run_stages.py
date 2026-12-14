import argparse
import csv
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "Testing" / "Reports"
LOCUSTFILE = Path(__file__).with_name("locustfile.py")
STAGES = (1, 5, 10, 25, 50)


def _is_local(host):
    return urlsplit(host).hostname in {"127.0.0.1", "localhost", "::1"}


def _float(record, *keys):
    for key in keys:
        value = record.get(key)
        if value not in (None, ""):
            try:
                return float(value)
            except ValueError:
                return 0.0
    return 0.0


def _load_aggregate(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for record in csv.DictReader(stream):
            if record.get("Name") == "Aggregated":
                return record
    raise ValueError(f"No Aggregated row found in {path}")


def main():
    parser = argparse.ArgumentParser(description="Run local-only gradual Locust stages.")
    parser.add_argument("--host", default="http://127.0.0.1:8000")
    parser.add_argument("--duration", type=int, default=6, help="Seconds per stage (3-20).")
    args = parser.parse_args()
    if not _is_local(args.host):
        parser.error("Load tests are restricted to localhost/127.0.0.1/::1.")
    if not 3 <= args.duration <= 20:
        parser.error("Duration must be between 3 and 20 seconds per stage.")

    REPORTS.mkdir(parents=True, exist_ok=True)
    results = []
    for users in STAGES:
        prefix = REPORTS / f"load_{users}_users"
        command = [
            sys.executable, "-m", "locust", "-f", str(LOCUSTFILE),
            "--headless", "--users", str(users),
            "--spawn-rate", str(max(1, users // 2)),
            "--run-time", f"{args.duration}s",
            "--host", args.host, "--csv", str(prefix), "--only-summary",
        ]
        completed = subprocess.run(
            command, capture_output=True, text=True, timeout=args.duration + 90
        )
        stats_path = Path(f"{prefix}_stats.csv")
        if completed.returncode != 0 or not stats_path.exists():
            results.append({
                "users": users, "requests": 0, "failures": 0, "avg_ms": 0,
                "min_ms": 0, "max_ms": 0, "p95_ms": 0, "rps": 0,
                "failure_rate": 0, "status": "Fail",
                "error": (completed.stderr or completed.stdout)[-1500:],
            })
            continue

        aggregate = _load_aggregate(stats_path)
        requests = int(_float(aggregate, "Request Count"))
        failures = int(_float(aggregate, "Failure Count"))
        results.append({
            "users": users,
            "requests": requests,
            "failures": failures,
            "avg_ms": _float(aggregate, "Average Response Time"),
            "min_ms": _float(aggregate, "Min Response Time"),
            "max_ms": _float(aggregate, "Max Response Time"),
            "p95_ms": _float(aggregate, "95% Response Time", "95%"),
            "rps": _float(aggregate, "Requests/s"),
            "failure_rate": failures / requests if requests else 0,
            "status": "Pass" if requests > 0 and failures == 0 else "Fail",
            "error": "",
        })
        print(f"Completed {users} users: {requests} requests, {failures} failures.")

    output = REPORTS / "load_stages.csv"
    fields = [
        "users", "requests", "failures", "avg_ms", "min_ms", "max_ms",
        "p95_ms", "rps", "failure_rate", "status", "error",
    ]
    with output.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)
    failed = sum(row["status"] == "Fail" for row in results)
    print(f"Stages: {len(results)}; failed stages: {failed}; results: {output}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
