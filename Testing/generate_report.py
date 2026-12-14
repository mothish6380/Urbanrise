import csv
import html
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
REPORTS = Path(__file__).resolve().parent / "Reports"
OUTPUT = ROOT / "reports" / "Website_Complete_Testing_Report.xlsx"
HEADERS = [
    "Test Case ID", "Module", "Test Scenario", "Test Description",
    "Preconditions", "Test Steps", "Test Data", "Expected Result",
    "Actual Result", "Status", "Priority", "Severity", "Remarks",
]
HEADER_COLORS = {
    "Selenium Testing": "1F4E78",
    "APM Testing": "087E8B",
    "Load Testing": "7A5195",
    "Bug Report": "C0504D",
    "Testing Summary": "1F4E78",
    "Execution Results": "548235",
}
STATUSES = ("Pass", "Fail", "Blocked", "Not Executed")


def _read_junit(path):
    if not path.exists():
        return []
    root = ET.parse(path).getroot()
    result = []
    for case in root.iter("testcase"):
        failure = case.find("failure")
        error = case.find("error")
        skipped = case.find("skipped")
        if failure is not None:
            status = "Fail"
            message = failure.get("message") or (failure.text or "").strip()
        elif error is not None:
            status = "Fail"
            message = error.get("message") or (error.text or "").strip()
        elif skipped is not None:
            status = "Blocked"
            message = skipped.get("message") or "Skipped"
        else:
            status = "Pass"
            message = ""
        result.append({
            "key": (case.get("classname", ""), case.get("name", "")),
            "name": case.get("name", "Unnamed test"),
            "class": case.get("classname", ""),
            "duration": float(case.get("time", 0) or 0),
            "status": status,
            "message": message[:2000],
            "source": path.name,
        })
    return result


def _selenium_results():
    path = REPORTS / "selenium-results.xml"
    results = {}
    sources = []
    if path.exists():
        try:
            cases = _read_junit(path)
        except ET.ParseError as exc:
            print(f"Skipping invalid JUnit file {path}: {exc}", file=sys.stderr)
        else:
            if cases:
                sources.append(path.name)
                results.update((case["key"], case) for case in cases)

    cases = []
    for index, case in enumerate(results.values(), 1):
        test_name = case["name"]
        bare_name = test_name.split("[", 1)[0].removeprefix("test_")
        module = _selenium_module(bare_name)
        scenario = bare_name.replace("_", " ").strip().title()
        data = test_name.partition("[")[2].rstrip("]") if "[" in test_name else "Default"
        status = case["status"]
        if status == "Pass":
            actual = f"Passed in {case['duration']:.3f} seconds."
        elif status == "Blocked":
            actual = "Test was skipped or blocked."
        else:
            actual = case["message"] or "Test failed; see execution message."
        cases.append({
            "Test Case ID": f"SEL-{index:03d}",
            "Module": module,
            "Test Scenario": scenario,
            "Test Description": f"Execute {test_name} against the existing Urbanrise website.",
            "Preconditions": "Local website available; Chrome and Selenium fixture configured.",
            "Test Steps": f"Run pytest case {test_name}.",
            "Test Data": data,
            "Expected Result": _expected_result(bare_name),
            "Actual Result": actual,
            "Status": status,
            "Priority": "High" if module in {"Login", "Registration", "Security", "Complaint"} else "Medium",
            "Severity": "Major" if status == "Fail" else "N/A",
            "Remarks": f"Measured Selenium result from {case['source']}.",
        })
    return cases, sources


def _selenium_module(test_name):
    for key, module in (
        ("login", "Login"), ("signup", "Registration"), ("register", "Registration"),
        ("complaint", "Complaint"), ("dashboard", "Dashboard"),
        ("responsive", "Responsive"), ("security", "Security"),
        ("navigation", "Navigation"),
    ):
        if key in test_name:
            return module
    return "Website UI"


