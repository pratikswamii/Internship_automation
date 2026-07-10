"""
Enterprise failure analysis for the Jio Home mobile automation suite.

Classifies exceptions, captures diagnostics via :class:`EvidenceManager`,
generates generic runtime-based recommendations, and persists JSON reports.
"""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from selenium.common.exceptions import (
    ElementNotInteractableException,
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)

from utils.logger import EXECUTION_DIR, get_observability

_MODULE = "failure_analyzer"


class FailureType(Enum):
    NO_SUCH_ELEMENT = "NO_SUCH_ELEMENT"
    TIMEOUT = "TIMEOUT"
    STALE_ELEMENT = "STALE_ELEMENT"
    ELEMENT_NOT_INTERACTABLE = "ELEMENT_NOT_INTERACTABLE"
    ASSERTION_FAILURE = "ASSERTION_FAILURE"
    DRIVER_EXCEPTION = "DRIVER_EXCEPTION"
    UNKNOWN_FAILURE = "UNKNOWN_FAILURE"


@dataclass
class FailureAnalysis:
    failure_type: FailureType
    exception_name: str
    exception_message: str
    probable_causes: List[str] = field(default_factory=list)
    recommended_actions: List[str] = field(default_factory=list)
    current_activity: str = ""
    current_package: str = ""
    screenshot_path: str = ""
    page_source_path: str = ""
    timestamp: str = ""
    report_path: str = ""


class FailureAnalyticsStore:
    """Session-level failure analytics for dashboard aggregation."""

    _records: List[FailureAnalysis] = []

    @classmethod
    def record(cls, analysis: FailureAnalysis) -> None:
        cls._records.append(analysis)

    @classmethod
    def build_statistics(cls) -> Dict[str, Any]:
        if not cls._records:
            return {
                "total_failures": 0,
                "top_failure_types": [],
                "by_type": {},
            }

        counter = Counter(item.failure_type.value for item in cls._records)
        return {
            "total_failures": len(cls._records),
            "top_failure_types": [
                {"type": failure_type, "count": count}
                for failure_type, count in counter.most_common()
            ],
            "by_type": dict(counter),
        }

    @classmethod
    def reset(cls) -> None:
        cls._records.clear()


