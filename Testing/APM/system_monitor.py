import os
import time
from pathlib import Path

import psutil
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT / "project urbanrie pdd (2)" / "project urbanrie pdd" / "backend"


def _row(case_id, scenario, expected, actual, passed, remarks=""):
    return {
        "Test Case ID": case_id,
        "Module": "APM - System/Database",
        "Test Scenario": scenario,
        "Test Description": f"Measure {scenario.lower()} on the local test environment.",
        "Preconditions": "Local application host and database are available.",
        "Test Steps": "Sample the host/process metric or issue a read-only database probe.",
        "Test Data": "Local test host",
        "Expected Result": expected,
        "Actual Result": actual,
        "Status": "Pass" if passed else "Blocked",
        "Priority": "Medium",
        "Severity": "N/A",
        "Remarks": remarks,
    }


def _server_pid(port):
    try:
        for connection in psutil.net_connections(kind="inet"):
            if (
                connection.status == psutil.CONN_LISTEN
                and connection.laddr
                and connection.laddr.port == port
                and connection.pid
            ):
                return connection.pid
    except (psutil.AccessDenied, OSError):
        return None
    return None


def _database_url():
    configured = os.getenv("DATABASE_URL")
    if configured:
        return configured
    return URL.create(
        "sqlite",
        database=str(BACKEND_DIR / "urbanrise.db"),
    )


def collect_system_checks(port=8000):
    results = []
    cpu_percent = psutil.cpu_percent(interval=0.25)
    memory = psutil.virtual_memory()
    results.append(_row(
        "APM-051",
        "System CPU utilization",
        "Below 95%",
        f"{cpu_percent:.1f}%",
        cpu_percent < 95,
    ))
    results.append(_row(
        "APM-052",
        "System memory availability",
        "At least 512 MB available",
        f"{memory.available / 1024**2:.0f} MB available ({memory.percent:.1f}% used)",
        memory.available >= 512 * 1024**2,
    ))

    pid = _server_pid(port)
    if pid is None:
        results.extend([
            _row("APM-053", "Flask process CPU", "Readable server process metric", "Unavailable", False,
                 "OS did not expose a listening process PID; system CPU is still measured."),
            _row("APM-054", "Flask process memory", "Readable server process metric", "Unavailable", False,
                 "OS did not expose a listening process PID; system memory is still measured."),
        ])
    else:
        try:
            process = psutil.Process(pid)
            cpu = process.cpu_percent(interval=0.1)
            rss = process.memory_info().rss
            results.append(_row(
                "APM-053", "Flask process CPU", "Below 95%",
                f"PID {pid}: {cpu:.1f}%", cpu < 95,
            ))
            results.append(_row(
                "APM-054", "Flask process memory", "Below 2 GB",
                f"PID {pid}: {rss / 1024**2:.1f} MB", rss < 2 * 1024**3,
            ))
        except (psutil.AccessDenied, psutil.NoSuchProcess, OSError) as exc:
            results.extend([
                _row("APM-053", "Flask process CPU", "Readable server process metric", "Unavailable", False, str(exc)),
                _row("APM-054", "Flask process memory", "Readable server process metric", "Unavailable", False, str(exc)),
            ])

    started = time.perf_counter()
    try:
        engine = create_engine(_database_url(), connect_args={"check_same_thread": False} if os.getenv("DATABASE_URL", "").startswith("sqlite") or not os.getenv("DATABASE_URL") else {})
        with engine.connect() as connection:
            value = connection.execute(text("SELECT 1")).scalar_one()
        elapsed_ms = (time.perf_counter() - started) * 1000
        results.append(_row(
            "APM-055", "Database connectivity and query latency",
            "SELECT 1 succeeds within 1000 ms",
            f"SELECT {value} in {elapsed_ms:.1f} ms",
            value == 1 and elapsed_ms <= 1000,
        ))
        engine.dispose()
    except Exception as exc:
        results.append(_row(
            "APM-055", "Database connectivity and query latency",
            "SELECT 1 succeeds within 1000 ms",
            f"Unavailable: {exc}", False,
            "Database probe failed; inspect DATABASE_URL and backend database availability.",
        ))
    return results
