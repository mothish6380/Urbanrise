# Urbanrise Selenium tests

Run the Flask application first, then execute:

```powershell
python -m pip install -r selenium_tests\requirements.txt
python -m pytest selenium_tests --collect-only -q
python -m pytest selenium_tests -q
```

Set `URBANRISE_BASE_URL` to test a different deployment. Chrome is used in headless mode.

To create the Excel test-case sheet:

```powershell
python -m pip install openpyxl
python selenium_tests\generate_test_cases_excel.py
```

The workbook is saved as `selenium_tests\Urbanrise_Selenium_Test_Cases.xlsx`.
