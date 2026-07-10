"""
Enterprise self-healing interaction layer for Appium Android automation.

Provides ``safe_click``, ``safe_send_keys``, ``safe_get_text``, and wait helpers
with an ordered six-attempt recovery pipeline. Each attempt performs the full
interaction and emits structured observability telemetry via
:class:`utils.logger.EnterpriseObservability`.

Fallback order (per action)
---------------------------
1. Standard locator wait + native interaction
2. Retry find + native interaction
3. Scroll until visible + retry interaction
4. Re-locate element (stale-safe fresh lookup)
5. Android UiAutomator alternative locator + interaction
6. Coordinate-based tap / bounds-resolved interaction (final fallback)

Existing ``BasePage.click()``, ``enter_text()``, and ``get_text()`` are
unchanged. Opt in via ``BasePage.safe_*`` wrappers or the module-level
helpers exported below.
"""

from __future__ import annotations

import re
import time
import traceback
from datetime import datetime
from enum import Enum
from typing import Any, Callable, List, Literal, Optional, Tuple

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
)
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.config import (
    SELF_HEALING_MAX_SCROLLS,
    SELF_HEALING_RETRY_COUNT,
    SELF_HEALING_RETRY_INTERVAL,
)
from utils.logger import EXECUTION_DIR, get_observability
from utils.smart_scroll import SmartScroll

Locator = Tuple[str, str]
WaitCondition = Literal["presence", "visible", "clickable"]

_TOTAL_ATTEMPTS = 6


class HealingStrategy(Enum):
    """Ordered recovery strategies — index matches attempt number (1-based)."""

    STANDARD = "standard_action"
    RETRY_FIND = "retry_action"
    SCROLL_VISIBLE = "scroll_and_retry"
    RELOCATE = "relocate_element"
    UIAUTOMATOR = "uiautomator_lookup"
    COORDINATE = "coordinate_click"


_RECOVERY_ACTIONS: List[str] = [strategy.value for strategy in HealingStrategy]


