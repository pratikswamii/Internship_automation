
import pytest
from pathlib import Path
from datetime import datetime

from core.driver_factory import DriverFactory


def pytest_configure(config):
    """
    Register custom markers
    """
    config.addinivalue_line(
        "markers",
        "smoke: smoke tests"
    )

    # Create report directories
    reports_dir = Path("reports/html")
    reports_dir.mkdir(parents=True, exist_ok=True)

    screenshots_dir = Path("reports/screenshots")
    screenshots_dir.mkdir(parents=True, exist_ok=True)

    # Generate timestamped HTML report
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    config.option.htmlpath = (
        f"reports/html/TestReport_{timestamp}.html"
    )


@pytest.fixture(scope="function")
def driver():
    """
    Driver fixture
    """

    driver = DriverFactory.get_driver()

    yield driver

    if driver:
        driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Capture screenshot on test failure
    """

    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:

        driver = item.funcargs.get("driver")

        if driver:

            screenshots_dir = Path("reports/screenshots")
            screenshots_dir.mkdir(parents=True, exist_ok=True)

            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

            screenshot_file = (
                screenshots_dir /
                f"{item.name}_{timestamp}.png"
            )

            driver.save_screenshot(str(screenshot_file))

            print(
                f"\nScreenshot saved: {screenshot_file}"
            )