def _expected_result(test_name):
    if "reject" in test_name or "invalid" in test_name:
        return "Invalid data is rejected with validation feedback and no unsafe action."
    if "redirect" in test_name or "navigation" in test_name:
        return "The intended page or dashboard view becomes visible."
    if "element" in test_name:
        return "The expected control exists and is usable."
    if "overflow" in test_name:
        return "Page content fits the viewport without horizontal overflow."
    if "execute_untrusted" in test_name:
        return "Untrusted input is displayed safely; no script executes."
    return "The observed behavior matches the existing website feature."


def _fallback_selenium_cases():
    cases = []
    scenarios = [
        ("Login", "Empty email and password", "Submit both fields empty."),
        ("Login", "Empty email", "Submit with only the password entered."),
        ("Login", "Empty password", "Submit with only the email entered."),
        ("Login", "Unknown account", "Submit an unregistered email."),
        ("Login", "Incorrect password", "Submit the demo admin email with an incorrect password."),
        ("Login", "Email case normalization", "Submit the email using mixed case."),
        ("Login", "Enter-key submission", "Submit credentials using Enter."),
        ("Login", "Valid demo admin credentials", "Sign in with the seeded local demo account."),
        ("Login", "Logout", "Use the dashboard logout control."),
        ("Login", "Session-gated dashboard", "Open the dashboard after clearing local storage."),
        ("Registration", "Blank registration", "Submit all registration fields empty."),
        ("Registration", "Malformed email", "Submit a malformed email address."),
        ("Registration", "Duplicate email", "Register the seeded demo account again."),
        ("Registration", "Missing display name", "Submit registration without a name."),
        ("Registration", "Password mismatch", "Submit different password and confirmation values."),
        ("Registration", "Successful demo registration", "Register a unique local demo account."),
        ("Forgot password", "Forgot view", "Open the password recovery view."),
        ("Forgot password", "Return to login", "Return from password recovery to login."),
        ("Complaint", "Empty complaint", "Submit the public complaint form empty."),
        ("Complaint", "Malformed complaint email", "Submit an invalid email in the complaint form."),
        ("Complaint", "Missing resident name", "Submit a complaint without a name."),
        ("Complaint", "Missing apartment", "Submit a complaint without an apartment number."),
        ("Complaint", "Missing category", "Submit a complaint without a category."),
        ("Complaint", "Missing description", "Submit a complaint without a description."),
        ("Complaint", "Valid complaint fields", "Fill all public complaint fields with valid data."),
    ]
    for module, scenario, steps in scenarios:
        cases.append(_planned_case(
            f"SEL-{len(cases) + 1:03d}", module, scenario,
            "Validate the existing website behavior using Selenium.",
            "Local Flask application and headless Chrome are available.",
            steps, "Feature-specific input",
            "The field validation and user-visible response match the website behavior.",
        ))

    view_names = [
        "Buildings", "Staff Management", "Attendance", "Guest Pass", "Complaints", "Profile",
    ]
    for view in view_names:
        cases.append(_planned_case(
            f"SEL-{len(cases) + 1:03d}", "Dashboard", f"Navigate to {view}",
            f"Open the dashboard and select the {view} navigation item.",
            "A demo session is seeded in browser localStorage.",
            f"Click {view}; verify the matching view is visible.",
            view, f"The {view} dashboard view is visible.",
        ))

    ui_elements = [
        "view-buildings", "view-staff", "view-attendance", "view-guests",
        "view-complaints", "view-profile", "blocksContainer", "staffDirectoryGrid",
        "guestPassBody", "complaintsTableBody", "mainSearch", "staffDirSearch",
        "staffModal", "guestPassModal", "attendanceModal", "complaintModal",
        "houseModal", "changePasswordModal",
    ]
    for element in ui_elements:
        cases.append(_planned_case(
            f"SEL-{len(cases) + 1:03d}", "Dashboard UI",
            f"Verify {element} control",
            f"Locate and inspect dashboard element {element}.",
            "Dashboard page loaded with demo session.",
            f"Open dashboard; locate element with ID {element}.",
            element, "The expected element is present in the dashboard DOM.",
        ))

    viewports = [(320, 568), (360, 640), (375, 667), (390, 844), (412, 915),
                 (768, 1024), (820, 1180), (1024, 768), (1280, 720), (1440, 900)]
    for page in ("login.html", "complaint.html"):
        for width, height in viewports:
            cases.append(_planned_case(
                f"SEL-{len(cases) + 1:03d}", "Responsive",
                f"{page} at {width}x{height}",
                "Check page layout at a supported viewport size.",
                "Chrome window can be resized.",
                f"Set viewport to {width}x{height}; inspect document width.",
                f"{page}; {width}x{height}",
                "Document width does not exceed the viewport.",
            ))

    operations = [
        ("Buildings", "Search for Block A", "Enter Block A in the main search."),
        ("Buildings", "Open block details", "Select a block card and inspect its floors."),
        ("Buildings", "Open house details", "Select a house and inspect the details modal."),
        ("Buildings", "Edit house details", "Change an editable field and save."),
        ("Staff", "Search by name", "Filter the staff directory using a name."),
        ("Staff", "Search by role", "Filter the staff directory using a job role."),
        ("Staff", "Filter security staff", "Select the Security category."),
        ("Staff", "Filter housekeeping staff", "Select the Housekeeping category."),
        ("Staff", "Filter maintenance staff", "Select the Maintenance category."),
        ("Staff", "Open add-staff modal", "Open and close the add-staff modal."),
        ("Attendance", "Change selected date", "Select another attendance date."),
        ("Attendance", "Open mark-attendance modal", "Open the attendance form."),
        ("Attendance", "Missing verification code", "Attempt attendance with no verification code."),
        ("Guest pass", "Open guest-pass form", "Open the guest-pass modal."),
        ("Guest pass", "Missing guest name", "Save a guest pass without a name."),
        ("Guest pass", "Missing guest OTP", "Attempt guest verification with an empty OTP."),
        ("Guest pass", "Render digital pass", "Open a seeded pass preview."),
        ("Complaints", "Open complaint list", "Navigate to the complaints table."),
        ("Complaints", "Open create complaint form", "Open the new complaint modal."),
        ("Complaints", "Update complaint status", "Change a complaint status and save."),
        ("Complaints", "Delete complaint", "Delete a selected complaint and confirm removal."),
        ("Profile", "Save profile edits", "Change the profile name and save."),
        ("Profile", "Reject blank profile name", "Save the profile with a blank name."),
        ("Security", "Untrusted login input", "Submit a script-like string as login input."),
        ("Media", "Photo capture control", "Inspect camera-capture controls for staff or guests."),
        ("Media", "File upload availability", "Check whether a file-input upload control exists."),
        ("Guest pass", "Guest email validation", "Submit a malformed guest email address."),
        ("Guest pass", "Missing guest unit", "Attempt to save a guest pass without an apartment unit."),
        ("Guest pass", "Missing visit date", "Attempt to save a guest pass without a valid date."),
        ("Staff", "Missing staff name", "Attempt to create staff without a name."),
        ("Staff", "Missing staff category", "Attempt to create staff without a category."),
        ("Staff", "Missing staff contact", "Attempt to create staff without contact data."),
        ("Attendance", "Invalid verification code", "Enter a non-numeric attendance verification code."),
        ("Attendance", "Missing staff selection", "Attempt to mark attendance without selecting staff."),
        ("Complaints", "Invalid complaint status", "Try saving a status outside the supported status set."),
        ("Complaints", "Search complaint text", "Search the complaints view for a resident or category."),
        ("Buildings", "Search unknown block", "Search for a block name that does not exist."),
        ("Buildings", "Open block breadcrumb", "Use the breadcrumb to return to the building list."),
        ("Profile", "Save valid profile name", "Save a non-empty profile name."),
        ("Profile", "Edit profile phone", "Save an updated profile phone number."),
        ("Session", "Remove token", "Clear the browser token and reload the dashboard."),
        ("Session", "Unknown token", "Load the dashboard with a fake non-empty token."),
        ("Navigation", "Mobile sidebar open", "Open the sidebar using the mobile navigation button."),
        ("Navigation", "Mobile sidebar close", "Close the mobile sidebar after opening it."),
        ("Accessibility", "Login field labels", "Inspect labels associated with login inputs."),
        ("Accessibility", "Complaint field labels", "Inspect labels associated with complaint inputs."),
    ]
    for module, scenario, steps in operations:
        cases.append(_planned_case(
            f"SEL-{len(cases) + 1:03d}", module, scenario,
            f"Exercise the existing {module.lower()} feature.",
            "Local website loaded with test data where required.",
            steps, "Existing feature data",
            "The action completes or validates with a clear user-visible response.",
        ))
    return cases


