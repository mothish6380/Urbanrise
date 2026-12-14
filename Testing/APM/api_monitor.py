import time
from urllib.parse import urljoin

import requests


PROBES = [
    ("GET", "/", None, 200, "text/html"),
    ("GET", "/login.html", None, 200, "text/html"),
    ("GET", "/complaint.html", None, 200, "text/html"),
    ("GET", "/index.html", None, 200, "text/html"),
    ("GET", "/index.js", None, 200, "javascript"),
    ("GET", "/api/blocks", None, 401, "application/json"),
    ("GET", "/api/staff", None, 401, "application/json"),
    ("GET", "/api/guests", None, 401, "application/json"),
    ("GET", "/api/complaints", None, 401, "application/json"),
    ("POST", "/api/send-otp", {"email": "invalid"}, 400, "application/json"),
]

DIMENSIONS = (
    "availability",
    "response time",
    "HTTP error handling",
    "content type",
    "response body",
)


def _case(case_id, scenario, description, expected, actual, passed, remarks):
    return {
        "Test Case ID": case_id,
        "Module": "APM - API",
        "Test Scenario": scenario,
        "Test Description": description,
        "Preconditions": "Local Flask application is running.",
        "Test Steps": "Send one monitored HTTP request and inspect its response.",
        "Test Data": scenario,
        "Expected Result": expected,
        "Actual Result": actual,
        "Status": "Pass" if passed else "Fail",
        "Priority": "High",
        "Severity": "Major" if not passed else "N/A",
        "Remarks": remarks,
    }


def collect_api_checks(base_url, timeout=5.0, latency_limit_ms=2500):
    results = []
    session = requests.Session()
    for endpoint_index, (method, path, payload, expected_status, expected_type) in enumerate(
        PROBES, 1
    ):
        started = time.perf_counter()
        try:
            response = session.request(
                method,
                urljoin(base_url.rstrip("/") + "/", path.lstrip("/")),
                json=payload,
                timeout=timeout,
            )
            elapsed_ms = (time.perf_counter() - started) * 1000
            actual_status = response.status_code
            content_type = response.headers.get("Content-Type", "").lower()
            body_size = len(response.content)
            error = ""
        except requests.RequestException as exc:
            elapsed_ms = (time.perf_counter() - started) * 1000
            actual_status = None
            content_type = ""
            body_size = 0
            error = str(exc)

        scenario = f"{method} {path}"
        values = {
            "availability": (
                f"Expected HTTP {expected_status}; received {actual_status}",
                actual_status == expected_status,
            ),
            "response time": (
                f"{elapsed_ms:.1f} ms (limit {latency_limit_ms} ms)",
                actual_status is not None and elapsed_ms <= latency_limit_ms,
            ),
            "HTTP error handling": (
                f"HTTP {actual_status}; server-error threshold is 500",
                actual_status is not None and actual_status < 500,
            ),
            "content type": (
                content_type or error or "No response",
                expected_type in content_type,
            ),
            "response body": (
                f"{body_size} bytes",
                actual_status is not None and body_size > 0,
            ),
        }
        for dimension_index, dimension in enumerate(DIMENSIONS, 1):
            actual, passed = values[dimension]
            expected = {
                "availability": f"HTTP {expected_status}",
                "response time": f"At most {latency_limit_ms} ms",
                "HTTP error handling": "No HTTP 5xx response",
                "content type": f"Content-Type contains {expected_type}",
                "response body": "Non-empty response body",
            }[dimension]
            results.append(_case(
                f"APM-{(endpoint_index - 1) * len(DIMENSIONS) + dimension_index:03d}",
                f"{scenario} {dimension}",
                f"Monitor {dimension} for {scenario}.",
                expected,
                actual,
                passed,
                error or ("Expected auth/validation status is treated as service response." if actual_status in (400, 401) else ""),
            ))
    return results
