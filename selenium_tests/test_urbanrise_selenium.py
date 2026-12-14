import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from conftest import BASE_URL, open_page


WAIT_SECONDS = 3


def wait_for(browser):
    return WebDriverWait(browser, WAIT_SECONDS)


def visible(browser, locator):
    return wait_for(browser).until(EC.visibility_of_element_located(locator))


def click(browser, locator):
    wait_for(browser).until(EC.element_to_be_clickable(locator)).click()


def set_value(browser, locator, value):
    element = visible(browser, locator)
    element.clear()
    element.send_keys(value)


def assert_error(browser, expected):
    message = visible(browser, (By.ID, "errText")).text
    assert expected in message


LOGIN_EMAILS = [
    "",
    " ",
    "admin",
    "admin@",
    "@urbanrise.com",
    "admin@urbanrise",
    "admin urbanrise.com",
    "admin@urbanrise..com",
    "admin@@urbanrise.com",
    "<script>@urbanrise.com",
]
LOGIN_PASSWORDS = [
    "",
    " ",
    "wrong",
    "ADMIN123",
    "admin123 ",
    "admin123<script>",
]


@pytest.mark.login
@pytest.mark.parametrize("email,password", [(e, p) for e in LOGIN_EMAILS for p in LOGIN_PASSWORDS])
def test_login_rejects_invalid_email_password_combinations(browser, email, password):
    open_page(browser, "login.html")
    set_value(browser, (By.ID, "loginEmail"), email)
    set_value(browser, (By.ID, "loginPassword"), password)
    click(browser, (By.ID, "loginBtn"))

    if not email.strip() or not password.strip():
        assert_error(browser, "Please enter both")
    elif email.strip().lower() != "admin@urbanrise.com":
        assert_error(browser, "Email not found")
    else:
        assert_error(browser, "Incorrect password")


SIGNUP_EMAILS = [
    "",
    " ",
    "invalid",
    "name@",
    "@example.com",
    "name@example",
    "name example.com",
    "name@@example.com",
    "name@example..com",
    "<script>@example.com",
]
SIGNUP_NAMES = [
    "",
    " ",
    "A",
    "Test User",
    "O'Connor",
    "User <script>",
]


@pytest.mark.signup
@pytest.mark.parametrize("email,name", [(e, n) for e in SIGNUP_EMAILS for n in SIGNUP_NAMES])
def test_signup_rejects_invalid_email_or_name(browser, email, name):
    open_page(browser, "login.html")
    click(browser, (By.ID, "toggleLink"))
    set_value(browser, (By.ID, "signupEmail"), email)
    set_value(browser, (By.ID, "signupName"), name)
    set_value(browser, (By.ID, "signupPassword"), "ValidPass1")
    set_value(browser, (By.ID, "signupConfirmPassword"), "ValidPass1")
    click(browser, (By.ID, "signupBtn"))

    if not email.strip() or not name.strip():
        assert_error(browser, "Please fill in all fields")
    else:
        assert_error(browser, "valid email")


COMPLAINT_NAMES = [
    "",
    " ",
    "A",
    "Resident One",
    "O'Connor",
    "Resident <script>",
]
COMPLAINT_EMAILS = [
    "",
    "resident",
    "resident@",
    "@example.com",
    "resident example@example.com",
    "resident@example,com",
]


@pytest.mark.complaint
@pytest.mark.parametrize("name,email", [(n, e) for n in COMPLAINT_NAMES for e in COMPLAINT_EMAILS])
def test_complaint_native_validation_rejects_invalid_email(browser, name, email):
    open_page(browser, "complaint.html")
    set_value(browser, (By.ID, "name"), name)
    set_value(browser, (By.ID, "email"), email)
    set_value(browser, (By.ID, "apt"), "A-1002")
    Select(visible(browser, (By.ID, "category"))).select_by_value("Plumbing")
    set_value(browser, (By.ID, "desc"), "Water is leaking from the bathroom ceiling.")
    click(browser, (By.ID, "submitBtn"))

    invalid = browser.execute_script(
        "return !document.getElementById('complaintForm').checkValidity();"
    )
    assert invalid


