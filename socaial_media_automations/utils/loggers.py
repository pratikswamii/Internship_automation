import logging
import os
import sys
from datetime import datetime

from loguru import logger

# =========================================================
# LOGURU FILE SINK (existing - preserved)
# =========================================================

os.makedirs("reports", exist_ok=True)
os.makedirs("screenshots", exist_ok=True)

logger.add(
    "reports/framework.log",
    rotation="5 MB",
    level="INFO"
)

# =========================================================
# STANDARD PYTHON LOGGER (for pytest-html capture)
# =========================================================

_fmt = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_datefmt = "%Y-%m-%d %H:%M:%S"

logging.basicConfig(
    level=logging.DEBUG,
    format=_fmt,
    datefmt=_datefmt,
    handlers=[logging.StreamHandler(sys.stdout)]
)

# File handler for persistent log
_file_handler = logging.FileHandler("reports/runtime.log", mode="a", encoding="utf-8")
_file_handler.setLevel(logging.DEBUG)
_file_handler.setFormatter(logging.Formatter(_fmt, datefmt=_datefmt))
logging.getLogger().addHandler(_file_handler)


def get_logger(name: str) -> logging.Logger:
    """
    Return a standard Python logger that is:
      - captured by pytest-html live-log / log sections
      - mirrored to loguru for the existing framework.log sink
    """
    log = logging.getLogger(name)
    log.setLevel(logging.DEBUG)
    return log


# =========================================================
# SHARED RUNTIME LOGGER (used by all page / conftest modules)
# =========================================================

runtime_logger = get_logger("runtime")


# =========================================================
# HELPERS — emit to BOTH loguru + stdlib logger so the
# message appears in console, framework.log AND report.html
# =========================================================

def _dual(level: str, msg: str) -> None:
    """Emit msg on both loguru and stdlib runtime_logger."""
    getattr(logger, level)(msg)
    getattr(runtime_logger, level)(msg)


def log_info(msg: str) -> None:
    _dual("info", msg)


def log_warning(msg: str) -> None:
    _dual("warning", msg)


def log_error(msg: str) -> None:
    _dual("error", msg)


# =========================================================
# SEMANTIC LOG HELPERS
# =========================================================

def log_test_start(test_name: str, app_package: str) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_info(f"{'='*60}")
    log_info(f"TEST START  : {test_name}")
    log_info(f"APP PACKAGE : {app_package}")
    log_info(f"TIMESTAMP   : {ts}")
    log_info(f"{'='*60}")


def log_test_end(test_name: str, blocked: bool, expected: bool) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = "PASS" if blocked == expected else "FAIL"
    log_info(f"{'='*60}")
    log_info(f"TEST END    : {test_name}")
    log_info(f"RESULT      : {result}")
    log_blocking_result(blocked)
    log_info(f"BLOCKED     : {blocked}  |  EXPECTED : {expected}")
    log_info(f"TIMESTAMP   : {ts}")
    log_info(f"{'='*60}")


def log_app_launch(app_package: str) -> None:
    log_info(f"Launching application: {app_package}")


def log_app_opened(app_package: str) -> None:
    log_info(f"Application opened successfully: {app_package}")


def log_url_opening(url: str) -> None:
    log_info(f"Opening URL: {url}")


def log_page_load_start(page: str) -> None:
    log_info(f"Waiting for {page} to load")


def log_page_load_success(page: str) -> None:
    log_info(f"Validation passed: {page} visible")


def log_page_load_failed(page: str) -> None:
    log_warning(f"Page did not load as expected: {page}")


def log_click(element_desc: str) -> None:
    log_info(f"Click action: {element_desc}")


def log_click_success(element_desc: str) -> None:
    log_info(f"Click succeeded: {element_desc}")


def log_click_failed(element_desc: str) -> None:
    log_warning(f"Click failed — element not found: {element_desc}")


def log_navigation(destination: str) -> None:
    log_info(f"Navigating to: {destination}")


def log_network_error() -> None:
    log_error("Network error detected")


def log_blank_screen() -> None:
    log_warning("Blank screen detected")


def log_partial_load() -> None:
    log_warning("Partial app loading detected")


def log_timeout() -> None:
    log_warning("Timeout loading detected — page took too long")


def log_inaccessible() -> None:
    log_error("Inaccessible content detected")


def log_crash() -> None:
    log_error("App crash detected")


def log_url_unreachable(url: str) -> None:
    log_error(f"URL unreachable: {url}")


def log_media_not_loading() -> None:
    log_warning("Media playback failed")


def log_media_loaded(keyword: str) -> None:
    log_info(f"Media loading confirmed — playback keyword found: {keyword}")


def log_retry(attempt: int, total: int, reason: str = "") -> None:
    msg = f"Retry attempt {attempt}/{total}"
    if reason:
        msg += f" — reason: {reason}"
    log_warning(msg)


def log_blocking_result(blocked: bool) -> None:
    if blocked:
        log_error("Blocked on layer 7")
    else:
        log_info("Unblocked")


def log_assertion(passed: bool, detail: str = "") -> None:
    if passed:
        log_info(f"Assertion PASSED: {detail}")
    else:
        log_error(f"Assertion FAILED: {detail}")


def log_failure_reason(reason: str) -> None:
    log_error(f"Failure reason: {reason}")


def log_element_visible(desc: str) -> None:
    log_info(f"Element visible: {desc}")


def log_element_not_visible(desc: str) -> None:
    log_warning(f"Element not visible: {desc}")


def log_screenshot(path: str) -> None:
    log_info(f"Screenshot saved: {path}")
