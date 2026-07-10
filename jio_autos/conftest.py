"""
conftest.py — Pytest configuration and fixtures for the Jio Autos automation suite.

Enterprise observability integration:
  • Rich colored console + structured file logs + HTML log dashboard
  • Device metadata tracking per test
  • Step-level reporting via BasePage
  • Performance analytics and execution summary JSON
  • Failure diagnostics with Allure attachments
  • Screenshot tracking for passed and failed tests
"""

import sys as _sys
import pathlib as _pathlib

_PROJECT_ROOT = _pathlib.Path(__file__).resolve().parent
if str(_PROJECT_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_PROJECT_ROOT))

import logging
import re
import shutil
import subprocess
import time
import traceback
from datetime import datetime
from pathlib import Path

import pytest

from core.driver_factory import DriverFactory
from utils.device_info import (
    attach_device_info_to_allure,
    collect_and_persist,
    DEVICE_INFO_FILE,
)
from utils.logger import (
    configure_logging,
    EXECUTION_DIR,
    EXECUTION_SUMMARY_FILE,
    EXECUTION_TIMESTAMP,
    get_observability,
    HTML_LOG_FILE,
    LOG_FILE,
)
from utils.performance_tracker import get_performance_tracker

logger = logging.getLogger("conftest")
_obs = get_observability()
_perf = get_performance_tracker()

# ---------------------------------------------------------------------------
# Per-execution folder layout
# ---------------------------------------------------------------------------
HTML_DIR = EXECUTION_DIR / "html"
SCREENSHOTS_DIR = EXECUTION_DIR / "screenshots"
ALLURE_RESULTS_DIR = EXECUTION_DIR / "allure-results"
ALLURE_REPORT_DIR = EXECUTION_DIR / "allure-report"

_LEGACY_HTML_DIR = Path("reports/html")
_LEGACY_SCREENSHOTS_DIR = Path("reports/screenshots")
_ROOT_ALLURE_RESULTS = Path("allure-results")

_ACTIVE_DRIVERS = set()
PASSED_COUNT = 0
FAILED_COUNT = 0
SKIPPED_COUNT = 0
_TEST_START_TIMES: dict = {}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _extract_tc_info(item) -> tuple:
    """Extract TC id and title from test metadata or node name."""
    tc_id = item.nodeid.split("::")[-1]
    title = tc_id.replace("_", " ").replace("test ", "").strip()
    if hasattr(item, "obj") and item.obj is not None:
        doc = getattr(item.obj, "__doc__", None) or ""
        if doc.strip():
            title = doc.strip().split("\n")[0]
    match = re.search(r"TC[-_]\d+", tc_id, re.IGNORECASE)
    if match:
        tc_id = match.group(0).replace("_", "-").upper()
    return tc_id, title


def _resolve_driver(item):
    drv = item.funcargs.get("driver")
    if drv is None:
        instance = getattr(item, "instance", None)
        drv = getattr(instance, "driver", None)
    return drv


def _attach_log_to_allure(test_name: str):
    try:
        import allure

        if LOG_FILE.exists():
            allure.attach.file(
                str(LOG_FILE),
                name=f"execution_log_{test_name}",
                attachment_type=allure.attachment_type.TEXT,
            )
        if HTML_LOG_FILE.exists():
            allure.attach.file(
                str(HTML_LOG_FILE),
                name=f"execution_log_dashboard_{test_name}",
                attachment_type=allure.attachment_type.HTML,
            )
    except Exception as exc:
        logger.debug(f"Log attachment to Allure skipped: {exc}")


def _attach_device_info_file_to_allure():
    try:
        import allure

        if DEVICE_INFO_FILE.exists():
            allure.attach.file(
                str(DEVICE_INFO_FILE),
                name="device_info",
                attachment_type=allure.attachment_type.JSON,
            )
    except Exception:
        pass


# ===========================================================================
# Session hooks
# ===========================================================================

