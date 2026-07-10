import logging
import os
import time
import base64
from datetime import datetime

import pytest

from utils.driver_factory import DriverFactory
from utils.loggers import (
    log_info,
    log_warning,
    log_error,
    log_test_start,
    log_test_end,
    log_app_launch,
    log_blocking_result,
    log_failure_reason,
    log_screenshot,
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
# DRIVER FIXTURE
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

    except Exception as e:

        log_warning(
            f"Driver quit failed: {e}"
        )


# =========================================================
# PYTEST CONFIG
# =========================================================

def pytest_configure(config):
    """
    Attach metadata to pytest-html report.
    """

    config._metadata = getattr(
        config,
        "_metadata",
        {}
    )

    config._metadata["Framework"] = "Appium + Pytest"
    config._metadata["Execution"] = "Mobile Automation"
    config._metadata["Validation Type"] = "Layer 7 Blocking Detection"
    config._metadata["Generated"] = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )


# =========================================================
# TEST START
# =========================================================

def pytest_runtest_setup(item):
    """
    Log test start.
    """

    app_package = "Unknown"

    if hasattr(item, "callspec"):

        if item.callspec.params.get("driver"):

            app_package = item.callspec.params["driver"]

    log_test_start(
        item.name,
        app_package
    )


# =========================================================
# TEST END
# =========================================================

def pytest_runtest_teardown(item, nextitem):
    """
    Log test teardown.
    """

    log_info(
        f"Test completed: {item.name}"
    )


