from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


OUTPUT_FILE = Path(__file__).with_name("Urbanrise_Selenium_Test_Cases.xlsx")

LOGIN_EMAILS = [
    "", " ", "admin", "admin@", "@urbanrise.com", "admin@urbanrise",
    "admin urbanrise.com", "admin@urbanrise..com", "admin@@urbanrise.com",
    "<script>@urbanrise.com",
]
LOGIN_PASSWORDS = ["", " ", "wrong", "ADMIN123", "admin123 ", "admin123<script>"]
SIGNUP_EMAILS = [
    "", " ", "invalid", "name@", "@example.com", "name@example",
    "name example.com", "name@@example.com", "name@example..com",
    "<script>@example.com",
]
SIGNUP_NAMES = ["", " ", "A", "Test User", "O'Connor", "User <script>"]
COMPLAINT_NAMES = ["", " ", "A", "Resident One", "O'Connor", "Resident <script>"]
COMPLAINT_EMAILS = [
    "", "resident", "resident@", "@example.com", "resident@example",
    "resident@example..com",
]
LOGIN_ELEMENTS = [
    ("loginEmail", "input"), ("loginPassword", "input"), ("loginBtn", "button"),
    ("forgotPasswordStep", "div"), ("signupStep", "div"), ("toggleLink", "a"),
]
COMPLAINT_ELEMENTS = [
    ("complaintForm", "form"), ("name", "input"), ("email", "input"),
    ("apt", "input"), ("category", "select"), ("desc", "textarea"),
    ("submitBtn", "button"),
]
DASHBOARD_ELEMENTS = [
    ("view-buildings", "div"), ("view-staff", "div"), ("view-attendance", "div"),
    ("view-guests", "div"), ("view-complaints", "div"), ("view-profile", "div"),
    ("changePasswordModal", "div"), ("houseModal", "div"), ("staffModal", "div"),
    ("guestPassModal", "div"), ("attendanceModal", "div"), ("complaintModal", "div"),
]
NAVIGATION_CASES = [
    ("Buildings", "view-buildings"), ("Staff Management", "view-staff"),
    ("Attendance", "view-attendance"), ("Guest Pass", "view-guests"),
    ("Complaints", "view-complaints"), ("Profile", "view-profile"),
]
VIEWPORTS = [
    (320, 568), (360, 640), (375, 667), (390, 844), (412, 915),
    (768, 1024), (820, 1180), (1024, 768), (1280, 720), (1440, 900),
]
SECURITY_PAYLOADS = [
    "<script>alert(1)</script>", "' OR '1'='1", "\" onmouseover=\"alert(1)",
    "<img src=x onerror=alert(1)>", "../../../../etc/passwd",
    "%3Cscript%3Ealert(1)%3C/script%3E", "javascript:alert(1)", "{{7*7}}",
    "${7*7}", "Robert'); DROP TABLE users;--", "\u0000", "A" * 500,
]


def add_case(rows, category, title, preconditions, steps, test_data, expected):
    rows.append({
        "Test Case ID": f"UR-{len(rows) + 1:03d}",
        "Category": category,
        "Test Case": title,
        "Preconditions": preconditions,
        "Steps": steps,
        "Test Data": test_data,
        "Expected Result": expected,
        "Status": "Not Executed",
        "Actual Result": "",
        "Remarks": "",
    })


