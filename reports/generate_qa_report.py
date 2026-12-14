import csv
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_FILE = ROOT / "reports" / "Urbanrise_QA_Report.xlsx"


def parse_junit(path: Path, suite_name: str):
    rows = []
    if not path.exists():
        return rows, {"tests": 0, "passed": 0, "failed": 0, "errors": 0, "skipped": 0}

    root = ET.parse(path).getroot()
    testcases = list(root.iter("testcase"))
    for index, testcase in enumerate(testcases, 1):
        failure = testcase.find("failure")
        error = testcase.find("error")
        skipped = testcase.find("skipped")
        if failure is not None:
            status = "FAIL"
            message = failure.get("message") or (failure.text or "").strip()
        elif error is not None:
            status = "ERROR"
            message = error.get("message") or (error.text or "").strip()
        elif skipped is not None:
            status = "SKIPPED"
            message = skipped.get("message") or "Skipped"
        else:
            status = "PASS"
            message = ""

        classname = testcase.get("classname", "")
        name = testcase.get("name", "")
        rows.append([
            f"{suite_name[:3].upper()}-{index:03d}",
            suite_name,
            classname,
            name,
            status,
            float(testcase.get("time", 0) or 0),
            message[:2000],
        ])

    counts = {
        "tests": len(testcases),
        "passed": sum(row[4] == "PASS" for row in rows),
        "failed": sum(row[4] == "FAIL" for row in rows),
        "errors": sum(row[4] == "ERROR" for row in rows),
        "skipped": sum(row[4] == "SKIPPED" for row in rows),
    }
    return rows, counts


def overlay_test_results(base_rows, overlay_rows):
    replacements = {(row[2], row[3]): row for row in overlay_rows}
    return [replacements.get((row[2], row[3]), row) for row in base_rows]


def parse_locust(path: Path):
    rows = []
    if not path.exists():
        return rows, {
            "requests": 0,
            "failures": 0,
            "failure_rate": 0,
            "requests_per_second": 0,
            "average_ms": 0,
        }

    with path.open(newline="", encoding="utf-8") as stream:
        for record in csv.DictReader(stream):
            if record.get("Name") == "Aggregated":
                rows.append([
                    "LOAD-001",
                    "Load Test",
                    record.get("Name", ""),
                    int(float(record.get("Request Count", 0) or 0)),
                    int(float(record.get("Failure Count", 0) or 0)),
                    float(record.get("Median Response Time", 0) or 0),
                    float(record.get("Average Response Time", 0) or 0),
                    float(record.get("Requests/s", 0) or 0),
                    float(record.get("Failures/s", 0) or 0),
                ])
                break

    if not rows:
        return rows, {
            "requests": 0,
            "failures": 0,
            "failure_rate": 0,
            "requests_per_second": 0,
            "average_ms": 0,
        }

    request_count = rows[0][3]
    failure_count = rows[0][4]
    return rows, {
        "requests": request_count,
        "failures": failure_count,
        "failure_rate": (failure_count / request_count * 100) if request_count else 0,
        "requests_per_second": rows[0][7],
        "average_ms": rows[0][6],
    }


def style_table(sheet, widths):
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    sheet.sheet_view.showGridLines = False
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(horizontal="center", vertical="center")
    sheet.row_dimensions[1].height = 28
    for index, width in enumerate(widths, 1):
        sheet.column_dimensions[get_column_letter(index)].width = width
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)


