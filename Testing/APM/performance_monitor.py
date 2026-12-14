import argparse
import csv
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from api_monitor import collect_api_checks
from system_monitor import collect_system_checks


def main():
    parser = argparse.ArgumentParser(description="Monitor local Urbanrise page/API and system performance.")
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--output", default=str(
        Path(__file__).resolve().parents[1] / "Reports" / "apm_checks.csv"
    ))
    args = parser.parse_args()

    rows = collect_api_checks(args.url)
    rows.extend(collect_system_checks(args.port))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    passed = sum(row["Status"] == "Pass" for row in rows)
    failed = sum(row["Status"] == "Fail" for row in rows)
    blocked = sum(row["Status"] == "Blocked" for row in rows)
    print(f"APM checks: {len(rows)}; passed={passed}; failed={failed}; blocked={blocked}")
    print(f"Results: {output}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
