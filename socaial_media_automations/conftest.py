import logging
import os
import time
from datetime import datetime

import pytest

from utils.driver_factory import DriverFactory
from utils.loggers import (
    log_info, log_warning, log_error,
    log_test_start, log_test_end,
    log_app_launch, log_blocking_result,
    log_failure_reason, log_screenshot,
    get_logger
)

# =========================================================
# CONFTEST LOGGER
# =========================================================

logger = get_logger("conftest")

# =========================================================
# ENSURE OUTPUT DIRS EXIST
# =========================================================

os.makedirs("screenshots", exist_ok=True)
os.makedirs("reports", exist_ok=True)


# =========================================================
# DRIVER FIXTURE (original — preserved exactly)
# =========================================================

@pytest.fixture(scope="function")
def driver(request):

    app_package = request.param

    driver = DriverFactory.create_driver(
        app_package
    )

    yield driver

    try:
        driver.quit()
    except:
        pass


# =========================================================
# pytest-html REPORT ENHANCEMENT HOOKS
# =========================================================

def pytest_configure(config):
    """Attach extra metadata to the pytest-html report."""
    config._metadata = getattr(config, "_metadata", {})
    config._metadata["Framework"] = "Appium + Pytest"
    config._metadata["Report Generated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    config._metadata["Log File"] = "reports/runtime.log"


def pytest_runtest_setup(item):
    """Log test start before each test."""
    app_package = ""
    if hasattr(item, "callspec") and item.callspec.params.get("driver"):
        app_package = item.callspec.params["driver"]

    log_test_start(item.name, app_package)


def pytest_runtest_teardown(item, nextitem):
    """Log test end after each test."""
    log_info(f"Test teardown: {item.name}")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Capture logs and screenshots on failure for pytest-html.
    Inject blocking status, timestamps, and validation summary
    into the HTML report's extras section.
    """
    outcome = yield
    report = outcome.get_result()

    # Only act on the call phase (not setup/teardown)
    if call.when != "call":
        return

    # Pull in pytest-html extras if available
    extras = getattr(report, "extras", [])

    try:
        import pytest_html
        has_html_plugin = True
    except ImportError:
        has_html_plugin = False

    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # -------------------------------------------------------
    # Determine blocking state from test outcome + name
    # -------------------------------------------------------
    blocking_status = "Unknown"
    app_name = item.name

    if report.failed:
        blocking_status = "Blocked on layer 7"
        log_error(f"Blocked on layer 7")
        log_failure_reason(f"Test FAILED: {item.name}")

        # Screenshot on failure
        driver_obj = item.funcargs.get("driver")
        if driver_obj:
            try:
                screenshot_name = f"FAIL_{item.name}_{int(time.time())}"
                screenshot_path = f"screenshots/{screenshot_name}.png"
                driver_obj.save_screenshot(screenshot_path)
                log_screenshot(screenshot_path)
                log_info(f"Failure screenshot saved: {screenshot_path}")

                if has_html_plugin:
                    extras.append(
                        pytest_html.extras.image(screenshot_path)
                    )
            except Exception as e:
                log_warning(f"Could not capture failure screenshot: {e}")

    elif report.passed:
        blocking_status = "Unblocked"
        log_info("Unblocked")

    # -------------------------------------------------------
    # Inject HTML extras — validation summary table
    # -------------------------------------------------------
    if has_html_plugin:
        status_color = "#c0392b" if report.failed else "#27ae60"

        summary_html = f"""
        <div style="font-family:monospace; font-size:13px; margin:8px 0;
                    border:1px solid #ddd; border-radius:4px; overflow:hidden;">
          <table style="width:100%; border-collapse:collapse;">
            <tr style="background:#2c3e50; color:white;">
              <th colspan="2" style="padding:8px 12px; text-align:left;">
                &#128202; Execution Summary
              </th>
            </tr>
            <tr>
              <td style="padding:6px 12px; border-bottom:1px solid #eee; width:40%;">
                <b>Test</b>
              </td>
              <td style="padding:6px 12px; border-bottom:1px solid #eee;">
                {item.name}
              </td>
            </tr>
            <tr>
              <td style="padding:6px 12px; border-bottom:1px solid #eee;"><b>Timestamp</b></td>
              <td style="padding:6px 12px; border-bottom:1px solid #eee;">{ts}</td>
            </tr>
            <tr>
              <td style="padding:6px 12px; border-bottom:1px solid #eee;"><b>Status</b></td>
              <td style="padding:6px 12px; border-bottom:1px solid #eee;">
                {'&#10060; FAILED' if report.failed else '&#9989; PASSED'}
              </td>
            </tr>
            <tr>
              <td style="padding:6px 12px; border-bottom:1px solid #eee;">
                <b>Blocking Status</b>
              </td>
              <td style="padding:6px 12px; border-bottom:1px solid #eee;
                         color:{status_color}; font-weight:bold;">
                {blocking_status}
              </td>
            </tr>
            <tr>
              <td style="padding:6px 12px; border-bottom:1px solid #eee;">
                <b>App Loading</b>
              </td>
              <td style="padding:6px 12px; border-bottom:1px solid #eee;">
                {'&#10060; Failed / Blocked' if report.failed else '&#9989; Loaded successfully'}
              </td>
            </tr>
            <tr>
              <td style="padding:6px 12px;"><b>Duration</b></td>
              <td style="padding:6px 12px;">{report.duration:.2f}s</td>
            </tr>
          </table>
        </div>
        """
        extras.append(pytest_html.extras.html(summary_html))

        # Attach runtime log tail
        try:
            log_file = "reports/runtime.log"
            if os.path.exists(log_file):
                with open(log_file, "r", encoding="utf-8", errors="replace") as f:
                    lines = f.readlines()
                # Show last 60 lines relevant to this test
                tail = "".join(lines[-60:])
                log_html = f"""
                <details style="margin:6px 0;">
                  <summary style="cursor:pointer; font-weight:bold;
                                  font-family:monospace; padding:4px 8px;
                                  background:#ecf0f1; border-radius:3px;">
                    &#128196; Runtime Logs (last 60 lines)
                  </summary>
                  <pre style="background:#1e1e1e; color:#d4d4d4;
                              padding:10px; font-size:11px; overflow-x:auto;
                              border-radius:0 0 4px 4px; max-height:400px;
                              overflow-y:auto; white-space:pre-wrap;">{tail}</pre>
                </details>
                """
                extras.append(pytest_html.extras.html(log_html))
        except Exception as e:
            log_warning(f"Could not attach runtime log to report: {e}")

    report.extras = extras


def pytest_html_report_title(report):
    """Custom report title."""
    report.title = "Mobile Automation — Blocking Detection Report"