def pytest_configure(config):
    configure_logging()

    for marker_line in [
        "smoke: smoke tests",
        "parental_control: parental parental_control tests",
        "profile_settings: profile settings tests",
        "block_content: block content tests",
    ]:
        config.addinivalue_line("markers", marker_line)

    for d in (HTML_DIR, SCREENSHOTS_DIR, ALLURE_RESULTS_DIR):
        d.mkdir(parents=True, exist_ok=True)

    _LEGACY_HTML_DIR.mkdir(parents=True, exist_ok=True)
    _LEGACY_SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    config.option.htmlpath = str(HTML_DIR / "TestReport.html")
    config.option.self_contained_html = True

    if hasattr(config.option, "allure_report_dir"):
        config.option.allure_report_dir = str(ALLURE_RESULTS_DIR)

    logger.info("=" * 70)
    logger.info(f"EXECUTION STARTED  | run_id={EXECUTION_TIMESTAMP}")
    logger.info(f"Execution folder   | {EXECUTION_DIR.resolve()}")
    logger.info(f"Log file           | {LOG_FILE.resolve()}")
    logger.info(f"HTML dashboard     | {HTML_LOG_FILE.resolve()}")
    logger.info(f"HTML report        | {(HTML_DIR / 'TestReport.html').resolve()}")
    logger.info(f"Allure results     | {ALLURE_RESULTS_DIR.resolve()}")
    logger.info("=" * 70)


def pytest_sessionstart(session):
    logger.info("pytest session started — collecting tests")


def pytest_collection_finish(session):
    count = len(session.items)
    logger.info(f"Collection complete — {count} test(s) selected for execution")


# ===========================================================================
# Per-test lifecycle
# ===========================================================================

@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    _TEST_START_TIMES[item.nodeid] = time.perf_counter()
    tc_id, title = _extract_tc_info(item)
    _obs.set_current_test(item.nodeid)
    _obs.log_test_start(tc_id, title, module="conftest")


def pytest_runtest_logstart(nodeid, location):
    logger.info(f"━━━ TEST START  ━━━ {nodeid}")


def pytest_runtest_logfinish(nodeid, location):
    logger.info(f"━━━ TEST END    ━━━ {nodeid}")


# ===========================================================================
# Driver fixture
# ===========================================================================

@pytest.fixture(scope="function")
def driver(request):
    logger.info("driver fixture: creating Appium session")
    drv = DriverFactory.get_driver()
    _ACTIVE_DRIVERS.add(drv)

    try:
        device_info = collect_and_persist(drv, test_name=request.node.name)
        _obs.log_device(device_info, module="conftest")
        attach_device_info_to_allure(
            device_info,
            name=f"device_info_{request.node.name}",
        )
    except Exception as exc:
        logger.warning(f"Device info collection skipped: {exc}")

    yield drv

    logger.info("driver fixture: quitting Appium session")
    try:
        drv.quit()
    except Exception as exc:
        logger.warning(f"driver fixture: error on quit — {exc}")
    finally:
        _ACTIVE_DRIVERS.discard(drv)


def _close_all_drivers(reason: str = ""):
    if not _ACTIVE_DRIVERS:
        return
    logger.warning(
        f"Closing {len(_ACTIVE_DRIVERS)} unclosed driver session(s)."
        f"{' Reason: ' + reason if reason else ''}"
    )
    for drv in list(_ACTIVE_DRIVERS):
        try:
            drv.quit()
            logger.info("Force-closed driver session successfully")
        except Exception as exc:
            logger.warning(f"Error force-closing driver: {exc}")
        finally:
            _ACTIVE_DRIVERS.discard(drv)