class SelfHealingEngine:
    """
    Ordered fallback executor for flaky mobile element interactions.

    Parameters
    ----------
    driver:
        Appium ``WebDriver`` session.
    module:
        Logger module name propagated to enterprise observability blocks.
    """

    def __init__(self, driver, *, module: str = "self_healing") -> None:
        self.driver = driver
        self.module = module
        self._obs = get_observability()
        self._screenshots_dir = EXECUTION_DIR / "screenshots"

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def safe_click(
        self,
        locator: Locator,
        timeout: int = 20,
        *,
        retry_count: Optional[int] = None,
        retry_interval: Optional[float] = None,
    ) -> None:
        """Click an element using the six-attempt self-healing pipeline."""

        retries, interval = self._resolve_retry_settings(retry_count, retry_interval)
        label = self._locator_label(locator)

        self._obs.log_action(
            "Self-healing click started",
            module=self.module,
            metadata=self._action_metadata(label, timeout, retries, interval),
        )

        def _execute(strategy: HealingStrategy) -> None:
            element = self._resolve_element(
                strategy,
                locator,
                timeout,
                retries,
                interval,
                condition="clickable",
            )
            if strategy == HealingStrategy.COORDINATE:
                self._tap_element_center(element)
            else:
                element.click()

        self._run_pipeline("click", locator, _execute)
        self._obs.log_pass("Self-healing click succeeded", module=self.module)

    def safe_send_keys(
        self,
        locator: Locator,
        text: str,
        timeout: int = 20,
        *,
        retry_count: Optional[int] = None,
        retry_interval: Optional[float] = None,
    ) -> None:
        """Enter text using the six-attempt self-healing pipeline."""

        retries, interval = self._resolve_retry_settings(retry_count, retry_interval)
        label = self._locator_label(locator)
        masked = self._mask_text(str(text))

        self._obs.log_action(
            "Self-healing send keys started",
            module=self.module,
            metadata={
                **self._action_metadata(label, timeout, retries, interval),
                "masked_value": masked,
            },
        )

        def _execute(strategy: HealingStrategy) -> None:
            element = self._resolve_element(
                strategy,
                locator,
                timeout,
                retries,
                interval,
                condition="clickable",
            )
            if strategy == HealingStrategy.COORDINATE:
                self._tap_element_center(element)
            else:
                element.click()

            time.sleep(0.5)
            try:
                element.clear()
            except Exception:
                pass

            try:
                element.send_keys(text)
            except Exception:
                self._obs.log_warning(
                    "send_keys failed; falling back to mobile:type",
                    module=self.module,
                )
                self.driver.execute_script("mobile: type", {"text": text})

        self._run_pipeline("send_keys", locator, _execute)
        self._obs.log_pass("Self-healing text entry succeeded", module=self.module)

    def safe_get_text(
        self,
        locator: Locator,
        timeout: int = 20,
        *,
        retry_count: Optional[int] = None,
        retry_interval: Optional[float] = None,
    ) -> str:
        """Read element text using the six-attempt self-healing pipeline."""

        retries, interval = self._resolve_retry_settings(retry_count, retry_interval)
        label = self._locator_label(locator)

        self._obs.log_action(
            "Self-healing get text started",
            module=self.module,
            metadata=self._action_metadata(label, timeout, retries, interval),
        )

        captured: List[str] = []

        def _execute(strategy: HealingStrategy) -> None:
            element = self._resolve_element(
                strategy,
                locator,
                timeout,
                retries,
                interval,
                condition="visible",
            )
            captured.append(element.text)

        self._run_pipeline("get_text", locator, _execute)
        text = captured[0]
        self._obs.log_pass(
            f"Self-healing get text succeeded: '{text}'",
            module=self.module,
        )
        return text

    def safe_find_element(
        self,
        locator: Locator,
        timeout: int = 20,
        *,
        retry_count: Optional[int] = None,
        retry_interval: Optional[float] = None,
    ) -> Any:
        """Resolve an element via the healing pipeline (presence condition)."""

        return self._safe_wait(
            locator,
            timeout,
            "presence",
            retry_count,
            retry_interval,
            log_action="find",
        )

    def safe_wait_for_element(
        self,
        locator: Locator,
        timeout: int = 20,
        *,
        retry_count: Optional[int] = None,
        retry_interval: Optional[float] = None,
    ) -> Any:
        """Wait until element is present using the healing pipeline."""

        return self._safe_wait(locator, timeout, "presence", retry_count, retry_interval)

    def safe_wait_for_clickable(
        self,
        locator: Locator,
        timeout: int = 20,
        *,
        retry_count: Optional[int] = None,
        retry_interval: Optional[float] = None,
    ) -> Any:
        """Wait until element is clickable using the healing pipeline."""

        return self._safe_wait(locator, timeout, "clickable", retry_count, retry_interval)

    def safe_wait_for_visible(
        self,
        locator: Locator,
        timeout: int = 20,
        *,
        retry_count: Optional[int] = None,
        retry_interval: Optional[float] = None,
    ) -> Any:
        """Wait until element is visible using the healing pipeline."""

        return self._safe_wait(locator, timeout, "visible", retry_count, retry_interval)

    def _safe_wait(
        self,
        locator: Locator,
        timeout: int,
        condition: WaitCondition,
        retry_count: Optional[int],
        retry_interval: Optional[float],
        *,
        log_action: Optional[str] = None,
    ) -> Any:
        retries, interval = self._resolve_retry_settings(retry_count, retry_interval)
        label = self._locator_label(locator)
        action = log_action or f"wait_for_{condition}"
        resolved: List[Any] = []

        self._obs.log_action(
            f"Self-healing {action} started",
            module=self.module,
            metadata=self._action_metadata(label, timeout, retries, interval),
        )

        def _execute(strategy: HealingStrategy) -> None:
            resolved.append(
                self._resolve_element(
                    strategy,
                    locator,
                    timeout,
                    retries,
                    interval,
                    condition=condition,
                )
            )

        self._run_pipeline(action, locator, _execute)
        self._obs.log_pass(
            f"Self-healing {action} succeeded",
            module=self.module,
        )
        return resolved[0]

    # ------------------------------------------------------------------
    # Action pipeline
    # ------------------------------------------------------------------

    def _run_pipeline(
        self,
        action: str,
        locator: Locator,
        executor: Callable[[HealingStrategy], None],
    ) -> None:
        """Execute *action* across all six healing attempts."""

        label = self._locator_label(locator)
        last_error: Optional[Exception] = None
        start = time.perf_counter()

        for attempt in range(1, _TOTAL_ATTEMPTS + 1):
            strategy = HealingStrategy(_RECOVERY_ACTIONS[attempt - 1])
            recovery_action = (
                _RECOVERY_ACTIONS[attempt]
                if attempt < _TOTAL_ATTEMPTS
                else "exhausted"
            )

            self._log_attempt_start(action, attempt, strategy.value, label)

            try:
                executor(strategy)
                duration = time.perf_counter() - start

                self._log_attempt_success(action, attempt, strategy.value)

                self._obs.log_performance(
                    f"safe_{action}",
                    duration,
                    module=self.module,
                )
                return

            except Exception as exc:
                last_error = exc
                self._log_attempt_failure(
                    action=action,
                    attempt=attempt,
                    strategy=strategy.value,
                    failure_reason=str(exc),
                    recovery_action=recovery_action,
                )

        screenshot = self._capture_failure_screenshot(locator, action)
        self._obs.log_failure_diagnostics(
            test_name=self._obs.current_test or "unknown",
            exception_type=type(last_error).__name__ if last_error else "NoSuchElementException",
            exception_message=(
                str(last_error) if last_error else f"Element not found: {label}"
            ),
            failed_locator=label,
            current_activity=self._current_activity(),
            current_package=self._current_package(),
            screenshot_path=screenshot,
            stack_trace=traceback.format_exc(),
            module=self.module,
        )
        self._obs.log_fail(
            f"Self-healing {action} exhausted all {_TOTAL_ATTEMPTS} attempts",
            module=self.module,
            metadata={"locator": label, "screenshot": screenshot},
        )

        if last_error:
            raise last_error
        raise NoSuchElementException(f"Self-healing {action} failed for locator: {label}")

    # ------------------------------------------------------------------
    # Observability helpers
    # ------------------------------------------------------------------

    def _log_attempt_start(
        self,
        action: str,
        attempt: int,
        strategy: str,
        locator_label: str,
    ) -> None:
        self._obs.log_step(
            f"Self-healing {action} — attempt {attempt}/{_TOTAL_ATTEMPTS} ({strategy})",
            module=self.module,
        )
        self._obs.log_action(
            f"Executing recovery strategy: {strategy}",
            module=self.module,
            metadata={
                "action": action,
                "attempt": attempt,
                "strategy": strategy,
                "locator": locator_label,
            },
        )

    def _log_attempt_success(
        self,
        action: str,
        attempt: int,
        strategy: str,
    ) -> None:
        self._obs.log_pass(
            f"Self-healing {action} attempt {attempt}/{_TOTAL_ATTEMPTS} "
            f"succeeded via {strategy}",
            module=self.module,
        )

    def _log_attempt_failure(
        self,
        action: str,
        attempt: int,
        strategy: str,
        failure_reason: str,
        recovery_action: str,
    ) -> None:
        self._obs.log_retry(
            action=action,
            attempt=attempt,
            failure_cause=failure_reason,
            recovery_result=recovery_action,
            module=self.module,
        )
        self._obs.log_fail(
            f"Self-healing {action} attempt {attempt}/{_TOTAL_ATTEMPTS} "
            f"failed via {strategy}",
            module=self.module,
            metadata={
                "action": action,
                "attempt": attempt,
                "strategy": strategy,
                "failure_reason": failure_reason,
                "recovery_action": recovery_action,
            },
        )

    # ------------------------------------------------------------------
    # Element resolution strategies
    # ------------------------------------------------------------------

    def _resolve_element(
        self,
        strategy: HealingStrategy,
        locator: Locator,
        timeout: int,
        retry_count: int,
        retry_interval: float,
        *,
        condition: WaitCondition = "clickable",
    ) -> Any:
        if strategy == HealingStrategy.STANDARD:
            return self._strategy_standard(locator, timeout, condition)
        if strategy == HealingStrategy.RETRY_FIND:
            return self._strategy_retry_find(locator, retry_count, retry_interval)
        if strategy == HealingStrategy.SCROLL_VISIBLE:
            return self._strategy_scroll_visible(locator, retry_count, retry_interval)
        if strategy == HealingStrategy.RELOCATE:
            return self._strategy_relocate(locator, timeout, retry_count, retry_interval, condition)
        if strategy == HealingStrategy.UIAUTOMATOR:
            return self._strategy_uiautomator(locator, timeout, condition)
        if strategy == HealingStrategy.COORDINATE:
            return self._strategy_coordinate(locator)
        raise ValueError(f"Unknown healing strategy: {strategy}")

    def _strategy_standard(
        self,
        locator: Locator,
        timeout: int,
        condition: WaitCondition,
    ) -> Any:
        return WebDriverWait(self.driver, timeout).until(
            self._expected_condition(condition)(locator)
        )

    def _strategy_retry_find(
        self,
        locator: Locator,
        retry_count: int,
        retry_interval: float,
    ) -> Any:
        last_exc: Optional[Exception] = None
        for sub_attempt in range(1, retry_count + 1):
            try:
                element = self.driver.find_element(*locator)
                if element.is_displayed():
                    return element
                last_exc = NoSuchElementException("Element found but not displayed")
            except Exception as exc:
                last_exc = exc

            if sub_attempt < retry_count:
                time.sleep(retry_interval)

        if last_exc:
            raise last_exc
        raise NoSuchElementException("Retry find exhausted")

    def _strategy_scroll_visible(
        self,
        locator: Locator,
        retry_count: int,
        retry_interval: float,
    ) -> Any:
        page = _PageAdapter(self.driver)
        element = SmartScroll.scroll_until_visible(
            page,
            locator,
            max_scrolls=SELF_HEALING_MAX_SCROLLS,
        )
        if element is None:
            raise NoSuchElementException(
                f"Element not visible after {SELF_HEALING_MAX_SCROLLS} scrolls"
            )

        last_exc: Optional[Exception] = None
        for sub_attempt in range(1, retry_count + 1):
            try:
                if element.is_displayed():
                    return element
                element = self.driver.find_element(*locator)
                if element.is_displayed():
                    return element
                last_exc = NoSuchElementException("Element not displayed after scroll")
            except StaleElementReferenceException:
                element = self.driver.find_element(*locator)
            except Exception as exc:
                last_exc = exc

            if sub_attempt < retry_count:
                time.sleep(retry_interval)

        if last_exc:
            raise last_exc
        raise NoSuchElementException("Scroll and retry exhausted")

    def _strategy_relocate(
        self,
        locator: Locator,
        timeout: int,
        retry_count: int,
        retry_interval: float,
        condition: WaitCondition,
    ) -> Any:
        last_exc: Optional[Exception] = None
        slice_timeout = max(1, timeout // max(retry_count, 1))

        for sub_attempt in range(1, retry_count + 1):
            try:
                element = WebDriverWait(self.driver, slice_timeout).until(
                    self._expected_condition(condition)(locator)
                )
                return element
            except StaleElementReferenceException:
                try:
                    return self.driver.find_element(*locator)
                except Exception as exc:
                    last_exc = exc
            except Exception as exc:
                last_exc = exc

            if sub_attempt < retry_count:
                time.sleep(retry_interval)

        if last_exc:
            raise last_exc
        raise NoSuchElementException("Re-locate element exhausted")

    def _strategy_coordinate(self, locator: Locator) -> Any:
        elements = self.driver.find_elements(*locator)
        alt = self.to_uiautomator_locator(locator)
        if alt is not None:
            elements = elements or self.driver.find_elements(*alt)

        for element in elements:
            try:
                size = element.size
                if size.get("width", 0) > 0 and size.get("height", 0) > 0:
                    return element
            except StaleElementReferenceException:
                continue

        raise NoSuchElementException(
            "Coordinate strategy found no element with valid bounds"
        )

    def _strategy_uiautomator(
        self,
        locator: Locator,
        timeout: int,
        condition: WaitCondition,
    ) -> Any:
        alt_locator = self.to_uiautomator_locator(locator)
        if alt_locator is None:
            raise NoSuchElementException(
                f"No explicit UiAutomator conversion for locator: {self._locator_label(locator)}"
            )

        return WebDriverWait(self.driver, timeout).until(
            self._expected_condition(condition)(alt_locator)
        )

    # ------------------------------------------------------------------
    # UiAutomator conversion (explicit mappings only)
    # ------------------------------------------------------------------

    @staticmethod
    def to_uiautomator_locator(locator: Locator) -> Optional[Locator]:
        """
        Convert a supported locator to an explicit Android UiAutomator selector.

        Returns ``None`` when no safe, explicit mapping exists. Original
        locators are never passed through unchanged.
        """
        by, value = locator

        if by == AppiumBy.ANDROID_UIAUTOMATOR:
            return locator

        if by == AppiumBy.ACCESSIBILITY_ID:
            return (
                AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().description("{SelfHealingEngine._escape(value)}")',
            )

        if by in (AppiumBy.ID, "-android id"):
            return (
                AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().resourceId("{SelfHealingEngine._escape(value)}")',
            )

        if str(by).lower() in ("text", "android_text"):
            return (
                AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().text("{SelfHealingEngine._escape(value)}")',
            )

        if by in (AppiumBy.XPATH, "xpath"):
            return SelfHealingEngine._xpath_to_uiautomator(value)

        return None

    @staticmethod
    def _xpath_to_uiautomator(xpath: str) -> Optional[Locator]:
        """Extract explicit Android attributes from XPath when possible."""

        resource_id = re.search(r'@resource-id="([^"]+)"', xpath)
        if resource_id:
            return (
                AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().resourceId("{SelfHealingEngine._escape(resource_id.group(1))}")',
            )

        content_desc = re.search(r'@content-desc="([^"]+)"', xpath)
        if content_desc:
            return (
                AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().description("{SelfHealingEngine._escape(content_desc.group(1))}")',
            )

        content_desc_contains = re.search(
            r'contains\(@content-desc,\s*"([^"]+)"\)',
            xpath,
        )
        if content_desc_contains:
            return (
                AppiumBy.ANDROID_UIAUTOMATOR,
                (
                    'new UiSelector().descriptionContains('
                    f'"{SelfHealingEngine._escape(content_desc_contains.group(1))}")'
                ),
            )

        text_exact = re.search(r'@text="([^"]+)"', xpath)
        if text_exact:
            return (
                AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().text("{SelfHealingEngine._escape(text_exact.group(1))}")',
            )

        text_contains = re.search(r'contains\(@text,\s*"([^"]+)"\)', xpath)
        if text_contains:
            return (
                AppiumBy.ANDROID_UIAUTOMATOR,
                (
                    'new UiSelector().textContains('
                    f'"{SelfHealingEngine._escape(text_contains.group(1))}")'
                ),
            )

        return None

    @staticmethod
    def _escape(value: str) -> str:
        return str(value).replace("\\", "\\\\").replace('"', '\\"')

    @staticmethod
    def _expected_condition(condition: WaitCondition):
        return {
            "presence": EC.presence_of_element_located,
            "visible": EC.visibility_of_element_located,
            "clickable": EC.element_to_be_clickable,
        }[condition]

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _resolve_retry_settings(
        self,
        retry_count: Optional[int],
        retry_interval: Optional[float],
    ) -> Tuple[int, float]:
        return (
            retry_count if retry_count is not None else SELF_HEALING_RETRY_COUNT,
            retry_interval if retry_interval is not None else SELF_HEALING_RETRY_INTERVAL,
        )

    @staticmethod
    def _action_metadata(
        label: str,
        timeout: int,
        retries: int,
        interval: float,
    ) -> dict:
        return {
            "locator": label,
            "timeout": f"{timeout}s",
            "retry_count": retries,
            "retry_interval": f"{interval}s",
            "max_scrolls": SELF_HEALING_MAX_SCROLLS,
        }

    def _tap_element_center(self, element: Any) -> None:
        location = element.location
        size = element.size
        x = location["x"] + size["width"] // 2
        y = location["y"] + size["height"] // 2
        self.driver.tap([(x, y)])

    def _capture_failure_screenshot(self, locator: Locator, action: str) -> str:
        self._screenshots_dir.mkdir(parents=True, exist_ok=True)
        label = re.sub(r"[^\w\-]", "_", self._locator_label(locator))[:60]
        ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = self._screenshots_dir / f"HEALING_FAIL_{action}_{label}_{ts}.png"

        try:
            self.driver.save_screenshot(str(path))
            self._obs.log_screenshot(
                path.name,
                str(path.resolve()),
                module=self.module,
                attach_allure=True,
            )
            return str(path.resolve())
        except Exception as exc:
            self._obs.log_warning(
                f"Failure screenshot capture skipped: {exc}",
                module=self.module,
            )
            return ""

    @staticmethod
    def _locator_label(locator: Locator) -> str:
        try:
            return str(locator[1]) if len(locator) > 1 else str(locator)
        except Exception:
            return str(locator)

    @staticmethod
    def _mask_text(text: str) -> str:
        if not text:
            return ""
        if len(text) <= 4:
            return "*" * len(text)
        return text[:2] + "*" * (len(text) - 4) + text[-2:]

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


class _PageAdapter:
    """Minimal adapter so SmartScroll can operate without a full page object."""

    def __init__(self, driver) -> None:
        self.driver = driver

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)


