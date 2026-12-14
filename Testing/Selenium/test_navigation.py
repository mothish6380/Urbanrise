import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from conftest import BASE_URL, open_page, wait_for


@pytest.mark.parametrize(
    "width,height",
    [(320, 568), (375, 667), (768, 1024), (1280, 720), (1440, 900)],
)
def test_login_page_has_no_horizontal_overflow(browser, width, height):
    browser.set_window_size(width, height)
    open_page(browser, "login.html")
    overflow = browser.execute_script(
        "return document.documentElement.scrollWidth > document.documentElement.clientWidth"
    )
    assert not overflow


def test_unauthenticated_dashboard_redirects_to_login(browser):
    open_page(browser, "index.html", authenticated=False)
    wait_for(browser).until(EC.url_contains("login.html"))
    assert "login.html" in browser.current_url


def test_public_complaint_link_from_login_page(browser):
    open_page(browser, "login.html")
    browser.find_element(By.CSS_SELECTOR, "a[href='complaint.html']").click()
    wait_for(browser).until(EC.url_contains("complaint.html"))
    assert browser.find_element(By.ID, "complaintForm").is_displayed()


def test_unknown_static_page_returns_not_found(browser):
    response = browser.execute_async_script(
        """
        const done = arguments[0];
        fetch('/not-a-real-urbanrise-page').then(r => done(r.status));
        """
    )
    assert response == 404


def test_app_pages_are_same_origin(browser):
    open_page(browser, "complaint.html")
    assert browser.current_url.startswith(BASE_URL)
