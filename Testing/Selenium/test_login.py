import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC

from conftest import open_page, wait_for


def fill(browser, element_id, value):
    element = browser.find_element(By.ID, element_id)
    element.clear()
    element.send_keys(value)


@pytest.mark.parametrize(
    "email,password,message",
    [
        ("", "", "Please enter both"),
        ("admin@urbanrise.com", "", "Please enter both"),
        ("", "admin123", "Please enter both"),
        ("unknown@example.com", "admin123", "Email not found"),
        ("admin@urbanrise.com", "wrong", "Incorrect password"),
    ],
)
def test_login_rejects_invalid_credentials(browser, email, password, message):
    open_page(browser, "login.html")
    fill(browser, "loginEmail", email)
    fill(browser, "loginPassword", password)
    browser.find_element(By.ID, "loginBtn").click()
    wait_for(browser).until(
        lambda driver: message in driver.find_element(By.ID, "errText").text
    )


def test_demo_admin_login_redirects_to_dashboard(browser):
    open_page(browser, "login.html")
    fill(browser, "loginEmail", "admin@urbanrise.com")
    fill(browser, "loginPassword", "admin123")
    browser.find_element(By.ID, "loginBtn").click()
    wait_for(browser).until(EC.url_contains("index.html"))
    assert "index.html" in browser.current_url


def test_login_accepts_enter_key(browser):
    open_page(browser, "login.html")
    fill(browser, "loginEmail", "admin@urbanrise.com")
    password = browser.find_element(By.ID, "loginPassword")
    password.send_keys("incorrect")
    password.send_keys(Keys.ENTER)
    wait_for(browser).until(
        lambda driver: "Incorrect password"
        in driver.find_element(By.ID, "errText").text
    )


def test_forgot_password_view_can_return_to_login(browser):
    open_page(browser, "login.html")
    link = wait_for(browser).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "a[onclick='showForgotPassword()']"))
    )
    link.click()
    wait_for(browser).until(
        EC.visibility_of_element_located((By.ID, "forgotPasswordStep"))
    )
    browser.find_element(
        By.XPATH, "//button[contains(., 'Back to Login')]"
    ).click()
    wait_for(browser).until(
        EC.visibility_of_element_located((By.ID, "loginStep"))
    )


def test_login_page_has_required_controls(browser):
    open_page(browser, "login.html")
    for element_id in ("loginEmail", "loginPassword", "loginBtn", "toggleLink"):
        wait_for(browser).until(
            EC.visibility_of_element_located((By.ID, element_id))
        )


def test_logout_clears_session_and_returns_to_login(browser):
    open_page(browser, "index.html", authenticated=True)
    wait_for(browser).until(
        EC.invisibility_of_element_located((By.ID, "splashScreen"))
    )
    browser.find_element(By.CSS_SELECTOR, "button[onclick='logout()']").click()
    wait_for(browser).until(EC.url_contains("login.html"))
    assert browser.execute_script("return localStorage.getItem('token')") is None
