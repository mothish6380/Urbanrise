# Urbanrise website testing

This testing project targets the existing Flask website at `http://127.0.0.1:8000`.
It does not change the website. Start the backend from the repository root in one
PowerShell terminal:

```powershell
Set-Location "project urbanrie pdd (2)\project urbanrie pdd\backend"
python main.py
```

In another terminal, from the repository root:

```powershell
python -m pip install -r Testing\requirements.txt
python -m pytest Testing\Selenium -q --junitxml=Testing\Reports\selenium-results.xml
python Testing\APM\performance_monitor.py --output Testing\Reports\apm_checks.csv
python Testing\LoadTesting\run_stages.py --duration 6
python Testing\generate_report.py
```

Outputs are written to `Testing\Reports`. The load runner only accepts localhost
targets and runs 1, 5, 10, 25, and 50 virtual users in sequence. Do not change
the safety guard to target a production host.

The frontend login/registration currently uses browser `localStorage` demo
credentials and a fake token; the Flask API separately uses OTP/JWT. Selenium
tests explicitly exercise the current browser UI behavior. Backend API security
tests can be run separately:

```powershell
Set-Location "project urbanrie pdd (2)\project urbanrie pdd\backend"
python -m pytest tests -q
```

The site has no file-upload input; staff/guest photo controls use browser camera
capture. Those upload checks are marked Blocked in the workbook. Appium/mobile
execution requires an Android emulator and Appium server and is outside this
desktop Selenium run.