# ===========================================================================
# Screenshot + reporting hook
# ===========================================================================

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when != "call":
        return

    global PASSED_COUNT, FAILED_COUNT, SKIPPED_COUNT

    start = _TEST_START_TIMES.pop(item.nodeid, time.perf_counter())
    duration = time.perf_counter() - start
    tc_id, title = _extract_tc_info(item)
    drv = _resolve_driver(item)

    if report.skipped:
        SKIPPED_COUNT += 1
        _perf.record_test(item.nodeid, duration, "skipped")
        _obs.log_test_end(tc_id, "SKIPPED", module="conftest")
        _attach_log_to_allure(item.name)
        return

    screenshot_path = ""
    status_tag = "PASSED" if report.passed else "FAILED"

    if drv is not None:
        SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        screenshot_path = str(
            SCREENSHOTS_DIR / f"{status_tag}_{item.name}_{ts}.png"
        )
        try:
            drv.save_screenshot(screenshot_path)
            _obs.log_screenshot(
                Path(screenshot_path).name,
                screenshot_path,
                module="conftest",
                attach_allure=True,
            )
        except Exception as exc:
            logger.exception(f"Failed to capture screenshot for {item.nodeid}: {exc}")
            screenshot_path = ""

    if report.passed:
        PASSED_COUNT += 1
        _perf.record_test(item.nodeid, duration, "passed")
        _obs.log_test_end(tc_id, "PASSED", module="conftest")
        _obs.log_performance(
            f"test:{item.name}",
            duration,
            module="conftest",
        )
        logger.info(f"TEST PASSED | {item.nodeid} | {duration:.3f}s")

    elif report.failed:
        FAILED_COUNT += 1
        _perf.record_test(item.nodeid, duration, "failed")
        _obs.log_test_end(tc_id, "FAILED", module="conftest")
        _obs.log_performance(
            f"test:{item.name}",
            duration,
            module="conftest",
        )
        logger.error(f"TEST FAILED | {item.nodeid} | {duration:.3f}s")

        exc_type = "Unknown"
        exc_message = str(report.longrepr) if report.longrepr else "No details"
        stack_trace = ""

        if call.excinfo is not None:
            exc_type = call.excinfo.typename
            exc_message = str(call.excinfo.value)
            stack_trace = "".join(
                traceback.format_exception(
                    call.excinfo.type,
                    call.excinfo.value,
                    call.excinfo.tb,
                )
            )

        current_activity = ""
        current_package = ""
        if drv is not None:
            try:
                current_activity = str(drv.current_activity)
                current_package = str(drv.current_package)
            except Exception:
                pass

        _obs.log_failure_diagnostics(
            test_name=item.nodeid,
            exception_type=exc_type,
            exception_message=exc_message,
            failed_locator="",
            current_activity=current_activity,
            current_package=current_package,
            screenshot_path=screenshot_path,
            stack_trace=stack_trace,
            module="conftest",
        )

    _attach_log_to_allure(item.name)

    if screenshot_path and Path(screenshot_path).exists():
        try:
            html_plugin = item.config.pluginmanager.getplugin("html")
            if html_plugin:
                extra = getattr(report, "extra", [])
                extra.append(html_plugin.extras.image(screenshot_path))
                report.extra = extra
        except Exception as exc:
            logger.debug(f"pytest-html attachment skipped: {exc}")


# ===========================================================================
# Allure helpers
# ===========================================================================

def _consolidate_allure_results():
    if not _ROOT_ALLURE_RESULTS.exists():
        return

    source_files = list(_ROOT_ALLURE_RESULTS.iterdir())
    if not source_files:
        return

    dest_files = (
        {f.name for f in ALLURE_RESULTS_DIR.iterdir()}
        if ALLURE_RESULTS_DIR.exists()
        else set()
    )
    copied = 0
    for f in source_files:
        if f.name not in dest_files:
            shutil.copy2(f, ALLURE_RESULTS_DIR / f.name)
            copied += 1

    if copied:
        logger.info(
            f"Consolidated {copied} allure result file(s) from "
            f"{_ROOT_ALLURE_RESULTS} → {ALLURE_RESULTS_DIR}"
        )


