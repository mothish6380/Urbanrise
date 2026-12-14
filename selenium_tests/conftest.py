import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


BASE_URL = os.getenv("URBANRISE_BASE_URL", "http://127.0.0.1:8000")


@pytest.fixture(scope="session")
def browser():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(30)
    yield driver
    driver.quit()


def open_page(browser, path):
    browser.get(BASE_URL)
    browser.execute_script(
        """
        window.localStorage.clear();
        window.localStorage.setItem(
            'users',
            JSON.stringify([{username: 'admin@urbanrise.com',
                             password: 'admin123',
                             name: 'Admin',
                             phone: ''}])
        );
        window.localStorage.setItem('token', 'ui-test-token');
        window.localStorage.setItem('role', 'admin');
        window.localStorage.setItem('username', 'admin@urbanrise.com');
        window.localStorage.setItem('fullname', 'Admin');
        """
    )
    browser.get(f"{BASE_URL}/{path}")
    assert browser.current_url.startswith(BASE_URL)