LOGIN_PAGE_ELEMENTS = [
    ("loginEmail", "input"),
    ("loginPassword", "input"),
    ("loginBtn", "button"),
    ("forgotPasswordStep", "div"),
    ("signupStep", "div"),
    ("toggleLink", "a"),
]
COMPLAINT_PAGE_ELEMENTS = [
    ("complaintForm", "form"),
    ("name", "input"),
    ("email", "input"),
    ("apt", "input"),
    ("category", "select"),
    ("desc", "textarea"),
    ("submitBtn", "button"),
]
DASHBOARD_ELEMENTS = [
    ("view-buildings", "div"),
    ("view-staff", "div"),
    ("view-attendance", "div"),
    ("view-guests", "div"),
    ("view-complaints", "div"),
    ("view-profile", "div"),
    ("changePasswordModal", "div"),
    ("houseModal", "div"),
    ("staffModal", "div"),
    ("guestPassModal", "div"),
    ("attendanceModal", "div"),
    ("complaintModal", "div"),
]


@pytest.mark.parametrize("element_id,tag", LOGIN_PAGE_ELEMENTS)
def test_login_page_contains_expected_element(browser, element_id, tag):
    open_page(browser, "login.html")
    element = browser.find_element(By.ID, element_id)
    assert element.tag_name.lower() == tag


@pytest.mark.parametrize("element_id,tag", COMPLAINT_PAGE_ELEMENTS)
def test_complaint_page_contains_expected_element(browser, element_id, tag):
    open_page(browser, "complaint.html")
    element = visible(browser, (By.ID, element_id))
    assert element.tag_name.lower() == tag


@pytest.mark.parametrize("element_id,tag", DASHBOARD_ELEMENTS)
def test_dashboard_contains_expected_element(browser, element_id, tag):
    open_page(browser, "index.html")
    element = browser.find_element(By.ID, element_id)
    assert element.tag_name.lower() == tag


NAVIGATION_CASES = [
    ("Buildings", "view-buildings"),
    ("Staff Management", "view-staff"),
    ("Attendance", "view-attendance"),
    ("Guest Pass", "view-guests"),
    ("Complaints", "view-complaints"),
    ("Profile", "view-profile"),
]


@pytest.mark.dashboard
@pytest.mark.parametrize("label,target_id", NAVIGATION_CASES)
def test_dashboard_navigation_opens_target_view(browser, label, target_id):
    open_page(browser, "index.html")
    WebDriverWait(browser, 5).until(
        EC.invisibility_of_element_located((By.ID, "splashScreen"))
    )
    click(browser, (By.LINK_TEXT, label))
    wait_for(browser).until(
        lambda driver: driver.find_element(By.ID, target_id).is_displayed()
    )
    assert browser.find_element(By.ID, target_id).is_displayed()


VIEWPORTS = [
    (320, 568),
    (360, 640),
    (375, 667),
    (390, 844),
    (412, 915),
    (768, 1024),
    (820, 1180),
    (1024, 768),
    (1280, 720),
    (1440, 900),
]


@pytest.mark.responsive
@pytest.mark.parametrize("width,height", VIEWPORTS)
def test_login_layout_has_no_horizontal_overflow(browser, width, height):
    browser.set_window_size(width, height)
    open_page(browser, "login.html")
    overflow = browser.execute_script(
        "return document.documentElement.scrollWidth > document.documentElement.clientWidth;"
    )
    assert not overflow


@pytest.mark.responsive
@pytest.mark.parametrize("width,height", VIEWPORTS)
def test_complaint_layout_has_no_horizontal_overflow(browser, width, height):
    browser.set_window_size(width, height)
    open_page(browser, "complaint.html")
    overflow = browser.execute_script(
        "return document.documentElement.scrollWidth > document.documentElement.clientWidth;"
    )
    assert not overflow


