import json
import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait


BASE_URL = os.getenv("URBANRISE_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
WAIT_SECONDS = 8


@pytest.fixture(scope="session")
def browser():
    options = Options()
    if os.getenv("SELENIUM_HEADLESS", "1") != "0":
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(30)
    yield driver
    driver.quit()


def open_page(browser, filename, authenticated=False):
    browser.get(f"{BASE_URL}/login.html")
    users = [{
        "username": "admin@urbanrise.com",
        "password": "admin123",
        "name": "Admin",
        "phone": "",
    }]
    browser.execute_script(
        "window.localStorage.clear();"
        "window.localStorage.setItem('users', arguments[0]);"
        "window.localStorage.setItem('role', 'admin');"
        "window.localStorage.setItem('username', 'admin@urbanrise.com');"
        "window.localStorage.setItem('fullname', 'Admin');"
        "if (arguments[1]) window.localStorage.setItem('token', 'ui-test-token');",
        json.dumps(users),
        authenticated,
    )
    browser.get(f"{BASE_URL}/{filename}")
    assert browser.current_url.startswith(BASE_URL)
    return browser


def wait_for(browser):
    return WebDriverWait(browser, WAIT_SECONDS)