# ---------------------------------------------------------------------------
# Module-level convenience API (standalone use without BasePage)
# ---------------------------------------------------------------------------

def _engine(driver, module: str) -> SelfHealingEngine:
    return SelfHealingEngine(driver, module=module)


def safe_click(
    driver,
    locator: Locator,
    timeout: int = 20,
    *,
    module: str = "self_healing",
    retry_count: Optional[int] = None,
    retry_interval: Optional[float] = None,
) -> None:
    """Module-level wrapper around :meth:`SelfHealingEngine.safe_click`."""

    _engine(driver, module).safe_click(
        locator,
        timeout,
        retry_count=retry_count,
        retry_interval=retry_interval,
    )


def safe_send_keys(
    driver,
    locator: Locator,
    text: str,
    timeout: int = 20,
    *,
    module: str = "self_healing",
    retry_count: Optional[int] = None,
    retry_interval: Optional[float] = None,
) -> None:
    """Module-level wrapper around :meth:`SelfHealingEngine.safe_send_keys`."""

    _engine(driver, module).safe_send_keys(
        locator,
        text,
        timeout,
        retry_count=retry_count,
        retry_interval=retry_interval,
    )


def safe_get_text(
    driver,
    locator: Locator,
    timeout: int = 20,
    *,
    module: str = "self_healing",
    retry_count: Optional[int] = None,
    retry_interval: Optional[float] = None,
) -> str:
    """Module-level wrapper around :meth:`SelfHealingEngine.safe_get_text`."""

    return _engine(driver, module).safe_get_text(
        locator,
        timeout,
        retry_count=retry_count,
        retry_interval=retry_interval,
    )


