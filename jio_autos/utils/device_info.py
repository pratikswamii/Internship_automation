"""
Device metadata collector for Appium Android sessions.

Gathers device capabilities, screen resolution, and app identity at test
start. Persists to device_info.json and supports Allure attachment.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from config.config import (
    APP_ACTIVITY,
    APP_PACKAGE,
    AUTOMATION_NAME,
    DEVICE_NAME,
    PLATFORM_NAME,
)
from utils.logger import EXECUTION_DIR, get_logger

logger = get_logger(__name__)

DEVICE_INFO_FILE = EXECUTION_DIR / "device_info.json"

_collected_for_session: Dict[str, Any] = {}


def _safe_cap(driver, key: str, default: str = "unknown") -> str:
    try:
        caps = getattr(driver, "capabilities", {}) or {}
        value = caps.get(key)
        return str(value) if value is not None else default
    except Exception:
        return default


def _safe_driver_attr(driver, attr: str, default: str = "unknown") -> str:
    try:
        value = getattr(driver, attr, None)
        if callable(value):
            value = value()
        return str(value) if value is not None else default
    except Exception:
        return default


def collect_device_info(driver) -> Dict[str, Any]:
    """
    Collect device and session metadata from an active Appium driver.
    Safe to call multiple times; enriches with live session state.
    """
    resolution = "unknown"
    try:
        size = driver.get_window_size()
        resolution = f"{size.get('width', '?')}x{size.get('height', '?')}"
    except Exception as exc:
        logger.debug(f"Unable to read window size: {exc}")

    info: Dict[str, Any] = {
        "collected_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "device_name": _safe_cap(driver, "deviceName", DEVICE_NAME),
        "device_model": _safe_cap(driver, "deviceModel")
        or _safe_cap(driver, "model")
        or DEVICE_NAME,
        "platform": _safe_cap(driver, "platformName", PLATFORM_NAME),
        "platform_version": _safe_cap(driver, "platformVersion", "unknown"),
        "automation_name": _safe_cap(driver, "automationName", AUTOMATION_NAME),
        "app_package": _safe_cap(driver, "appPackage", APP_PACKAGE),
        "app_activity": _safe_cap(driver, "appActivity", APP_ACTIVITY),
        "screen_resolution": resolution,
        "current_package": _safe_driver_attr(driver, "current_package"),
        "current_activity": _safe_driver_attr(driver, "current_activity"),
        "udid": _safe_cap(driver, "udid", "unknown"),
    }

    return info


def save_device_info(info: Dict[str, Any], *, test_name: Optional[str] = None) -> Path:
    """
    Persist device info to the per-execution device_info.json.
    Merges test-scoped entries when test_name is provided.
    """
    global _collected_for_session

    EXECUTION_DIR.mkdir(parents=True, exist_ok=True)

    if test_name:
        tests = _collected_for_session.setdefault("tests", {})
        tests[test_name] = info
    else:
        _collected_for_session.update(info)

    _collected_for_session["last_updated"] = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with open(DEVICE_INFO_FILE, "w", encoding="utf-8") as fh:
        json.dump(_collected_for_session, fh, indent=2, ensure_ascii=False)

    return DEVICE_INFO_FILE


def attach_device_info_to_allure(info: Dict[str, Any], *, name: str = "device_info") -> None:
    try:
        import allure

        allure.attach(
            json.dumps(info, indent=2),
            name=name,
            attachment_type=allure.attachment_type.JSON,
        )
    except Exception as exc:
        logger.debug(f"Allure device info attachment skipped: {exc}")


def collect_and_persist(driver, *, test_name: Optional[str] = None) -> Dict[str, Any]:
    info = collect_device_info(driver)
    save_device_info(info, test_name=test_name)
    return info
