import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from conftest import open_page, wait_for


@pytest.mark.parametrize(
    "field_id,value",
    [
        ("name", ""),
        ("email", ""),
        ("email", "not-an-email"),
        ("apt", ""),
        ("desc", ""),
    ],
)
def test_public_complaint_form_rejects_missing_or_invalid_fields(
    browser, field_id, value
):
    open_page(browser, "complaint.html")
    element = browser.find_element(By.ID, field_id)
    element.clear()
    if value:
        element.send_keys(value)
    form_valid = browser.execute_script(
        "return document.getElementById('complaintForm').checkValidity()"
    )
    assert not form_valid


def test_public_complaint_form_has_category_options(browser):
    open_page(browser, "complaint.html")
    options = browser.find_elements(By.CSS_SELECTOR, "#category option")
    assert {option.get_attribute("value") for option in options} >= {
        "Plumbing", "Electrical", "Carpentry", "Other"
    }


def test_staff_add_modal_opens_and_closes(browser):
    open_page(browser, "index.html", authenticated=True)
    wait_for(browser).until(
        lambda driver: driver.execute_script(
            "return !document.getElementById('splashScreen')"
        )
    )
    browser.execute_script("openAddStaffModal()")
    modal = browser.find_element(By.ID, "staffModal")
    assert "active" in modal.get_attribute("class")
    browser.execute_script("closeStaffModal()")
    assert "active" not in modal.get_attribute("class")


def test_file_upload_is_not_present_camera_capture_is_available(browser):
    open_page(browser, "index.html", authenticated=True)
    wait_for(browser).until(
        lambda driver: driver.execute_script(
            "return !document.getElementById('splashScreen')"
        )
    )
    assert not browser.find_elements(By.CSS_SELECTOR, "input[type='file']")
    assert browser.find_element(By.ID, "captureBtn")


def test_profile_rejects_blank_full_name(browser):
    open_page(browser, "index.html", authenticated=True)
    wait_for(browser).until(
        lambda driver: driver.execute_script(
            "return !document.getElementById('splashScreen')"
        )
    )
    browser.execute_script("navigate('profile', null)")
    wait_for(browser).until(
        EC.visibility_of_element_located((By.ID, "view-profile"))
    )
    name = wait_for(browser).until(
        EC.visibility_of_element_located((By.ID, "editProfileName"))
    )
    wait_for(browser).until(
        lambda driver: name.get_attribute("value") == "Admin"
    )
    name.clear()
    wait_for(browser).until(lambda driver: name.get_attribute("value") == "")
    browser.find_element(
        By.CSS_SELECTOR, "#view-profile button[onclick='saveProfileEdits()']"
    ).click()
    wait_for(browser).until(
        lambda driver: "Full name is required"
        in driver.find_element(By.ID, "profileEditMsg").text
    )