def safe_wait_for_element(
    driver,
    locator: Locator,
    timeout: int = 20,
    *,
    module: str = "self_healing",
    retry_count: Optional[int] = None,
    retry_interval: Optional[float] = None,
) -> Any:
    """Module-level wrapper around :meth:`SelfHealingEngine.safe_wait_for_element`."""

    return _engine(driver, module).safe_wait_for_element(
        locator,
        timeout,
        retry_count=retry_count,
        retry_interval=retry_interval,
    )


def safe_wait_for_clickable(
    driver,
    locator: Locator,
    timeout: int = 20,
    *,
    module: str = "self_healing",
    retry_count: Optional[int] = None,
    retry_interval: Optional[float] = None,
) -> Any:
    """Module-level wrapper around :meth:`SelfHealingEngine.safe_wait_for_clickable`."""

    return _engine(driver, module).safe_wait_for_clickable(
        locator,
        timeout,
        retry_count=retry_count,
        retry_interval=retry_interval,
    )


def safe_wait_for_visible(
    driver,
    locator: Locator,
    timeout: int = 20,
    *,
    module: str = "self_healing",
    retry_count: Optional[int] = None,
    retry_interval: Optional[float] = None,
) -> Any:
    """Module-level wrapper around :meth:`SelfHealingEngine.safe_wait_for_visible`."""

    return _engine(driver, module).safe_wait_for_visible(
        locator,
        timeout,
        retry_count=retry_count,
        retry_interval=retry_interval,
    )