def _generate_allure_report():
    _consolidate_allure_results()

    result_files = (
        list(ALLURE_RESULTS_DIR.glob("*-result.json"))
        if ALLURE_RESULTS_DIR.exists()
        else []
    )
    if not result_files:
        logger.info(
            "No Allure result files found — skipping HTML report generation. "
            f"Raw results dir: {ALLURE_RESULTS_DIR}"
        )
        return

    allure_cli = shutil.which("allure")
    if not allure_cli:
        logger.warning(
            "Allure CLI not found on PATH. Install it to auto-generate HTML reports. "
            f"Raw results saved at: {ALLURE_RESULTS_DIR}  "
            "To generate manually: "
            f"allure generate {ALLURE_RESULTS_DIR} -o {ALLURE_REPORT_DIR} --clean"
        )
        return

    try:
        subprocess.run(
            [
                allure_cli,
                "generate",
                str(ALLURE_RESULTS_DIR),
                "-o",
                str(ALLURE_REPORT_DIR),
                "--clean",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        logger.info(f"Allure HTML report generated: {ALLURE_REPORT_DIR.resolve()}")
    except subprocess.CalledProcessError as exc:
        logger.warning(
            f"Allure report generation failed (exit {exc.returncode}): {exc.stderr}"
        )
    except Exception as exc:
        logger.warning(f"Allure report generation failed: {exc}")


# ===========================================================================
# Session end / interrupt hooks
# ===========================================================================

def _flush_log_handlers():
    for h in logging.getLogger().handlers:
        try:
            h.flush()
        except Exception:
            pass


def _finalize_observability():
    summary = _obs.finalize_execution_summary(
        passed=PASSED_COUNT,
        failed=FAILED_COUNT,
        skipped=SKIPPED_COUNT,
    )
    _attach_device_info_file_to_allure()

    try:
        from utils.execution_analytics import generate_execution_summaries

        analytics_paths = generate_execution_summaries(
            passed=PASSED_COUNT,
            failed=FAILED_COUNT,
            skipped=SKIPPED_COUNT,
        )
        summary["analytics_paths"] = analytics_paths
    except Exception as exc:
        logger.warning(f"Execution analytics generation skipped: {exc}")

    return summary


def pytest_sessionfinish(session, exitstatus):
    logger.info("=" * 70)
    logger.info(f"SESSION FINISH   | exit_status={exitstatus}")

    _close_all_drivers(reason="session finish")
    _generate_allure_report()
    summary = _finalize_observability()

    logger.info(f"Log file           | {LOG_FILE.resolve()}")
    logger.info(f"HTML dashboard     | {HTML_LOG_FILE.resolve()}")
    logger.info(f"HTML report        | {(HTML_DIR / 'TestReport.html').resolve()}")
    logger.info(f"Summary JSON       | {EXECUTION_SUMMARY_FILE.resolve()}")
    analytics_summary = EXECUTION_DIR / "summary" / "execution_summary.json"
    analytics_framework = EXECUTION_DIR / "summary" / "framework_analytics.json"
    if analytics_summary.exists():
        logger.info(f"Execution summary  | {analytics_summary.resolve()}")
    if analytics_framework.exists():
        logger.info(f"Framework analytics| {analytics_framework.resolve()}")
    logger.info(f"Allure results     | {ALLURE_RESULTS_DIR.resolve()}")
    if (ALLURE_REPORT_DIR / "index.html").exists():
        logger.info(f"Allure HTML        | {(ALLURE_REPORT_DIR / 'index.html').resolve()}")
    logger.info(f"Screenshots        | {SCREENSHOTS_DIR.resolve()}")
    logger.info(f"Pass rate          | {summary.get('pass_rate_percent', 0)}%")
    logger.info("=" * 70)

    _flush_log_handlers()


def pytest_keyboard_interrupt(excinfo):
    logger.warning(
        "KeyboardInterrupt — saving partial results and shutting down gracefully."
    )
    _close_all_drivers(reason="KeyboardInterrupt")
    _generate_allure_report()
    _finalize_observability()
    _flush_log_handlers()


def pytest_internalerror(excrepr, excinfo):
    logger.error(f"Internal framework error: {excrepr}")
    _close_all_drivers(reason="internal error")
    _generate_allure_report()
    _finalize_observability()
    _flush_log_handlers()





