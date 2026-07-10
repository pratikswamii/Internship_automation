"""
Enterprise application recovery engine for the Jio Home automation suite.

Provides ordered navigation recovery back to the home screen with full
observability telemetry, failure screenshots, and Allure/HTML-ready summaries.

Recovery is opt-in — invoke via :class:`core.base_test.BaseTest` hooks or
directly through :class:`RecoveryManager`.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, List, Optional, Tuple

from appium.webdriver.common.appiumby import AppiumBy

from config.config import (
    APP_PACKAGE,
    RECOVERY_APP_RELAUNCH_WAIT,
    RECOVERY_LOCATOR_TIMEOUT,
    RECOVERY_MAX_BACK_PRESSES,
    RECOVERY_STEP_PAUSE,
)
from locators.homepage.home_navigation_locators import HomeNavigationLocators
from locators.login.login_locators import LoginLocators
from utils.app_launcher import AppLauncher
from utils.logger import EXECUTION_DIR, get_observability

Locator = Tuple[str, str]
_MODULE = "recovery_manager"


class RecoveryStatus(Enum):
    """Terminal status for a recovery run."""

    ALREADY_HOME = "already_home"
    RECOVERED = "recovered"
    FAILED = "failed"


class RecoveryReason(Enum):
    """Analytics classification for how recovery concluded."""

    HOME_ALREADY_PRESENT = "HOME_ALREADY_PRESENT"
    RECOVERED_BY_BACK = "RECOVERED_BY_BACK"
    RECOVERED_BY_POPUP = "RECOVERED_BY_POPUP"
    RECOVERED_BY_BOTTOM_SHEET = "RECOVERED_BY_BOTTOM_SHEET"
    RECOVERED_BY_RELAUNCH = "RECOVERED_BY_RELAUNCH"
    RECOVERED_BY_ACTIVATE = "RECOVERED_BY_ACTIVATE"
    RECOVERY_FAILED = "RECOVERY_FAILED"


@dataclass
class RecoveryStepResult:
    """Outcome of a single recovery step."""

    step: str
    action: str
    result: str
    success: bool
    duration_seconds: float
    screenshot: str = ""


@dataclass
class RecoveryResult:
    """Aggregate outcome of a full recovery sequence."""

    status: RecoveryStatus
    recovered: bool
    message: str
    total_duration_seconds: float
    reason: RecoveryReason = RecoveryReason.RECOVERY_FAILED
    steps: List[RecoveryStepResult] = field(default_factory=list)
    summary_path: str = ""
    final_activity: str = ""
    final_package: str = ""


# ---------------------------------------------------------------------------
# Known dismiss targets (read-only references to existing locator definitions)
# ---------------------------------------------------------------------------

_KNOWN_POPUPS: List[Tuple[str, Locator]] = [
    ("oops_ok", LoginLocators.OK_BUTTON),
    ("tutorial_next", LoginLocators.NEXT_BUTTON),
    ("tutorial_done", LoginLocators.DONE_BUTTON),
    ("tutorial_get_started", LoginLocators.GET_STARTED_BUTTON),
    ("switch_account_close", HomeNavigationLocators.SWITCH_ACCOUNT_CLOSE),
]

_KNOWN_BOTTOM_SHEETS: List[Tuple[str, Locator]] = [
    ("generic_close", (AppiumBy.ACCESSIBILITY_ID, "Close Button")),
    ("add_device_close", HomeNavigationLocators.ADD_DEVICE_CLOSE),
    ("filter_close", HomeNavigationLocators.FILTER_CLOSE_BTN),
    ("bottom_sheet_close", HomeNavigationLocators.CLOSE_BOTTOM_SHEET),
    ("feedback_close", (AppiumBy.ACCESSIBILITY_ID, "Close")),
]

_HOME_INDICATORS: List[Locator] = [
    (AppiumBy.ACCESSIBILITY_ID, "Home"),
    (AppiumBy.ACCESSIBILITY_ID, "Notifications"),
    (AppiumBy.ACCESSIBILITY_ID, "More"),
]


class RecoveryManager:
    """
    Ordered recovery executor that returns the application to the home screen.

    Parameters
    ----------
    driver:
        Active Appium ``WebDriver`` session.
    module:
        Module name propagated to enterprise observability logs.
    """

    def __init__(self, driver, *, module: str = _MODULE) -> None:
        self.driver = driver
        self.module = module
        self._obs = get_observability()
        self._screenshots_dir = EXECUTION_DIR / "recovery" / "screenshots"
        self._summary_dir = EXECUTION_DIR / "recovery" / "summaries"

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def is_home_screen(self) -> bool:
        """
        Return ``True`` when at least two primary home-tab indicators are visible.

        Mirrors the detection logic used by ``BasePage.is_home_page()`` without
        requiring a page object instance.
        """

        visible_count = 0
        for locator in _HOME_INDICATORS:
            if self._is_locator_visible(locator):
                visible_count += 1
        return visible_count >= 2

    def recover_to_home(self) -> RecoveryResult:
        """
        Execute the six-step recovery sequence and return a structured result.

        Stops immediately when the home screen is detected at any point.
        """

        run_start = time.perf_counter()
        steps: List[RecoveryStepResult] = []

        self._obs.log_step("Application recovery started", module=self.module)
        self._obs.log_navigation(
            "Initiating recover_to_home sequence",
            module=self.module,
        )

        # Step 1 — detect home
        step = self._execute_step(
            step_name="step_1_detect_home",
            action="detect_home_screen",
            handler=self._step_detect_home,
        )
        steps.append(step)
        if step.result == "already_on_home":
            return self._finalize(
                RecoveryStatus.ALREADY_HOME,
                recovered=True,
                message="Already on home screen",
                reason=RecoveryReason.HOME_ALREADY_PRESENT,
                steps=steps,
                run_start=run_start,
            )

        # Step 2 — back navigation
        steps.append(
            self._execute_step(
                step_name="step_2_back_navigation",
                action="android_back_navigation",
                handler=self._step_back_navigation,
            )
        )
        if self.is_home_screen():
            return self._finalize(
                RecoveryStatus.RECOVERED,
                recovered=True,
                message="Recovered via back navigation",
                reason=RecoveryReason.RECOVERED_BY_BACK,
                steps=steps,
                run_start=run_start,
            )

        # Step 3 — close popups
        steps.append(
            self._execute_step(
                step_name="step_3_close_popups",
                action="close_known_popups",
                handler=self._step_close_popups,
            )
        )
        if self.is_home_screen():
            return self._finalize(
                RecoveryStatus.RECOVERED,
                recovered=True,
                message="Recovered after closing popups",
                reason=RecoveryReason.RECOVERED_BY_POPUP,
                steps=steps,
                run_start=run_start,
            )

        # Step 4 — close bottom sheets
        steps.append(
            self._execute_step(
                step_name="step_4_close_bottom_sheets",
                action="close_bottom_sheets",
                handler=self._step_close_bottom_sheets,
            )
        )
        if self.is_home_screen():
            return self._finalize(
                RecoveryStatus.RECOVERED,
                recovered=True,
                message="Recovered after closing bottom sheets",
                reason=RecoveryReason.RECOVERED_BY_BOTTOM_SHEET,
                steps=steps,
                run_start=run_start,
            )

        # Step 5 — relaunch application
        steps.append(
            self._execute_step(
                step_name="step_5_relaunch_app",
                action="relaunch_application",
                handler=self._step_relaunch_app,
            )
        )
        if self.is_home_screen():
            return self._finalize(
                RecoveryStatus.RECOVERED,
                recovered=True,
                message="Recovered after application relaunch",
                reason=RecoveryReason.RECOVERED_BY_RELAUNCH,
                steps=steps,
                run_start=run_start,
            )

        # Step 6 — activate application
        steps.append(
            self._execute_step(
                step_name="step_6_activate_app",
                action="activate_application",
                handler=self._step_activate_app,
            )
        )
        if self.is_home_screen():
            return self._finalize(
                RecoveryStatus.RECOVERED,
                recovered=True,
                message="Recovered after application activation",
                reason=RecoveryReason.RECOVERED_BY_ACTIVATE,
                steps=steps,
                run_start=run_start,
            )

        return self._finalize(
            RecoveryStatus.FAILED,
            recovered=False,
            message="Recovery exhausted — home screen not detected",
            reason=RecoveryReason.RECOVERY_FAILED,
            steps=steps,
            run_start=run_start,
        )

    # ------------------------------------------------------------------
    # Recovery steps
    # ------------------------------------------------------------------

    def _step_detect_home(self) -> Tuple[str, bool]:
        if self.is_home_screen():
            return "already_on_home", True
        return "not_on_home_screen", True

    def _step_back_navigation(self) -> Tuple[str, bool]:
        backs_pressed = 0
        for attempt in range(1, RECOVERY_MAX_BACK_PRESSES + 1):
            if self.is_home_screen():
                return f"home_detected_after_{backs_pressed}_back_presses", True

            try:
                self.driver.back()
                backs_pressed += 1
                time.sleep(RECOVERY_STEP_PAUSE)
            except Exception as exc:
                return f"back_press_failed_on_attempt_{attempt}: {exc}", False

            if self.is_home_screen():
                return f"home_detected_after_{backs_pressed}_back_presses", True

        return f"completed_{backs_pressed}_back_presses_without_home", True

    def _step_close_popups(self) -> Tuple[str, bool]:
        dismissed = self._dismiss_locators(_KNOWN_POPUPS)
        if dismissed:
            time.sleep(RECOVERY_STEP_PAUSE)
            return f"dismissed_popups: {', '.join(dismissed)}", True
        return "no_known_popups_found", True

    def _step_close_bottom_sheets(self) -> Tuple[str, bool]:
        dismissed = self._dismiss_locators(_KNOWN_BOTTOM_SHEETS)
        dismissed.extend(self._dismiss_bottom_sheet_by_uiautomator())
        if dismissed:
            time.sleep(RECOVERY_STEP_PAUSE)
            return f"dismissed_bottom_sheets: {', '.join(dismissed)}", True
        return "no_bottom_sheets_found", True

    def _step_relaunch_app(self) -> Tuple[str, bool]:
        try:
            self.driver.terminate_app(APP_PACKAGE)
            time.sleep(1)
            self.driver.activate_app(APP_PACKAGE)
            time.sleep(RECOVERY_APP_RELAUNCH_WAIT)
            package = self._current_package()
            if package == APP_PACKAGE:
                return f"relaunched_{APP_PACKAGE}", True
            return f"relaunch_package_mismatch: expected={APP_PACKAGE} actual={package}", False
        except Exception as exc:
            return f"relaunch_failed: {exc}", False

    def _step_activate_app(self) -> Tuple[str, bool]:
        try:
            AppLauncher.ensure_app_foreground(self.driver)
            package = self._current_package()
            if package == APP_PACKAGE:
                return f"activated_{APP_PACKAGE}", True
            return f"activation_package_mismatch: expected={APP_PACKAGE} actual={package}", False
        except Exception as exc:
            return f"activation_failed: {exc}", False

    # ------------------------------------------------------------------
    # Step execution + observability
    # ------------------------------------------------------------------

    def _execute_step(
        self,
        step_name: str,
        action: str,
        handler: Callable[[], Tuple[str, bool]],
    ) -> RecoveryStepResult:
        start = time.perf_counter()
        screenshot = ""

        self._obs.log_step(
            f"Recovery {step_name}: {action}",
            module=self.module,
        )
        self._obs.log_action(
            action,
            module=self.module,
            metadata={"step": step_name},
        )

        try:
            result, success = handler()
            duration = time.perf_counter() - start

            self._obs.log_performance(action, duration, module=self.module)

            if success:
                self._obs.log_pass(
                    f"{action} — {result}",
                    module=self.module,
                )
            else:
                screenshot = self._capture_screenshot(step_name, action)
                self._obs.log_fail(
                    f"{action} — {result}",
                    module=self.module,
                    metadata={"screenshot": screenshot} if screenshot else None,
                )

            self._obs.log_navigation(
                f"{action} | result={result} | duration={duration:.3f}s",
                module=self.module,
            )

            return RecoveryStepResult(
                step=step_name,
                action=action,
                result=result,
                success=success,
                duration_seconds=round(duration, 3),
                screenshot=screenshot,
            )

        except Exception as exc:
            duration = time.perf_counter() - start
            screenshot = self._capture_screenshot(step_name, action)

            self._obs.log_fail(
                f"{action} — exception: {exc}",
                module=self.module,
                metadata={"screenshot": screenshot} if screenshot else None,
            )
            self._obs.log_performance(action, duration, module=self.module)
            self._obs.log_navigation(
                f"{action} | result=exception:{exc} | duration={duration:.3f}s",
                module=self.module,
            )

            return RecoveryStepResult(
                step=step_name,
                action=action,
                result=f"exception: {exc}",
                success=False,
                duration_seconds=round(duration, 3),
                screenshot=screenshot,
            )

    def _finalize(
        self,
        status: RecoveryStatus,
        *,
        recovered: bool,
        message: str,
        reason: RecoveryReason,
        steps: List[RecoveryStepResult],
        run_start: float,
    ) -> RecoveryResult:
        total_duration = round(time.perf_counter() - run_start, 3)
        result = RecoveryResult(
            status=status,
            recovered=recovered,
            message=message,
            total_duration_seconds=total_duration,
            reason=reason,
            steps=steps,
            final_activity=self._current_activity(),
            final_package=self._current_package(),
        )

        summary_path = self._persist_recovery_summary(result)
        result.summary_path = summary_path

        if recovered:
            self._obs.log_pass(
                f"Recovery complete — {message} ({total_duration:.3f}s)",
                module=self.module,
            )
        else:
            screenshot = self._capture_screenshot("recovery_final", "recover_to_home")
            self._obs.log_fail(
                f"Recovery failed — {message} ({total_duration:.3f}s)",
                module=self.module,
                metadata={"screenshot": screenshot} if screenshot else None,
            )

        self._obs.log_validation(
            self._format_summary_text(result),
            module=self.module,
        )

        return result

    def _persist_recovery_summary(self, result: RecoveryResult) -> str:
        self._summary_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = self._summary_dir / f"recovery_summary_{ts}.json"

        payload = {
            "status": result.status.value,
            "reason": result.reason.value,
            "recovered": result.recovered,
            "message": result.message,
            "total_duration_seconds": result.total_duration_seconds,
            "final_activity": result.final_activity,
            "final_package": result.final_package,
            "steps": [asdict(step) for step in result.steps],
            "timestamp": ts,
        }

        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

        text_summary = self._format_summary_text(result)
        self._attach_allure_summary(payload, text_summary)

        return str(path.resolve())

    def _attach_allure_summary(self, payload: dict, text_summary: str) -> None:
        try:
            import allure

            allure.attach(
                json.dumps(payload, indent=2),
                name="Recovery Summary",
                attachment_type=allure.attachment_type.JSON,
            )
            allure.attach(
                text_summary,
                name="Recovery Summary (text)",
                attachment_type=allure.attachment_type.TEXT,
            )
        except Exception:
            pass

    @staticmethod
    def _format_summary_text(result: RecoveryResult) -> str:
        lines = [
            "=== Recovery Summary ===",
            f"Status: {result.status.value}",
            f"Reason: {result.reason.value}",
            f"Recovered: {result.recovered}",
            f"Message: {result.message}",
            f"Total Duration: {result.total_duration_seconds:.3f}s",
            f"Final Package: {result.final_package}",
            f"Final Activity: {result.final_activity}",
            "",
            "Steps:",
        ]
        for step in result.steps:
            lines.append(
                f"  - [{step.step}] {step.action} | "
                f"result={step.result} | "
                f"success={step.success} | "
                f"duration={step.duration_seconds:.3f}s"
            )
            if step.screenshot:
                lines.append(f"    screenshot: {step.screenshot}")
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _dismiss_locators(self, targets: List[Tuple[str, Locator]]) -> List[str]:
        dismissed: List[str] = []
        for name, locator in targets:
            if not self._is_locator_visible(locator):
                continue
            if self._try_click(locator):
                dismissed.append(name)
        return dismissed

    def _dismiss_bottom_sheet_by_uiautomator(self) -> List[str]:
        dismissed: List[str] = []
        locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionContains("Bottom Sheet")',
        )
        try:
            elements = self.driver.find_elements(*locator)
        except Exception:
            return dismissed

        if not elements:
            return dismissed

        close_locator = (AppiumBy.ACCESSIBILITY_ID, "Close Button")
        if self._is_locator_visible(close_locator) and self._try_click(close_locator):
            dismissed.append("uiautomator_bottom_sheet_close")

        return dismissed

    def _is_locator_visible(self, locator: Locator) -> bool:
        deadline = time.perf_counter() + RECOVERY_LOCATOR_TIMEOUT
        while time.perf_counter() < deadline:
            try:
                elements = self.driver.find_elements(*locator)
                if any(element.is_displayed() for element in elements):
                    return True
            except Exception:
                pass
            time.sleep(0.2)
        return False

    def _try_click(self, locator: Locator) -> bool:
        try:
            elements = self.driver.find_elements(*locator)
            for element in elements:
                if element.is_displayed():
                    element.click()
                    return True
        except Exception:
            pass
        return False

    def _capture_screenshot(self, step_name: str, action: str) -> str:
        self._screenshots_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        safe_action = action.replace(" ", "_")[:40]
        path = self._screenshots_dir / f"RECOVERY_FAIL_{step_name}_{safe_action}_{ts}.png"

        try:
            self.driver.save_screenshot(str(path))
            resolved = str(path.resolve())
            self._obs.log_screenshot(
                path.name,
                resolved,
                module=self.module,
                attach_allure=True,
            )
            return resolved
        except Exception as exc:
            self._obs.log_warning(
                f"Recovery screenshot skipped: {exc}",
                module=self.module,
            )
            return ""

    def _current_activity(self) -> str:
        try:
            return str(self.driver.current_activity)
        except Exception:
            return ""

    def _current_package(self) -> str:
        try:
            return str(self.driver.current_package)
        except Exception:
            return ""


def recover_to_home(driver, *, module: str = _MODULE) -> RecoveryResult:
    """Module-level convenience wrapper around :meth:`RecoveryManager.recover_to_home`."""

    return RecoveryManager(driver, module=module).recover_to_home()
