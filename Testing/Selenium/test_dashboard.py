import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from conftest import open_page, wait_for


NAVIGATION = [
    ("Buildings", "view-buildings"),
    ("Staff Management", "view-staff"),
    ("Attendance", "view-attendance"),
    ("Guest Pass", "view-guests"),
    ("Complaints", "view-complaints"),
    ("Profile", "view-profile"),
]


@pytest.mark.parametrize("label,target_id", NAVIGATION)
def test_dashboard_navigation(browser, label, target_id):
    open_page(browser, "index.html", authenticated=True)
    wait_for(browser).until(
        EC.invisibility_of_element_located((By.ID, "splashScreen"))
    )
    browser.find_element(By.LINK_TEXT, label).click()
    wait_for(browser).until(
        lambda driver: driver.find_element(By.ID, target_id).is_displayed()
    )


@pytest.mark.parametrize(
    "element_id",
    [
        "view-buildings", "view-staff", "view-attendance", "view-guests",
        "view-complaints", "view-profile", "mainSearch", "blocksContainer",
        "staffDirectoryGrid", "guestPassBody", "complaintsTableBody",
    ],
)
def test_dashboard_feature_elements_exist(browser, element_id):
    open_page(browser, "index.html", authenticated=True)
    wait_for(browser).until(
        EC.invisibility_of_element_located((By.ID, "splashScreen"))
    )
    assert browser.find_element(By.ID, element_id)


def test_building_search_filters_dashboard_results(browser):
    open_page(browser, "index.html", authenticated=True)
    wait_for(browser).until(
        EC.invisibility_of_element_located((By.ID, "splashScreen"))
    )
    search = browser.find_element(By.ID, "mainSearch")
    search.send_keys("Block A")
    wait_for(browser).until(
        lambda driver: "Block A"
        in driver.find_element(By.ID, "blocksContainer").text
    )


def test_staff_search_control_is_available(browser):
    open_page(browser, "index.html", authenticated=True)
    wait_for(browser).until(
        EC.invisibility_of_element_located((By.ID, "splashScreen"))
    )
    browser.find_element(By.LINK_TEXT, "Staff Management").click()
    field = wait_for(browser).until(
        EC.visibility_of_element_located((By.ID, "staffDirSearch"))
    )
    field.send_keys("Security")
    assert field.get_attribute("value") == "Security"