def _planned_case(case_id, module, scenario, description, preconditions, steps, data, expected):
    is_upload = "upload" in scenario.lower()
    return {
        "Test Case ID": case_id,
        "Module": module,
        "Test Scenario": scenario,
        "Test Description": description,
        "Preconditions": preconditions,
        "Test Steps": steps,
        "Test Data": data,
        "Expected Result": expected,
        "Actual Result": "No execution result is available yet.",
        "Status": "Blocked" if is_upload else "Not Executed",
        "Priority": "Medium",
        "Severity": "N/A",
        "Remarks": "Feature-based planned case; not marked Pass without execution.",
    }


def _read_csv(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def _apm_cases():
    rows = _read_csv(REPORTS / "apm_checks.csv")
    if rows:
        return rows
    dimensions = ["Availability", "Response time", "HTTP errors", "Content type", "Response body"]
    endpoints = [
        "/", "/login.html", "/complaint.html", "/index.html", "/index.js",
        "/api/blocks", "/api/staff", "/api/guests", "/api/complaints", "/api/send-otp",
    ]
    rows = []
    for endpoint in endpoints:
        for dimension in dimensions:
            index = len(rows) + 1
            rows.append(_planned_case(
                f"APM-{index:03d}", "APM - API",
                f"{endpoint} {dimension}",
                f"Measure {dimension.lower()} for {endpoint}.",
                "Local Flask application is running.",
                f"Request {endpoint}; record {dimension.lower()}.",
                endpoint, f"Expected response and configured latency threshold are met.",
            ))
    for scenario in (
        "System CPU utilization", "System memory availability",
        "Flask process CPU", "Flask process memory",
        "Database connectivity and query latency",
    ):
        index = len(rows) + 1
        rows.append(_planned_case(
            f"APM-{index:03d}", "APM - System/Database", scenario,
            f"Measure {scenario.lower()} on the local test environment.",
            "Local host and database are available.",
            "Collect the system metric or issue a read-only database probe.",
            "Local test host", "The metric is available and within the configured threshold.",
        ))
    return rows


LOAD_CHECKS = [
    ("Total requests", "At least one request completed.", lambda m: m["requests"] > 0, None),
    ("Request failures", "No Locust request failures.", lambda m: m["failures"] == 0 and m["requests"] > 0, None),
    ("Average response time", "Average response time below 1000 ms.", lambda m: m["avg_ms"] < 1000 and m["requests"] > 0, None),
    ("Minimum response time", "Minimum response time was measured.", lambda m: m["requests"] > 0, None),
    ("Maximum response time", "Maximum response time below 5000 ms.", lambda m: m["max_ms"] < 5000 and m["requests"] > 0, None),
    ("95th percentile response time", "P95 response time below 1500 ms.", lambda m: m["p95_ms"] < 1500 and m["requests"] > 0, None),
    ("Requests per second", "Positive throughput was measured.", lambda m: m["rps"] > 0, None),
    ("Failure percentage", "Failure rate below 1%.", lambda m: m["failure_rate"] < 0.01 and m["requests"] > 0, None),
    ("Login page under load", "Login page served requests without failures.", lambda m: m["login_requests"] > 0 and m["login_failures"] == 0, lambda m: m["login_requests"]),
    ("Complaint page under load", "Complaint page served requests without failures.", lambda m: m["complaint_requests"] > 0 and m["complaint_failures"] == 0, lambda m: m["complaint_requests"]),
    ("Protected API under load", "Protected API returned the expected 401 without Locust failures.", lambda m: m["api_requests"] > 0 and m["api_failures"] == 0, lambda m: m["api_requests"]),
]


def _load_cases():
    stage_rows = {int(row["users"]): row for row in _read_csv(REPORTS / "load_stages.csv") if row.get("users", "").isdigit()}
    cases = []
    for users in (1, 5, 10, 25, 50):
        stage = stage_rows.get(users)
        metrics = {
            "requests": int(float(stage.get("requests", 0) or 0)) if stage else 0,
            "failures": int(float(stage.get("failures", 0) or 0)) if stage else 0,
            "avg_ms": float(stage.get("avg_ms", 0) or 0) if stage else 0,
            "min_ms": float(stage.get("min_ms", 0) or 0) if stage else 0,
            "max_ms": float(stage.get("max_ms", 0) or 0) if stage else 0,
            "p95_ms": float(stage.get("p95_ms", 0) or 0) if stage else 0,
            "rps": float(stage.get("rps", 0) or 0) if stage else 0,
            "failure_rate": float(stage.get("failure_rate", 0) or 0) if stage else 0,
            "status": stage.get("status", "Not Executed") if stage else "Not Executed",
            "login_requests": 0, "login_failures": 0,
            "complaint_requests": 0, "complaint_failures": 0,
            "api_requests": 0, "api_failures": 0,
        }
        prefix = REPORTS / f"load_{users}_users_stats.csv"
        for endpoint in _read_csv(prefix):
            name = endpoint.get("Name", "")
            count = int(float(endpoint.get("Request Count", 0) or 0))
            fail_count = int(float(endpoint.get("Failure Count", 0) or 0))
            if "login" in name:
                metrics["login_requests"] = count
                metrics["login_failures"] = fail_count
            elif "complaint.html" in name:
                metrics["complaint_requests"] = count
                metrics["complaint_failures"] = fail_count
            elif "api/blocks" in name:
                metrics["api_requests"] = count
                metrics["api_failures"] = fail_count
        for check_name, expected, evaluate, observation_count in LOAD_CHECKS:
            index = len(cases) + 1
            observed = observation_count is None or observation_count(metrics) > 0
            executed = stage is not None and metrics["requests"] > 0 and observed
            status = "Pass" if executed and evaluate(metrics) else (
                "Fail" if executed else ("Blocked" if users == 50 else "Not Executed")
            )
            actual = (
                f"users={users}; requests={metrics['requests']}; failures={metrics['failures']}; "
                f"avg={metrics['avg_ms']:.1f} ms; p95={metrics['p95_ms']:.1f} ms; "
                f"max={metrics['max_ms']:.1f} ms; rps={metrics['rps']:.2f}"
                if executed else "Stage was not executed."
            )
            cases.append({
                "Test Case ID": f"LOAD-{index:03d}",
                "Module": f"Locust - {users} users",
                "Test Scenario": f"{users} users: {check_name}",
                "Test Description": f"Validate {check_name.lower()} at {users} concurrent virtual users.",
                "Preconditions": "Local-only Locust runner; no production traffic.",
                "Test Steps": f"Run the {users}-user Locust stage and evaluate the recorded aggregate.",
                "Test Data": f"{users} users; {metrics['requests']} observed requests.",
                "Expected Result": expected,
                "Actual Result": actual,
                "Status": status,
                "Priority": "High" if users >= 25 else "Medium",
                "Severity": "Major" if status == "Fail" else "N/A",
                "Remarks": "Expected unauthenticated API 401 is recorded as a successful security response.",
            })
    return cases


def _bug_rows():
    return [
        [
            "BUG-001", "SEL-001",
            "Frontend login creates a local-only demo session with a fake bearer token instead of using the backend OTP/JWT authentication flow.",
            "High", "High",
            "Open login.html; use the seeded demo account; observe localStorage token and role; access a protected API.",
            "Successful login should use a signed backend-issued token and protected API requests should authenticate.",
            "The browser UI stores fake-jwt-token-12345 and opens the dashboard; the Flask API rejects that token with HTTP 401.",
            "Open",
        ],
        [
            "BUG-002", "SEL-017",
            "Password recovery verifies OTP through the API but updates only the browser localStorage user record; it does not change backend account credentials.",
            "Major", "High",
            "Use Forgot Password, complete OTP verification, and reset the password; then inspect backend auth behavior.",
            "A successful reset must update the account state used by server authentication.",
            "The reset flow writes the password only to localStorage; the backend model has no password field or reset endpoint.",
            "Open - code inspection",
        ],
    ]


def _status_counts(rows):
    counts = Counter(row.get("Status", "Not Executed") for row in rows)
    return {status: counts.get(status, 0) for status in STATUSES}


def _style_table(sheet, color):
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    sheet.sheet_view.showGridLines = False
    thin_gray = Side(style="thin", color="D9E1F2")
    for row in sheet.iter_rows():
        for cell in row:
            cell.border = Border(left=thin_gray, right=thin_gray, top=thin_gray, bottom=thin_gray)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=color)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    sheet.row_dimensions[1].height = 30
    for column in range(1, sheet.max_column + 1):
        letter = get_column_letter(column)
        max_width = max(
            (len(str(cell.value or "")) for cell in sheet[letter]),
            default=10,
        )
        sheet.column_dimensions[letter].width = min(max(max_width + 2, 12), 58)
    if sheet.max_row > 1 and "Status" in [cell.value for cell in sheet[1]]:
        status_col = get_column_letter(
            [cell.value for cell in sheet[1]].index("Status") + 1
        )
        sheet.conditional_formatting.add(
            f"{status_col}2:{status_col}{sheet.max_row}",
            FormulaRule(formula=[f'{status_col}2="Pass"'], fill=PatternFill("solid", fgColor="C6EFCE")),
        )
        sheet.conditional_formatting.add(
            f"{status_col}2:{status_col}{sheet.max_row}",
            FormulaRule(formula=[f'{status_col}2="Fail"'], fill=PatternFill("solid", fgColor="FFC7CE")),
        )
        sheet.conditional_formatting.add(
            f"{status_col}2:{status_col}{sheet.max_row}",
            FormulaRule(formula=[f'{status_col}2="Blocked"'], fill=PatternFill("solid", fgColor="FFEB9C")),
        )


