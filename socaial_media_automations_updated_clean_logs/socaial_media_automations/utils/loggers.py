import logging
import os
import sys
from datetime import datetime

from loguru import logger

# =========================================================
# CREATE REQUIRED DIRECTORIES
# =========================================================

os.makedirs("reports", exist_ok=True)
os.makedirs("screenshots", exist_ok=True)

# =========================================================
# SUPPRESS NOISY LOGGERS
# =========================================================

for noisy in [
    "urllib3",
    "selenium",
    "appium",
    "httpcore",
    "httpx",
    "WDM",
    "webdriver_manager"
]:
    logging.getLogger(noisy).setLevel(logging.CRITICAL)
    logging.getLogger(noisy).propagate = False

# =========================================================
# LOGURU LOGGER
# =========================================================

logger.remove()

logger.add(
    "reports/framework.log",
    rotation="5 MB",
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
)

# =========================================================
# PYTHON LOGGER
# =========================================================

FMT = "%(message)s"

logging.basicConfig(
    level=logging.INFO,
    format=FMT,
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

runtime_logger = logging.getLogger("validation")

runtime_logger.setLevel(logging.INFO)

file_handler = logging.FileHandler(
    "reports/runtime.log",
    mode="a",
    encoding="utf-8"
)

file_handler.setFormatter(
    logging.Formatter(FMT)
)

runtime_logger.handlers = []

runtime_logger.addHandler(file_handler)

runtime_logger.addHandler(
    logging.StreamHandler(sys.stdout)
)

runtime_logger.propagate = False

# =========================================================
# LOGGER ACCESS
# =========================================================

def get_logger(name: str) -> logging.Logger:

    log = logging.getLogger(name)

    log.setLevel(logging.INFO)

    return log

# =========================================================
# INTERNAL DUAL LOGGER
# =========================================================

def _dual(level: str, msg: str) -> None:

    getattr(logger, level)(msg)

    getattr(runtime_logger, level)(msg)

# =========================================================
# BASIC LOGS
# =========================================================

def log_info(msg):
    _dual("info", msg)

def log_warning(msg):
    _dual("warning", msg)

def log_error(msg):
    _dual("error", msg)

# =========================================================
# TEST LOGGING
# =========================================================

def log_test_start(test_name, app_package):

    log_info(
        f"Test started: {test_name}"
    )

def log_test_end(test_name, blocked=False, expected=False):

    result = (
        "PASS"
        if blocked == expected
        else "FAIL"
    )

    log_info(
        f"Test completed: {test_name}"
    )

    log_info(
        f"Assertion result: {result}"
    )

def log_assertion(passed, msg=""):

    if passed:
        log_info(
            f"Assertion passed: {msg}"
        )
    else:
        log_error(
            f"Assertion failed: {msg}"
        )

# =========================================================
# APP EVENTS
# =========================================================

def log_app_launch(app_package):

    log_info(
        f"Launching app: {app_package}"
    )

def log_app_opened(app_package):

    log_info(
        f"App opened successfully: {app_package}"
    )

def log_navigation(page):

    log_info(
        f"Navigation successful: {page}"
    )

def log_url_opening(url):

    log_info(
        f"Opening URL: {url}"
    )

# =========================================================
# PAGE LOAD EVENTS
# =========================================================

def log_page_load_start(page):

    log_info(
        f"Page loading started: {page}"
    )

def log_page_load_success(page):

    log_info(
        f"Page loaded successfully: {page}"
    )

def log_page_load_failed(page):

    log_warning(
        f"Page load failed: {page}"
    )

def log_partial_load():

    log_warning(
        "Partial page/app load detected"
    )

# =========================================================
# CLICK EVENTS
# =========================================================

def log_click(element_desc):

    log_info(
        f"Clicking element: {element_desc}"
    )

def log_click_success(element_desc):

    log_info(
        f"Element clicked successfully: {element_desc}"
    )

def log_click_failed(element_desc):

    log_warning(
        f"Element click failed: {element_desc}"
    )

# =========================================================
# SCREENSHOT
# =========================================================

def log_screenshot(path):

    log_info(
        f"Screenshot saved: {path}"
    )

# =========================================================
# NETWORK + BLOCKING
# =========================================================

def log_blank_screen():

    log_warning(
        "Blank screen detected"
    )

def log_network_error():

    log_error(
        "Network error detected"
    )

def log_blocking_result(blocked):

    if blocked:
        log_error(
            "Blocked on Layer 7"
        )
    else:
        log_info(
            "Application accessible"
        )

def log_inaccessible():

    log_error(
        "Application inaccessible"
    )

# =========================================================
# FAILURES
# =========================================================

def log_failure_reason(msg):

    log_error(
        f"Failure reason: {msg}"
    )

def log_timeout():

    log_warning(
        "Timeout/loading detected"
    )

def log_crash():

    log_error(
        "Possible app crash detected"
    )

# =========================================================
# MEDIA
# =========================================================

def log_media_not_loading():

    log_warning(
        "Media/content not loading"
    )

# =========================================================
# RETRY
# =========================================================

def log_retry(attempt, total, reason=""):

    log_warning(
        f"Retry {attempt}/{total} | Reason: {reason}"
    )

# =========================================================
# ELEMENT VISIBILITY
# =========================================================

def log_element_visible(desc):

    log_info(
        f"Element visible: {desc}"
    )

def log_element_not_visible(desc):

    log_warning(
        f"Element not visible: {desc}"
    )
# =========================================================
# MEDIA HELPERS
# =========================================================

def log_media_loaded(keyword=None):

    if keyword:

        log_info(
            f"Media loaded successfully: {keyword}"
        )

    else:

        log_info(
            "Media loaded successfully"
        )

def log_media_not_loading(reason=None):

    if reason:

        log_warning(
            f"Media not loading: {reason}"
        )

    else:

        log_warning(
            "Media not loading"
        )

# =========================================================
# URL HELPERS
# =========================================================

def log_url_reachable(url=""):

    log_info(
        f"URL reachable: {url}"
    )

def log_url_unreachable(url=""):

    log_error(
        f"URL unreachable or blocked: {url}"
    )