class FailureAnalyzer:
    """Classify failures, capture diagnostics, and emit recommendations."""

    def __init__(self, driver=None, *, module: str = _MODULE) -> None:
        self.driver = driver
        self.module = module
        self._obs = get_observability()
        self._report_dir = EXECUTION_DIR / "failures"

    def analyze(
        self,
        exc: BaseException,
        *,
        test_name: str = "",
        failed_locator: str = "",
    ) -> FailureAnalysis:
        failure_type = self._classify(exc)
        activity, package = self._read_runtime_state()

        probable_causes = self._build_probable_causes(
            failure_type,
            exc,
            activity=activity,
            package=package,
            failed_locator=failed_locator,
        )
        recommended_actions = self._build_recommended_actions(
            failure_type,
            activity=activity,
            package=package,
        )

        screenshot_path = ""
        page_source_path = ""
        if self.driver is not None:
            from utils.evidence_manager import EvidenceManager

            evidence = EvidenceManager(self.driver, module=self.module)
            diagnostics = evidence.capture_diagnostics(
                label=test_name or failure_type.value,
                category="failure",
            )
            screenshot_path = diagnostics.get("screenshot_path", "")
            page_source_path = diagnostics.get("page_source_path", "")

        analysis = FailureAnalysis(
            failure_type=failure_type,
            exception_name=type(exc).__name__,
            exception_message=str(exc),
            probable_causes=probable_causes,
            recommended_actions=recommended_actions,
            current_activity=activity,
            current_package=package,
            screenshot_path=screenshot_path,
            page_source_path=page_source_path,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        )

        analysis.report_path = self._persist_report(analysis, test_name=test_name)
        FailureAnalyticsStore.record(analysis)

        self._obs.log_fail(
            f"Failure analyzed — {failure_type.value}",
            module=self.module,
            metadata={
                "exception": analysis.exception_name,
                "activity": activity,
                "package": package,
            },
        )
        self._obs.log_validation(
            self._format_summary(analysis),
            module=self.module,
        )

        return analysis

    def _classify(self, exc: BaseException) -> FailureType:
        if isinstance(exc, AssertionError):
            return FailureType.ASSERTION_FAILURE
        if isinstance(exc, NoSuchElementException):
            return FailureType.NO_SUCH_ELEMENT
        if isinstance(exc, TimeoutException):
            return FailureType.TIMEOUT
        if isinstance(exc, StaleElementReferenceException):
            return FailureType.STALE_ELEMENT
        if isinstance(exc, ElementNotInteractableException):
            return FailureType.ELEMENT_NOT_INTERACTABLE
        if isinstance(exc, WebDriverException):
            return FailureType.DRIVER_EXCEPTION

        name = type(exc).__name__.lower()
        message = str(exc).lower()
        if "assert" in name or "assertion" in message:
            return FailureType.ASSERTION_FAILURE
        if "nosuchelement" in name or "no such element" in message:
            return FailureType.NO_SUCH_ELEMENT
        if "timeout" in name or "timeout" in message:
            return FailureType.TIMEOUT
        if "stale" in name or "stale" in message:
            return FailureType.STALE_ELEMENT
        if "not interactable" in name or "not interactable" in message:
            return FailureType.ELEMENT_NOT_INTERACTABLE
        if "webdriver" in name or "appium" in name or "session" in message:
            return FailureType.DRIVER_EXCEPTION
        return FailureType.UNKNOWN_FAILURE

    def _build_probable_causes(
        self,
        failure_type: FailureType,
        exc: BaseException,
        *,
        activity: str,
        package: str,
        failed_locator: str,
    ) -> List[str]:
        causes: List[str] = []

        if failed_locator:
            causes.append(f"Target locator was not satisfied: {failed_locator}")

        if activity:
            causes.append(f"Current activity at failure: {activity}")
        else:
            causes.append("Current activity could not be determined")

        if package:
            causes.append(f"Foreground package at failure: {package}")
        else:
            causes.append("Foreground package could not be determined")

        type_causes = {
            FailureType.NO_SUCH_ELEMENT: [
                "Element may not be present on the current screen",
                "Locator may be outdated for the current application build",
            ],
            FailureType.TIMEOUT: [
                "Screen transition may be slower than the configured wait",
                "Application may be waiting on background processing",
            ],
            FailureType.STALE_ELEMENT: [
                "UI was redrawn after the element reference was obtained",
                "A transient overlay or animation may have invalidated the element",
            ],
            FailureType.ELEMENT_NOT_INTERACTABLE: [
                "Element is present but obscured or disabled",
                "Another view may be intercepting touch input",
            ],
            FailureType.ASSERTION_FAILURE: [
                "Observed application state did not match the expected condition",
            ],
            FailureType.DRIVER_EXCEPTION: [
                "Appium session or device communication may be unstable",
            ],
            FailureType.UNKNOWN_FAILURE: [
                "Failure pattern did not match a known automation exception type",
            ],
        }
        causes.extend(type_causes.get(failure_type, []))

        if not str(exc).strip():
            causes.append("Exception message was empty")

        return causes

    def _build_recommended_actions(
        self,
        failure_type: FailureType,
        *,
        activity: str,
        package: str,
    ) -> List[str]:
        actions = [
            "Review the failure screenshot and page source captured in evidence",
            "Confirm the application under test is in the foreground",
        ]

        if activity:
            actions.append(f"Validate whether activity '{activity}' is expected for this step")
        if package:
            actions.append(f"Validate whether package '{package}' is expected for this step")

        type_actions = {
            FailureType.NO_SUCH_ELEMENT: [
                "Re-run with an increased wait or self-healing interaction wrapper",
                "Verify the locator against the current UI hierarchy",
            ],
            FailureType.TIMEOUT: [
                "Increase wait timeout for the failing step",
                "Check device responsiveness and animation settings",
            ],
            FailureType.STALE_ELEMENT: [
                "Re-acquire the element immediately before interaction",
                "Use a self-healing or retry wrapper for the action",
            ],
            FailureType.ELEMENT_NOT_INTERACTABLE: [
                "Dismiss visible overlays before interacting",
                "Scroll the target element into view and retry",
            ],
            FailureType.ASSERTION_FAILURE: [
                "Compare expected versus actual values in the execution log",
                "Reproduce the step manually on the same device build",
            ],
            FailureType.DRIVER_EXCEPTION: [
                "Restart the Appium session and confirm server health",
                "Verify the device remains connected and unlocked",
            ],
            FailureType.UNKNOWN_FAILURE: [
                "Inspect the stack trace attached to the test report",
                "Enable verbose logging and reproduce the failure in isolation",
            ],
        }
        actions.extend(type_actions.get(failure_type, []))
        return actions

    def _read_runtime_state(self) -> tuple[str, str]:
        if self.driver is None:
            return "", ""
        activity = ""
        package = ""
        try:
            activity = str(self.driver.current_activity)
        except Exception:
            pass
        try:
            package = str(self.driver.current_package)
        except Exception:
            pass
        return activity, package

    def _persist_report(self, analysis: FailureAnalysis, *, test_name: str) -> str:
        self._report_dir.mkdir(parents=True, exist_ok=True)
        safe_name = (test_name or "unknown_test").replace("/", "_").replace("::", "_")
        ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = self._report_dir / f"failure_analysis_{safe_name}_{ts}.json"

        payload = asdict(analysis)
        payload["failure_type"] = analysis.failure_type.value
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

        try:
            import allure

            allure.attach(
                json.dumps(payload, indent=2),
                name=f"failure_analysis_{safe_name}",
                attachment_type=allure.attachment_type.JSON,
            )
        except Exception:
            pass

        return str(path.resolve())

    @staticmethod
    def _format_summary(analysis: FailureAnalysis) -> str:
        lines = [
            "=== Failure Analysis ===",
            f"Type: {analysis.failure_type.value}",
            f"Exception: {analysis.exception_name}",
            f"Message: {analysis.exception_message}",
            f"Activity: {analysis.current_activity}",
            f"Package: {analysis.current_package}",
            "",
            "Probable Causes:",
        ]
        lines.extend(f"  - {cause}" for cause in analysis.probable_causes)
        lines.append("")
        lines.append("Recommended Actions:")
        lines.extend(f"  - {action}" for action in analysis.recommended_actions)
        if analysis.screenshot_path:
            lines.append(f"\nScreenshot: {analysis.screenshot_path}")
        if analysis.page_source_path:
            lines.append(f"Page Source: {analysis.page_source_path}")
        return "\n".join(lines)


def analyze_failure(
    exc: BaseException,
    driver=None,
    *,
    test_name: str = "",
    failed_locator: str = "",
    module: str = _MODULE,
) -> FailureAnalysis:
    """Module-level convenience wrapper."""

    return FailureAnalyzer(driver, module=module).analyze(
        exc,
        test_name=test_name,
        failed_locator=failed_locator,
    )