# =========================================================
# HTML REPORT + SCREENSHOTS + LOGS
# =========================================================

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield

    report = outcome.get_result()

    # =====================================================
    # ONLY EXECUTE DURING TEST CALL
    # =====================================================

    if report.when != "call":

        return

    extras = getattr(
        report,
        "extras",
        []
    )

    try:

        import pytest_html

        has_html_plugin = True

    except ImportError:

        has_html_plugin = False

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    blocking_status = "Unknown"

    driver_obj = item.funcargs.get(
        "driver",
        None
    )

    # =====================================================
    # TEST FAILED
    # =====================================================

    if report.failed:

        blocking_status = "Blocked on Layer 7"

        log_error(
            f"Application blocked: {item.name}"
        )

        log_failure_reason(
            f"Test failed: {item.name}"
        )

        # =================================================
        # CAPTURE FAILURE SCREENSHOT
        # =================================================

        if driver_obj:

            try:

                screenshot_name = (
                    f"FAIL_{item.name}_{int(time.time())}.png"
                )

                screenshot_path = os.path.join(
                    "screenshots",
                    screenshot_name
                )

                driver_obj.save_screenshot(
                    screenshot_path
                )

                log_screenshot(
                    screenshot_path
                )

                log_info(
                    f"Screenshot captured: {screenshot_path}"
                )

                # =============================================
                # EMBED SCREENSHOT INTO HTML REPORT
                # =============================================

                if has_html_plugin:

                    with open(
                        screenshot_path,
                        "rb"
                    ) as image_file:

                        encoded_image = base64.b64encode(
                            image_file.read()
                        ).decode("utf-8")

                    image_html = f"""
                    <div style="
                        margin-top:15px;
                        margin-bottom:15px;
                    ">

                        <h3 style="
                            font-family:Arial;
                            color:#c0392b;
                        ">
                            Failure Screenshot
                        </h3>

                        <img
                            src="data:image/png;base64,{encoded_image}"
                            alt="screenshot"
                            style="
                                width:300px;
                                border:2px solid #ddd;
                                border-radius:8px;
                                box-shadow:0 2px 8px rgba(0,0,0,0.2);
                            "
                        />

                    </div>
                    """

                    extras.append(
                        pytest_html.extras.html(
                            image_html
                        )
                    )

            except Exception as e:

                log_warning(
                    f"Could not capture screenshot: {e}"
                )

    # =====================================================
    # TEST PASSED
    # =====================================================

    elif report.passed:

        blocking_status = "Unblocked"

        log_info(
            f"Application accessible: {item.name}"
        )

        # =================================================
        # OPTIONAL PASS SCREENSHOT
        # =================================================

        if driver_obj:

            try:

                screenshot_name = (
                    f"PASS_{item.name}_{int(time.time())}.png"
                )

                screenshot_path = os.path.join(
                    "screenshots",
                    screenshot_name
                )

                driver_obj.save_screenshot(
                    screenshot_path
                )

                log_info(
                    f"Pass screenshot captured: {screenshot_path}"
                )

            except Exception as e:

                log_warning(
                    f"Could not capture pass screenshot: {e}"
                )

    # =====================================================
    # VALIDATION SUMMARY
    # =====================================================

    validation_summary = f"""
Validation Summary

• Test Name: {item.name}
• Timestamp: {timestamp}
• Assertion: {'PASS' if report.passed else 'FAIL'}
• Blocking Status: {blocking_status}
• Duration: {report.duration:.2f}s
"""

    if has_html_plugin:

        extras.append(
            pytest_html.extras.text(
                validation_summary,
                name="Validation Summary"
            )
        )

    # =====================================================
    # EXECUTION SUMMARY TABLE
    # =====================================================

    if has_html_plugin:

        status_color = (
            "#c0392b"
            if report.failed
            else "#27ae60"
        )

        status_text = (
            "FAILED"
            if report.failed
            else "PASSED"
        )

        app_load_status = (
            "Blocked / Failed"
            if report.failed
            else "Loaded Successfully"
        )

        summary_html = f"""
        <div style="
            font-family:Arial;
            font-size:13px;
            margin-top:15px;
            border:1px solid #ddd;
            border-radius:6px;
            overflow:hidden;
        ">

            <table style="
                width:100%;
                border-collapse:collapse;
            ">

                <tr style="
                    background:#2c3e50;
                    color:white;
                ">
                    <th colspan="2"
                        style="
                            padding:10px;
                            text-align:left;
                        ">
                        📊 Execution Summary
                    </th>
                </tr>

                <tr>
                    <td style="padding:8px;">
                        <b>Test Name</b>
                    </td>

                    <td style="padding:8px;">
                        {item.name}
                    </td>
                </tr>

                <tr>
                    <td style="padding:8px;">
                        <b>Timestamp</b>
                    </td>

                    <td style="padding:8px;">
                        {timestamp}
                    </td>
                </tr>

                <tr>
                    <td style="padding:8px;">
                        <b>Status</b>
                    </td>

                    <td style="
                        padding:8px;
                        color:{status_color};
                        font-weight:bold;
                    ">
                        {status_text}
                    </td>
                </tr>

                <tr>
                    <td style="padding:8px;">
                        <b>Blocking Status</b>
                    </td>

                    <td style="
                        padding:8px;
                        color:{status_color};
                        font-weight:bold;
                    ">
                        {blocking_status}
                    </td>
                </tr>

                <tr>
                    <td style="padding:8px;">
                        <b>App Loading</b>
                    </td>

                    <td style="padding:8px;">
                        {app_load_status}
                    </td>
                </tr>

                <tr>
                    <td style="padding:8px;">
                        <b>Execution Time</b>
                    </td>

                    <td style="padding:8px;">
                        {report.duration:.2f} seconds
                    </td>
                </tr>

            </table>

        </div>
        """

        extras.append(
            pytest_html.extras.html(
                summary_html
            )
        )

    # =====================================================
    # ATTACH RUNTIME LOGS
    # =====================================================

    try:

        log_file = "reports/runtime.log"

        if os.path.exists(log_file):

            with open(
                log_file,
                "r",
                encoding="utf-8",
                errors="replace"
            ) as file:

                log_lines = file.readlines()

            log_tail = "".join(
                log_lines[-60:]
            )

            if has_html_plugin:

                log_html = f"""
                <details style="margin-top:15px;">

                    <summary style="
                        cursor:pointer;
                        font-weight:bold;
                        background:#ecf0f1;
                        padding:8px;
                        border-radius:4px;
                        font-family:monospace;
                    ">
                        📄 Runtime Logs
                    </summary>

                    <pre style="
                        background:#1e1e1e;
                        color:#d4d4d4;
                        padding:12px;
                        font-size:11px;
                        overflow-x:auto;
                        max-height:400px;
                        overflow-y:auto;
                        white-space:pre-wrap;
                    ">
{log_tail}
                    </pre>

                </details>
                """

                extras.append(
                    pytest_html.extras.html(
                        log_html
                    )
                )

    except Exception as e:

        log_warning(
            f"Could not attach runtime logs: {e}"
        )

    report.extras = extras


# =========================================================
# CUSTOM REPORT TITLE
# =========================================================

def pytest_html_report_title(report):

    report.title = (
        "Mobile Automation - Layer 7 Blocking Report"
    )