def _append_rows(sheet, rows, headers=HEADERS):
    sheet.append(headers)
    for row in rows:
        if isinstance(row, dict):
            sheet.append([row.get(header, "") for header in headers])
        else:
            sheet.append(row)


def _write_html(path, title, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    columns = list(rows[0]) if rows else []
    output = [
        "<!doctype html><html><head><meta charset='utf-8'>",
        f"<title>{html.escape(title)}</title>",
        "<style>body{font:14px Arial;margin:24px}table{border-collapse:collapse;width:100%}"
        "th,td{border:1px solid #ccc;padding:7px;text-align:left}th{background:#1f4e78;color:white}"
        ".Fail{background:#ffc7ce}.Pass{background:#c6efce}.Blocked{background:#ffeb9c}</style>",
        f"</head><body><h1>{html.escape(title)}</h1><table><thead><tr>",
    ]
    output.extend(f"<th>{html.escape(str(column))}</th>" for column in columns)
    output.append("</tr></thead><tbody>")
    for row in rows:
        status = html.escape(str(row.get("Status", "")))
        output.append(f"<tr class='{status}'>")
        output.extend(f"<td>{html.escape(str(row.get(column, '')))}</td>" for column in columns)
        output.append("</tr>")
    output.append("</tbody></table></body></html>")
    path.write_text("".join(output), encoding="utf-8")


def _execution_rows(selenium, selenium_sources, apm, load):
    rows = []
    for category, cases, source in (
        ("Selenium", selenium, ", ".join(selenium_sources) or "No JUnit file"),
        ("APM", apm, "apm_checks.csv"),
        ("Load Testing", load, "load_stages.csv"),
    ):
        counts = _status_counts(cases)
        rows.append({
            "Category": category,
            "Source": source,
            "Executed Cases": sum(counts[status] for status in ("Pass", "Fail")),
            "Passed": counts["Pass"],
            "Failed": counts["Fail"],
            "Blocked": counts["Blocked"],
            "Not Executed": counts["Not Executed"],
            "Notes": "Results parsed from execution files; planned checks remain Not Executed.",
        })
    backend_xml = ROOT / "Testing" / "Reports" / "backend-api-results.xml"
    if backend_xml.exists():
        cases = _read_junit(backend_xml)
        rows.append({
            "Category": "Backend API",
            "Source": backend_xml.name,
            "Executed Cases": sum(case["status"] in ("Pass", "Fail") for case in cases),
            "Passed": sum(case["status"] == "Pass" for case in cases),
            "Failed": sum(case["status"] == "Fail" for case in cases),
            "Blocked": sum(case["status"] == "Blocked" for case in cases),
            "Not Executed": 0,
            "Notes": "Existing backend API suite; isolated test database.",
        })
    appium_xml = ROOT / "Testing" / "Reports" / "appium-results.xml"
    if appium_xml.exists():
        cases = _read_junit(appium_xml)
        rows.append({
            "Category": "Appium",
            "Source": appium_xml.name,
            "Executed Cases": sum(case["status"] in ("Pass", "Fail") for case in cases),
            "Passed": sum(case["status"] == "Pass" for case in cases),
            "Failed": sum(case["status"] == "Fail" for case in cases),
            "Blocked": sum(case["status"] == "Blocked" for case in cases),
            "Not Executed": 0,
            "Notes": "Existing Android Chrome/Appium suite.",
        })
    return rows


def generate():
    REPORTS.mkdir(parents=True, exist_ok=True)
    selenium, selenium_sources = _selenium_results()
    if len(selenium) < 100:
        planned = _fallback_selenium_cases()
        known = {row["Test Case ID"] for row in selenium}
        for row in planned:
            if row["Test Case ID"] not in known:
                row["Test Case ID"] = f"PLAN-{len(selenium) + 1:03d}"
                selenium.append(row)
            if len(selenium) >= 110:
                break

    apm = _apm_cases()
    load = _load_cases()
    bug_rows = _bug_rows()
    categories = [
        ("Selenium", selenium),
        ("APM", apm),
        ("Load Testing", load),
    ]
    combined = [row for _, rows in categories for row in rows]
    overall = _status_counts(combined)
    executed = overall["Pass"] + overall["Fail"]
    pass_pct = overall["Pass"] / len(combined) if combined else 0
    fail_pct = overall["Fail"] / len(combined) if combined else 0

    workbook = Workbook()
    selenium_sheet = workbook.active
    selenium_sheet.title = "Selenium Testing"
    _append_rows(selenium_sheet, selenium)
    _style_table(selenium_sheet, HEADER_COLORS[selenium_sheet.title])

    apm_sheet = workbook.create_sheet("APM Testing")
    _append_rows(apm_sheet, apm)
    _style_table(apm_sheet, HEADER_COLORS[apm_sheet.title])

    load_sheet = workbook.create_sheet("Load Testing")
    _append_rows(load_sheet, load)
    _style_table(load_sheet, HEADER_COLORS[load_sheet.title])

    bug_sheet = workbook.create_sheet("Bug Report")
    _append_rows(
        bug_sheet,
        bug_rows,
        [
            "Bug ID", "Test Case ID", "Bug Description", "Severity", "Priority",
            "Steps to Reproduce", "Expected Result", "Actual Result", "Status",
        ],
    )
    _style_table(bug_sheet, HEADER_COLORS[bug_sheet.title])

    summary = workbook.create_sheet("Testing Summary")
    summary.append(["Urbanrise Complete Website Testing Summary", ""])
    summary.append(["Generated (UTC)", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")])
    summary.append([])
    summary.append(["Metric", "Value"])
    summary.append(["Total test cases/checks", len(combined)])
    summary.append(["Executed", executed])
    summary.append(["Passed", overall["Pass"]])
    summary.append(["Failed", overall["Fail"]])
    summary.append(["Blocked", overall["Blocked"]])
    summary.append(["Not Executed", overall["Not Executed"]])
    summary.append(["Pass percentage", pass_pct])
    summary.append(["Fail percentage", fail_pct])
    summary.append([])
    summary.append(["Category", "Pass", "Fail", "Blocked", "Not Executed"])
    for category, rows in categories:
        counts = _status_counts(rows)
        summary.append([category, counts["Pass"], counts["Fail"], counts["Blocked"], counts["Not Executed"]])
    summary["A1"].font = Font(bold=True, size=16, color="FFFFFF")
    summary["A1"].fill = PatternFill("solid", fgColor=HEADER_COLORS[summary.title])
    summary["B11"].number_format = "0.00%"
    summary["B12"].number_format = "0.00%"
    _style_table(summary, HEADER_COLORS[summary.title])
    summary["A1"].font = Font(bold=True, size=16, color="FFFFFF")
    summary["A1"].fill = PatternFill("solid", fgColor=HEADER_COLORS[summary.title])
    summary.column_dimensions["A"].width = 38
    summary.column_dimensions["B"].width = 22
    summary.column_dimensions["G"].width = 3
    summary.freeze_panes = "A4"

    pie = PieChart()
    pie.title = "Overall test status"
    pie_data = Reference(summary, min_col=2, min_row=7, max_row=10)
    pie_labels = Reference(summary, min_col=1, min_row=7, max_row=10)
    pie.add_data(pie_data, titles_from_data=False)
    pie.set_categories(pie_labels)
    pie.height = 7
    pie.width = 11
    summary.add_chart(pie, "D3")

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Results by testing category"
    chart.y_axis.title = "Number of cases"
    chart.x_axis.title = "Category"
    chart_data = Reference(summary, min_col=2, max_col=5, min_row=14, max_row=17)
    chart_categories = Reference(summary, min_col=1, min_row=15, max_row=17)
    chart.add_data(chart_data, titles_from_data=True)
    chart.set_categories(chart_categories)
    chart.height = 8
    chart.width = 16
    summary.add_chart(chart, "D18")

    execution = _execution_rows(selenium, selenium_sources, apm, load)
    execution_sheet = workbook.create_sheet("Execution Results")
    _append_rows(execution_sheet, execution, [
        "Category", "Source", "Executed Cases", "Passed", "Failed",
        "Blocked", "Not Executed", "Notes",
    ])
    _style_table(execution_sheet, HEADER_COLORS[execution_sheet.title])

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    output = OUTPUT
    try:
        workbook.save(output)
    except PermissionError:
        output = OUTPUT.with_name("Website_Complete_Testing_Report_Updated.xlsx")
        workbook.save(output)

    _write_html(REPORTS / "selenium_report.html", "Selenium Functional Results", selenium)
    _write_html(REPORTS / "apm_report.html", "APM Monitoring Results", apm)
    _write_html(REPORTS / "load_testing_report.html", "Load Testing Results", load)
    print(f"Workbook: {output}")
    print(f"Cases: Selenium={len(selenium)}, APM={len(apm)}, Load={len(load)}, total={len(combined)}")
    print(
        f"Pass={overall['Pass']}; Fail={overall['Fail']}; "
        f"Blocked={overall['Blocked']}; Not Executed={overall['Not Executed']}"
    )
    return output


if __name__ == "__main__":
    generate()