def build_rows():
    rows = []
    for email in LOGIN_EMAILS:
        for password in LOGIN_PASSWORDS:
            if not email.strip() or not password.strip():
                expected = "Please enter both email and password."
            elif email.strip().lower() != "admin@urbanrise.com":
                expected = "Email not found. Please create an account to continue."
            else:
                expected = "Incorrect password. Please try again."
            add_case(
                rows, "Login", "Reject invalid email/password combination",
                "Open login page.", "Enter email and password; click Sign In.",
                f"Email: {email!r}; Password: {password!r}", expected,
            )

    for email in SIGNUP_EMAILS:
        for name in SIGNUP_NAMES:
            expected = (
                "Please fill in all fields."
                if not email.strip() or not name.strip()
                else "Please enter a valid email address."
            )
            add_case(
                rows, "Signup", "Reject invalid email or name",
                "Open login page and switch to Create Account.",
                "Enter signup fields; click Complete Registration.",
                f"Email: {email!r}; Name: {name!r}; Password: ValidPass1",
                expected,
            )

    for name in COMPLAINT_NAMES:
        for email in COMPLAINT_EMAILS:
            add_case(
                rows, "Complaint", "Reject missing or invalid resident identity",
                "Open complaint page.",
                "Enter resident details and complaint; submit.",
                f"Name: {name!r}; Email: {email!r}; Apartment: A-1002",
                "HTML5 validation prevents submission.",
            )

    for element_id, tag in LOGIN_ELEMENTS:
        add_case(rows, "Login UI", "Verify login page element",
                 "Open login page.", "Locate the element.",
                 f"ID: {element_id}; Tag: {tag}",
                 f"The element exists and is a <{tag}>.")

    for element_id, tag in COMPLAINT_ELEMENTS:
        add_case(rows, "Complaint UI", "Verify complaint page element",
                 "Open complaint page.", "Locate the element.",
                 f"ID: {element_id}; Tag: {tag}",
                 f"The element exists and is a <{tag}>.")

    for element_id, tag in DASHBOARD_ELEMENTS:
        add_case(rows, "Dashboard UI", "Verify dashboard element",
                 "Open dashboard page.", "Locate the element.",
                 f"ID: {element_id}; Tag: {tag}",
                 f"The element exists and is a <{tag}>.")

    for label, target_id in NAVIGATION_CASES:
        add_case(rows, "Dashboard", "Navigate to selected view",
                 "Open dashboard page.", f"Click {label}.",
                 f"Target: {target_id}", "The selected view becomes visible.")

    for width, height in VIEWPORTS:
        for page in ("login.html", "complaint.html"):
            add_case(rows, "Responsive", "Verify no horizontal overflow",
                     f"Use viewport {width}x{height}.",
                     f"Open {page}; inspect document width.",
                     f"Viewport: {width}x{height}",
                     "Page width does not exceed the viewport.")

    for payload in SECURITY_PAYLOADS:
        add_case(rows, "Security", "Reject untrusted login input",
                 "Open login page.", "Enter payload in email and password; submit.",
                 repr(payload), "No script executes; email-not-found error is shown.")

    add_case(rows, "Login", "Submit credentials using Enter",
             "Open login page.", "Enter email/password and press Enter.",
             "Email: admin@urbanrise.com; Password: wrong",
             "Incorrect password error is displayed.")
    add_case(rows, "Login", "Login with valid credentials",
             "Open login page.", "Enter valid credentials and submit.",
             "Email: admin@urbanrise.com; Password: admin123",
             "User is redirected to index.html.")
    add_case(rows, "Signup", "Reject duplicate email",
             "Open signup form.", "Enter existing email and valid details.",
             "Email: admin@urbanrise.com", "Email already registered message is displayed.")
    add_case(rows, "Signup", "Reject mismatched passwords",
             "Open signup form.", "Enter different passwords.",
             "Password: ValidPass1; Confirm: ValidPass2",
             "Passwords do not match message is displayed.")
    add_case(rows, "Complaint", "Require every field",
             "Open complaint page.", "Submit empty form.",
             "All fields empty", "HTML5 validation prevents submission.")
    add_case(rows, "Dashboard", "Open dashboard without authentication",
             "Clear local storage.", "Open index.html.",
             "No token", "Dashboard remains available for this test.")
    return rows


def style_sheet(ws):
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    ws.sheet_view.showGridLines = False
    headers = [cell.value for cell in ws[1]]
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28
    widths = [14, 18, 40, 34, 42, 55, 48, 16, 42, 30]
    for index, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(index)].width = width
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)


def main():
    rows = build_rows()
    workbook = Workbook()
    summary = workbook.active
    summary.title = "Summary"
    summary.append(["Urbanrise Selenium Test Cases", ""])
    summary.append(["Total Test Cases", len(rows)])
    summary.append(["Automation Tool", "Python + Selenium + pytest"])
    summary.append(["Target URL", "http://127.0.0.1:8000"])
    summary.append(["Generated On", "2026-12-11"])
    summary["A1"].font = Font(bold=True, size=16, color="FFFFFF")
    summary["A1"].fill = PatternFill("solid", fgColor="1F4E78")
    summary.column_dimensions["A"].width = 28
    summary.column_dimensions["B"].width = 42

    cases = workbook.create_sheet("Test Cases")
    headers = list(rows[0].keys())
    cases.append(headers)
    for row in rows:
        cases.append([row[key] for key in headers])
    style_sheet(cases)

    workbook.save(OUTPUT_FILE)
    print(f"Created {OUTPUT_FILE}")
    print(f"Test cases: {len(rows)}")


if __name__ == "__main__":
    main()
