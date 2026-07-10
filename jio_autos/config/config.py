"""
Centralized configuration for the Jio Autos automation suite.

All values can be overridden via environment variables WITHOUT changing code,
which improves scalability (multiple devices / CI) and security (no secrets
hardcoded). Defaults preserve the framework's original behaviour exactly.

Backward compatibility: every name previously exported from this module
(APP_PACKAGE, APP_ACTIVITY, PLATFORM_NAME, AUTOMATION_NAME, DEVICE_NAME,
DEFAULT_TIMEOUT, POLL_INTERVAL, TEST_MOBILE_NUMBER) is still exported.
"""

import os


def _env(name, default):
    return os.getenv(name, default)


# ---------------------------------------------------------------------------
# Appium server
# ---------------------------------------------------------------------------
APPIUM_SERVER_URL = _env("APPIUM_SERVER_URL", "http://127.0.0.1:4723")

# ---------------------------------------------------------------------------
# App identity
# ---------------------------------------------------------------------------
# NOTE: These defaults intentionally match the values that the original
# DriverFactory used at runtime (com.jio.home / JioHomeLaunchActivity). The
# previous config.py exported different strings that were never actually used
# by the driver; the active values are preserved here as the defaults.
APP_PACKAGE = _env("APP_PACKAGE", "com.jio.home")
APP_ACTIVITY = _env(
    "APP_ACTIVITY",
    "com.jio.home.cleanarchitecture.common.screen.JioHomeLaunchActivity",
)

# ---------------------------------------------------------------------------
# Device / driver capabilities
# ---------------------------------------------------------------------------
PLATFORM_NAME = _env("PLATFORM_NAME", "Android")
AUTOMATION_NAME = _env("AUTOMATION_NAME", "UiAutomator2")
DEVICE_NAME = _env("DEVICE_NAME", "Android Device")

NO_RESET = _env("NO_RESET", "true").lower() == "true"
NEW_COMMAND_TIMEOUT = int(_env("NEW_COMMAND_TIMEOUT", "300"))
AUTO_GRANT_PERMISSIONS = _env("AUTO_GRANT_PERMISSIONS", "true").lower() == "true"

# ---------------------------------------------------------------------------
# Waits / timing
# ---------------------------------------------------------------------------
DEFAULT_TIMEOUT = int(_env("DEFAULT_TIMEOUT", "20"))
POLL_INTERVAL = int(_env("POLL_INTERVAL", "30"))

# ---------------------------------------------------------------------------
# Test data (override via env in CI; avoid committing real numbers)
# ---------------------------------------------------------------------------
TEST_MOBILE_NUMBER = _env("TEST_MOBILE_NUMBER", "8104913714")

# ---------------------------------------------------------------------------
# App startup recovery
# ---------------------------------------------------------------------------
APP_STARTUP_RETRY_COUNT = int(
    _env("APP_STARTUP_RETRY_COUNT", "2")
)

# ---------------------------------------------------------------------------
# Self-healing interaction framework
# ---------------------------------------------------------------------------
SELF_HEALING_RETRY_COUNT = int(_env("SELF_HEALING_RETRY_COUNT", "3"))
SELF_HEALING_RETRY_INTERVAL = float(_env("SELF_HEALING_RETRY_INTERVAL", "1.0"))
SELF_HEALING_MAX_SCROLLS = int(_env("SELF_HEALING_MAX_SCROLLS", "5"))

# ---------------------------------------------------------------------------
# Application recovery engine
# ---------------------------------------------------------------------------
RECOVERY_MAX_BACK_PRESSES = int(_env("RECOVERY_MAX_BACK_PRESSES", "5"))
RECOVERY_STEP_PAUSE = float(_env("RECOVERY_STEP_PAUSE", "2.0"))
RECOVERY_APP_RELAUNCH_WAIT = float(_env("RECOVERY_APP_RELAUNCH_WAIT", "5.0"))
RECOVERY_LOCATOR_TIMEOUT = float(_env("RECOVERY_LOCATOR_TIMEOUT", "1.0"))

# ---------------------------------------------------------------------------
# Enterprise retry architecture
# ---------------------------------------------------------------------------
RETRY_DEFAULT_MAX_RETRIES = int(_env("RETRY_DEFAULT_MAX_RETRIES", "3"))
RETRY_DEFAULT_INTERVAL = float(_env("RETRY_DEFAULT_INTERVAL", "1.0"))
RETRY_EXPONENTIAL_BACKOFF = _env("RETRY_EXPONENTIAL_BACKOFF", "false").lower() == "true"
RETRY_BACKOFF_MULTIPLIER = float(_env("RETRY_BACKOFF_MULTIPLIER", "2.0"))
RETRY_MAX_INTERVAL = float(_env("RETRY_MAX_INTERVAL", "30.0"))

class FrameworkConfig:

    # Network
    WIFI_STATE_TIMEOUT = 30
    WIFI_POLL_INTERVAL = 1

    # App
    APP_PACKAGE = "com.jio.home"
    APP_ACTIVITY = (
        "com.jio.home.cleanarchitecture."
        "common.screen.JioHomeLaunchActivity"
    )

    # Waits
    DEFAULT_WAIT = 10
    SHORT_WAIT = 5
    LONG_WAIT = 30

class NetworkConfig:

    WIFI_STATE_TIMEOUT = 30

    WIFI_POLL_INTERVAL = 1