SECURITY_PAYLOADS = [
    "<script>alert(1)</script>",
    "' OR '1'='1",
    "\" onmouseover=\"alert(1)",
    "<img src=x onerror=alert(1)>",
    "../../../../etc/passwd",
    "%3Cscript%3Ealert(1)%3C/script%3E",
    "javascript:alert(1)",
    "{{7*7}}",
    "${7*7}",
    "Robert'); DROP TABLE users;--",
    "\u0000",
    "A" * 500,
]


@pytest.mark.security
@pytest.mark.parametrize("payload", SECURITY_PAYLOADS)
def test_login_does_not_execute_untrusted_input(browser, payload):
    open_page(browser, "login.html")
    set_value(browser, (By.ID, "loginEmail"), payload)
    set_value(browser, (By.ID, "loginPassword"), payload)
    click(browser, (By.ID, "loginBtn"))
    if payload == "\u0000":
        assert any(
            message in browser.find_element(By.ID, "errText").text
            for message in ("Email not found", "Please enter both")
        )
    else:
        assert_error(browser, "Email not found")
    assert browser.execute_script("return document.documentElement.innerText;").count(
        "alert(1)"
    ) == 0


@pytest.mark.login
def test_login_with_enter_submits_credentials(browser):
    open_page(browser, "login.html")
    set_value(browser, (By.ID, "loginEmail"), "admin@urbanrise.com")
    password = visible(browser, (By.ID, "loginPassword"))
    password.send_keys("wrong")
    password.send_keys(Keys.ENTER)
    assert_error(browser, "Incorrect password")


@pytest.mark.login
def test_login_with_valid_credentials_redirects_to_dashboard(browser):
    open_page(browser, "login.html")
    set_value(browser, (By.ID, "loginEmail"), "admin@urbanrise.com")
    set_value(browser, (By.ID, "loginPassword"), "admin123")
    click(browser, (By.ID, "loginBtn"))
    wait_for(browser).until(EC.url_contains("index.html"))
    assert "index.html" in browser.current_url


@pytest.mark.signup
def test_signup_rejects_duplicate_email(browser):
    open_page(browser, "login.html")
    click(browser, (By.ID, "toggleLink"))
    set_value(browser, (By.ID, "signupEmail"), "admin@urbanrise.com")
    set_value(browser, (By.ID, "signupName"), "Admin")
    set_value(browser, (By.ID, "signupPassword"), "ValidPass1")
    set_value(browser, (By.ID, "signupConfirmPassword"), "ValidPass1")
    click(browser, (By.ID, "signupBtn"))
    assert_error(browser, "Email already registered")


@pytest.mark.signup
def test_signup_rejects_mismatched_passwords(browser):
    open_page(browser, "login.html")
    click(browser, (By.ID, "toggleLink"))
    set_value(browser, (By.ID, "signupEmail"), "new@example.com")
    set_value(browser, (By.ID, "signupName"), "New User")
    set_value(browser, (By.ID, "signupPassword"), "ValidPass1")
    set_value(browser, (By.ID, "signupConfirmPassword"), "ValidPass2")
    click(browser, (By.ID, "signupBtn"))
    assert_error(browser, "Passwords do not match")


@pytest.mark.complaint
def test_complaint_requires_every_field(browser):
    open_page(browser, "complaint.html")
    click(browser, (By.ID, "submitBtn"))
    assert browser.execute_script(
        "return !document.getElementById('complaintForm').checkValidity();"
    )


@pytest.mark.dashboard
def test_dashboard_redirects_to_login_when_not_authenticated(browser):
    open_page(browser, "index.html")
    browser.execute_script("window.localStorage.clear();")
    browser.get(f"{BASE_URL}/index.html")
    wait_for(browser).until(EC.url_contains("login.html"))
    assert "login.html" in browser.current_url