def main():
    selenium_rows, selenium = parse_junit(
        ROOT / "reports" / "selenium-results.xml", "Selenium"
    )
    navigation_rows, _ = parse_junit(
        ROOT / "reports" / "selenium-navigation-results.xml", "Selenium"
    )
    if navigation_rows:
        selenium_rows = overlay_test_results(selenium_rows, navigation_rows)
        selenium = {
            "tests": len(selenium_rows),
            "passed": sum(row[4] == "PASS" for row in selenium_rows),
            "failed": sum(row[4] == "FAIL" for row in selenium_rows),
            "errors": sum(row[4] == "ERROR" for row in selenium_rows),
            "skipped": sum(row[4] == "SKIPPED" for row in selenium_rows),
        }
    appium_rows, appium = parse_junit(
        ROOT / "reports" / "appium-results.xml", "Appium"
    )
    load_stats_path = ROOT / "reports" / "load_updated_stats.csv"
    if not load_stats_path.exists():
        load_stats_path = ROOT / "reports" / "load_stats.csv"
    load_rows, load = parse_locust(load_stats_path)

    workbook = Workbook()
    summary = workbook.active
    summary.title = "Summary"
    overview = workbook.create_sheet("Three Tests", 0)
    overview.append(["Urbanrise - Three Test Suite Results"])
    overview.append([
        "Generated",
        datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    ])
    overview.append([])
    overview.append([
        "Test Suite", "Executed Tests", "Passed", "Failed", "Requests",
        "Failed Requests", "Failure Rate", "Average Response (ms)", "Result",
        "Details",
    ])
    overview.append([
        "Selenium", selenium["tests"], selenium["passed"],
        selenium["failed"] + selenium["errors"], "", "", "",
        "", "PASS" if selenium["tests"] > 0 and selenium["failed"] + selenium["errors"] == 0 else "FAIL",
        f"{selenium['tests']}-case suite; see Test Details for each result.",
    ])
    overview.append([
        "Appium", appium["tests"], appium["passed"],
        appium["failed"] + appium["errors"], "", "", "",
        "", "PASS" if appium["tests"] > 0 and appium["failed"] + appium["errors"] == 0 else "NOT RUN",
        "No Appium results file was available." if appium["tests"] == 0 else "See Test Details for each result.",
    ])
    overview.append([
        "Load Testing", "", "", "", load["requests"], load["failures"],
        load["failure_rate"] / 100, load["average_ms"],
        "PASS" if load["requests"] > 0 and load["failure_rate"] == 0 else ("FAIL" if load["requests"] > 0 else "NOT RUN"),
        "Locust aggregate; see Load Test for metrics.",
    ])
    overview["A1"].font = Font(bold=True, size=16, color="FFFFFF")
    overview["A1"].fill = PatternFill("solid", fgColor="1F4E78")
    style_table(overview, [20, 16, 12, 12, 14, 16, 16, 22, 14, 48])
    overview.freeze_panes = "A5"
    overview.auto_filter.ref = "A4:J7"
    for cell in overview["G"][4:]:
        cell.number_format = "0.00%"
    for row in overview.iter_rows(min_row=5, min_col=9, max_col=9):
        cell = row[0]
        if cell.value == "PASS":
            cell.fill = PatternFill("solid", fgColor="C6EFCE")
        elif cell.value == "FAIL":
            cell.fill = PatternFill("solid", fgColor="FFC7CE")
        else:
            cell.fill = PatternFill("solid", fgColor="FFEB9C")

    summary.append(["Urbanrise QA Report"])
    summary.append(["Generated", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")])
    summary.append([])
    summary.append(["Suite", "Tests", "Passed", "Failed", "Errors", "Skipped", "Requests", "Failure Rate", "Req/sec", "Average ms", "Status"])
    summary.append([
        "Selenium", selenium["tests"], selenium["passed"], selenium["failed"],
        selenium["errors"], selenium["skipped"], "", "", "", "",
        "PASS" if selenium["tests"] > 0 and selenium["failed"] + selenium["errors"] == 0 else "FAIL",
    ])
    summary.append([
        "Appium", appium["tests"], appium["passed"], appium["failed"],
        appium["errors"], appium["skipped"], "", "", "", "",
        "PASS" if appium["tests"] > 0 and appium["failed"] + appium["errors"] == 0 else "NOT RUN",
    ])
    summary.append([
        "Load Test", "", "", "", "", "", load["requests"],
        load["failure_rate"] / 100, load["requests_per_second"], load["average_ms"],
        "PASS" if load["requests"] > 0 and load["failure_rate"] == 0
        else ("FAIL" if load["requests"] > 0 else "NOT RUN"),
    ])
    summary.append([])
    summary.append(["Selenium Minimum (200+ cases)", "PASS" if selenium["tests"] >= 200 else "FAIL"])
    summary.append(["Overall Test Status", "PASS" if (
        selenium["tests"] >= 200
        and selenium["failed"] + selenium["errors"] == 0
        and (appium["tests"] == 0 or appium["failed"] + appium["errors"] == 0)
        and (load["requests"] == 0 or load["failure_rate"] == 0)
    ) else "FAIL"])
    summary["A1"].font = Font(bold=True, size=16, color="FFFFFF")
    summary["A1"].fill = PatternFill("solid", fgColor="1F4E78")
    style_table(summary, [24, 12, 12, 12, 12, 12, 14, 16, 14, 14, 14])
    summary["H7"].number_format = "0.00%"

    details = workbook.create_sheet("Test Details")
    details.append(["Test ID", "Suite", "Class", "Test", "Status", "Duration (s)", "Message"])
    for row in selenium_rows + appium_rows:
        details.append(row)
    style_table(details, [14, 14, 38, 52, 12, 14, 70])

    load_sheet = workbook.create_sheet("Load Test")
    load_sheet.append([
        "Test ID", "Suite", "Name", "Requests", "Failures", "Median ms",
        "Average ms", "Requests/s", "Failures/s",
    ])
    for row in load_rows:
        load_sheet.append(row)
    style_table(load_sheet, [14, 16, 24, 14, 14, 14, 14, 14, 14])

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    output_file = OUTPUT_FILE
    try:
        workbook.save(output_file)
    except PermissionError:
        output_file = OUTPUT_FILE.with_name("Urbanrise_QA_Report_Updated.xlsx")
        workbook.save(output_file)
    print(f"Created {output_file}")


if __name__ == "__main__":
    sys.exit(main())
