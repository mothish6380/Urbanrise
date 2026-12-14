import os

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


BASE_URL = os.getenv("URBANRISE_BASE_URL", "http://10.0.2.2:8000")


@pytest.fixture(scope="module")
def driver():
    options = UiAutomator2Options()
    options.set_capability("platformName", "Android")
    options.set_capability("automationName", "UiAutomator2")
    options.set_capability("deviceName", "Android Emulator")
    options.set_capability("browserName", "Chrome")
    options.set_capability("chromedriverAutodownload", True)
    options.set_capability("newCommandTimeout", 120)
    options.set_capability("noReset", True)

    browser = webdriver.Remote(
        os.getenv("APPIUM_URL", "http://127.0.0.1:4723/wd/hub"),
        options=options,
    )
    yield browser
    browser.quit()


def wait_for(driver):
    return WebDriverWait(driver, 15)


def test_mobile_login_page_loads(driver):
    driver.get(f"{BASE_URL}/login.html")
    title = wait_for(driver).until(
        EC.visibility_of_element_located((AppiumBy.ID, "loginEmail"))
    )
    assert title.is_displayed()
    assert "URBANRISE" in driver.page_source


def test_mobile_login_rejects_empty_credentials(driver):
    driver.get(f"{BASE_URL}/login.html")
    wait_for(driver).until(
        EC.element_to_be_clickable((AppiumBy.ID, "loginBtn"))
    ).click()
    message = wait_for(driver).until(
        EC.visibility_of_element_located((AppiumBy.ID, "errText"))
    )
    assert "Please enter both email and password" in message.text


def test_mobile_complaint_page_loads(driver):
    driver.get(f"{BASE_URL}/complaint.html")
    complaint_form = wait_for(driver).until(
        EC.visibility_of_element_located((AppiumBy.ID, "complaintForm"))
    )
    assert complaint_form.is_displayed()
    assert "Submit a Complaint" in driver.page_source
