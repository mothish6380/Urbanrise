import uuid

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from conftest import open_page, wait_for


def show_signup(browser):
    open_page(browser, "login.html")
    browser.find_element(By.ID, "toggleLink").click()


def fill(browser, element_id, value):
    element = browser.find_element(By.ID, element_id)
    element.clear()
    element.send_keys(value)


@pytest.mark.parametrize(
    "email,name,password,confirm,expected",
    [
        ("", "Resident", "ValidPass1", "ValidPass1", "Please fill in all fields"),
        ("bad-email", "Resident", "ValidPass1", "ValidPass1", "valid email"),
        ("resident@example..com", "Resident", "ValidPass1", "ValidPass1", "valid email"),
        ("new@example.com", "", "ValidPass1", "ValidPass1", "Please fill in all fields"),
        ("new@example.com", "Resident", "ValidPass1", "Different1", "Passwords do not match"),
    ],
)
def test_registration_validation(browser, email, name, password, confirm, expected):
    show_signup(browser)
    fill(browser, "signupEmail", email)
    fill(browser, "signupName", name)
    fill(browser, "signupPassword", password)
    fill(browser, "signupConfirmPassword", confirm)
    browser.find_element(By.ID, "signupBtn").click()
    wait_for(browser).until(
        lambda driver: expected in driver.find_element(By.ID, "errText").text
    )


def test_registration_rejects_existing_demo_admin(browser):
    show_signup(browser)
    fill(browser, "signupEmail", "admin@urbanrise.com")
    fill(browser, "signupName", "Admin")
    fill(browser, "signupPassword", "ValidPass1")
    fill(browser, "signupConfirmPassword", "ValidPass1")
    browser.find_element(By.ID, "signupBtn").click()
    wait_for(browser).until(
        lambda driver: "Email already registered"
        in driver.find_element(By.ID, "errText").text
    )


def test_registration_stores_new_demo_user(browser):
    email = f"qa-{uuid.uuid4().hex[:8]}@example.com"
    show_signup(browser)
    fill(browser, "signupEmail", email)
    fill(browser, "signupName", "QA Resident")
    fill(browser, "signupPassword", "ValidPass1")
    fill(browser, "signupConfirmPassword", "ValidPass1")
    browser.find_element(By.ID, "signupBtn").click()
    wait_for(browser).until(
        lambda driver: any(
            user["username"] == email
            for user in driver.execute_script(
                "return JSON.parse(localStorage.getItem('users'))"
            )
        )
    )
