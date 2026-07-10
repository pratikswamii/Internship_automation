import time
import traceback

from appium.webdriver.common.appiumby import AppiumBy

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium.common.exceptions import (
    TimeoutException,
    StaleElementReferenceException,
)
from utils.navigation_helper import (
    NavigationHelper
)


from utils.logger import get_logger, get_observability
from utils.self_healing import SelfHealingEngine


logger = get_logger(__name__)
_obs = get_observability()
_MODULE = __name__


def _mask_text(text: str) -> str:
    if not text:
        return ""
    if len(text) <= 4:
        return "*" * len(text)
    return text[:2] + "*" * (len(text) - 4) + text[-2:]


class BasePage:

    def __init__(self, driver):
        self.driver = driver
        self.logger = logger
        self._healing = SelfHealingEngine(driver, module=_MODULE)
        self._recovery_manager = None

    def get_recovery_manager(self):
        """Lazy opt-in access to :class:`utils.recovery_manager.RecoveryManager`."""

        if self._recovery_manager is None:
            from utils.recovery_manager import RecoveryManager

            self._recovery_manager = RecoveryManager(self.driver, module=_MODULE)
        return self._recovery_manager

    def _enterprise_retry_policy(self, policy=None):
        from utils.retry_manager import RetryPolicy

        return policy or RetryPolicy.fixed(max_retries=0)

    def _run_enterprise_action(self, action_name, fn, *, policy=None, metadata=None):
        from utils.retry_manager import retry_action

        result = retry_action(
            fn,
            policy=self._enterprise_retry_policy(policy),
            action_name=action_name,
            module=_MODULE,
            metadata=metadata,
            reraise=True,
        )
        return result.value

    # =========================================================
    # INTERNAL HELPERS
    # =========================================================

    def _current_screen(self) -> str:
        try:
            return str(self.driver.current_activity)
        except Exception:
            return "unknown"

    def _locator_label(self, locator) -> str:
        try:
            return str(locator[1]) if isinstance(locator, (tuple, list)) and len(locator) > 1 else str(locator)
        except Exception:
            return str(locator)

    # =========================================================
    # WAIT METHODS
    # =========================================================

    def wait_for_element(self, locator, timeout=20, *, _internal: bool = False):

        label = self._locator_label(locator)
        screen = self._current_screen()
        start = time.perf_counter()

        if not _internal:
            _obs.log_wait(
                "Waiting For Element",
                module=_MODULE,
                metadata={
                    "locator": label,
                    "screen": screen,
                    "timeout": f"{timeout}s",
                },
            )

        try:
            with _obs.suppress_nested():
                element = WebDriverWait(
                    self.driver,
                    timeout,
                ).until(
                    EC.visibility_of_element_located(locator)
                )

            duration = time.perf_counter() - start
            if not _internal:
                _obs.log_pass("Element Visible", module=_MODULE)
                _obs.log_performance(f"WAIT_FOR_ELEMENT", duration, module=_MODULE)
            return element

        except TimeoutException as exc:
            duration = time.perf_counter() - start
            if not _internal:
                _obs.log_fail(
                    "Element Not Visible",
                    module=_MODULE,
                    metadata={
                        "locator": label,
                        "timeout": f"{timeout}s",
                        "duration": f"{duration:.3f}s",
                    },
                )
                _obs.log_exception("Wait for element failed", exc, module=_MODULE)
            raise

    def wait_for_clickable(self, locator, timeout=20, *, _internal: bool = False):

        label = self._locator_label(locator)
        screen = self._current_screen()
        start = time.perf_counter()

        if not _internal:
            _obs.log_wait(
                "Waiting For Clickable Element",
                module=_MODULE,
                metadata={
                    "locator": label,
                    "screen": screen,
                    "timeout": f"{timeout}s",
                },
            )

        try:
            with _obs.suppress_nested():
                element = WebDriverWait(
                    self.driver,
                    timeout,
                ).until(
                    EC.element_to_be_clickable(locator)
                )

            duration = time.perf_counter() - start
            if not _internal:
                _obs.log_pass("Element Clickable", module=_MODULE)
                _obs.log_performance("WAIT_FOR_CLICKABLE", duration, module=_MODULE)
            return element

        except TimeoutException as exc:
            duration = time.perf_counter() - start
            if not _internal:
                _obs.log_fail(
                    "Element Not Clickable",
                    module=_MODULE,
                    metadata={
                        "locator": label,
                        "timeout": f"{timeout}s",
                    },
                )
                _obs.log_exception("Wait for clickable failed", exc, module=_MODULE)
            raise

    def wait_until_enabled(self, locator, timeout=30):

        label = self._locator_label(locator)
        _obs.log_wait(
            "Waiting Until Element Enabled",
            module=_MODULE,
            metadata={"locator": label, "timeout": f"{timeout}s"},
        )

        start = time.perf_counter()
        end_time = time.time() + timeout

        while time.time() < end_time:
            try:
                with _obs.suppress_nested():
                    element = self.wait_for_element(locator, _internal=True)

                if element.is_enabled():
                    duration = time.perf_counter() - start
                    _obs.log_pass("Element Enabled", module=_MODULE)
                    _obs.log_performance("WAIT_UNTIL_ENABLED", duration, module=_MODULE)
                    return True

            except Exception:
                pass

            time.sleep(1)

        duration = time.perf_counter() - start
        _obs.log_fail(
            "Element Not Enabled",
            module=_MODULE,
            metadata={"locator": label, "timeout": f"{timeout}s"},
        )
        _obs.log_performance("WAIT_UNTIL_ENABLED", duration, module=_MODULE)
        raise Exception(f"Element not enabled: {locator}")

    # =========================================================
    # CLICK METHODS
    # =========================================================

    def click(self, locator, timeout=20):

        label = self._locator_label(locator)
        screen = self._current_screen()
        start = time.perf_counter()

        _obs.log_action(
            "Clicking Element",
            module=_MODULE,
            metadata={
                "locator": label,
                "screen": screen,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            },
        )

        try:
            with _obs.suppress_nested():
                element = self.wait_for_clickable(locator, timeout, _internal=True)
                element.click()

            duration = time.perf_counter() - start
            _obs.log_pass("Element Clicked Successfully", module=_MODULE)
            _obs.log_performance("click", duration, module=_MODULE)

        except Exception as exc:
            _obs.log_fail(
                "Unable To Click Element",
                module=_MODULE,
                metadata={
                    "locator": label,
                    "screen": screen,
                    "exception": type(exc).__name__,
                },
            )
            _obs.log_exception(
                "Click failed",
                exc,
                module=_MODULE,
                metadata={"locator": label, "stack_trace": traceback.format_exc()},
            )
            raise

    def wait_and_click(self, locator, timeout=20):
        self.click(locator, timeout)

    def retry_click(self, locator, retries=3):

        label = self._locator_label(locator)
        last_exc = None

        for attempt in range(1, retries + 1):
            try:
                self.click(locator)
                if attempt > 1:
                    _obs.log_retry(
                        "click",
                        attempt,
                        str(last_exc) if last_exc else "unknown",
                        "recovered",
                        module=_MODULE,
                    )
                return

            except Exception as exc:
                last_exc = exc
                _obs.log_retry(
                    "click",
                    attempt,
                    str(exc),
                    "retrying" if attempt < retries else "failed",
                    module=_MODULE,
                )
                time.sleep(2)

        _obs.log_fail(
            f"Unable to click after {retries} retries",
            module=_MODULE,
            metadata={"locator": label},
        )
        raise Exception(f"Unable to click locator: {locator}")

    def click_if_visible(self, locator, timeout=5):

        if self.is_visible(locator, timeout):
            self.click(locator)
            return True

        return False

    def click_right_side_of_element(self, locator, x_offset=0.85):

        label = self._locator_label(locator)
        start = time.perf_counter()

        _obs.log_action(
            "Clicking Right Side Of Element",
            module=_MODULE,
            metadata={"locator": label, "x_offset": x_offset},
        )

        try:
            with _obs.suppress_nested():
                element = self.wait_for_element(locator, _internal=True)

            location = element.location
            size = element.size
            click_x = location["x"] + int(size["width"] * x_offset)
            click_y = location["y"] + int(size["height"] / 2)
            self.driver.tap([(click_x, click_y)])

            duration = time.perf_counter() - start
            _obs.log_pass("Right-side tap successful", module=_MODULE)
            _obs.log_performance("click_right_side", duration, module=_MODULE)

        except Exception as exc:
            _obs.log_fail("Right-side tap failed", module=_MODULE)
            _obs.log_exception("Right-side click failed", exc, module=_MODULE)
            raise

    # =========================================================
    # TEXT METHODS
    # =========================================================

    def clear(self, locator):
        with _obs.suppress_nested():
            element = self.wait_for_element(locator, _internal=True)
        element.clear()

    def replace_text(
            self,
            locator,
            new_text
    ):

        element = self.wait_for_element(locator)

        element.click()

        self.sleep(1)

        try:
            element.clear()
        except:
            pass

        try:
            element.send_keys(new_text)

        except Exception:

            self.driver.execute_script(
                "mobile: type",
                {
                    "text": new_text
                }
            )


    def enter_text(self, locator, text):

        label = self._locator_label(locator)
        masked = _mask_text(str(text))
        start = time.perf_counter()

        _obs.log_action(
            "Entering Text",
            module=_MODULE,
            metadata={"field": label, "masked_value": masked},
        )

        try:
            with _obs.suppress_nested():
                element = self.wait_for_element(locator, _internal=True)

            element.click()
            time.sleep(1)

            try:
                element.clear()
            except Exception:
                pass

            try:
                element.send_keys(text)
            except Exception:
                _obs.log_warning(
                    f"send_keys failed for {label}; falling back to mobile:type",
                    module=_MODULE,
                )
                self.driver.execute_script("mobile: type", {"text": text})

            duration = time.perf_counter() - start
            _obs.log_pass("Text Entered Successfully", module=_MODULE)
            _obs.log_performance("send_keys", duration, module=_MODULE)

        except Exception as exc:
            _obs.log_fail("Text Entry Failed", module=_MODULE, metadata={"field": label})
            _obs.log_exception("enter_text failed", exc, module=_MODULE)
            raise

    def safe_send_keys(self, locator, text, timeout=20, *, retry_count=None, retry_interval=None, policy=None):
        label = self._locator_label(locator)
        self._run_enterprise_action(
            "safe_send_keys",
            lambda: self._healing.safe_send_keys(
                locator,
                text,
                timeout=timeout,
                retry_count=retry_count,
                retry_interval=retry_interval,
            ),
            policy=policy,
            metadata={"locator": label},
        )

    def safe_click(self, locator, timeout=20, *, retry_count=None, retry_interval=None, policy=None):
        label = self._locator_label(locator)
        self._run_enterprise_action(
            "safe_click",
            lambda: self._healing.safe_click(
                locator,
                timeout=timeout,
                retry_count=retry_count,
                retry_interval=retry_interval,
            ),
            policy=policy,
            metadata={"locator": label},
        )

    def safe_get_text(self, locator, timeout=20, *, retry_count=None, retry_interval=None, policy=None):
        label = self._locator_label(locator)
        return self._run_enterprise_action(
            "safe_get_text",
            lambda: self._healing.safe_get_text(
                locator,
                timeout=timeout,
                retry_count=retry_count,
                retry_interval=retry_interval,
            ),
            policy=policy,
            metadata={"locator": label},
        )

    def safe_find_element(self, locator, timeout=20, *, retry_count=None, retry_interval=None, policy=None):
        label = self._locator_label(locator)
        return self._run_enterprise_action(
            "safe_find_element",
            lambda: self._healing.safe_find_element(
                locator,
                timeout=timeout,
                retry_count=retry_count,
                retry_interval=retry_interval,
            ),
            policy=policy,
            metadata={"locator": label},
        )

    def safe_wait_for_element(self, locator, timeout=20, *, retry_count=None, retry_interval=None, policy=None):
        label = self._locator_label(locator)
        return self._run_enterprise_action(
            "safe_wait_for_element",
            lambda: self._healing.safe_wait_for_element(
                locator,
                timeout=timeout,
                retry_count=retry_count,
                retry_interval=retry_interval,
            ),
            policy=policy,
            metadata={"locator": label},
        )

    def safe_wait_for_clickable(self, locator, timeout=20, *, retry_count=None, retry_interval=None, policy=None):
        label = self._locator_label(locator)
        return self._run_enterprise_action(
            "safe_wait_for_clickable",
            lambda: self._healing.safe_wait_for_clickable(
                locator,
                timeout=timeout,
                retry_count=retry_count,
                retry_interval=retry_interval,
            ),
            policy=policy,
            metadata={"locator": label},
        )

    def safe_wait_for_visible(self, locator, timeout=20, *, retry_count=None, retry_interval=None, policy=None):
        label = self._locator_label(locator)
        return self._run_enterprise_action(
            "safe_wait_for_visible",
            lambda: self._healing.safe_wait_for_visible(
                locator,
                timeout=timeout,
                retry_count=retry_count,
                retry_interval=retry_interval,
            ),
            policy=policy,
            metadata={"locator": label},
        )

    # =========================================================
    # OPT-IN RETRY WRAPPERS (enterprise retry architecture)
    # =========================================================

    def retry_wait_for_element(self, locator, timeout=20, *, policy=None):
        from utils.retry_manager import retry_wait_for_element

        return retry_wait_for_element(
            self,
            locator,
            timeout=timeout,
            policy=policy,
            module=_MODULE,
        )

    def retry_wait_for_clickable(self, locator, timeout=20, *, policy=None):
        from utils.retry_manager import retry_wait_for_clickable

        return retry_wait_for_clickable(
            self,
            locator,
            timeout=timeout,
            policy=policy,
            module=_MODULE,
        )

    def retry_wait_for_visible(self, locator, timeout=20, *, policy=None):
        from utils.retry_manager import retry_wait_for_visible

        return retry_wait_for_visible(
            self,
            locator,
            timeout=timeout,
            policy=policy,
            module=_MODULE,
        )

    def get_text(self, locator):
        with _obs.suppress_nested():
            element = self.wait_for_element(locator, _internal=True)
        return element.text

    # =========================================================
    # VISIBILITY METHODS
    # =========================================================

    def is_visible(self, locator, timeout=5):

        label = self._locator_label(locator)
        start = time.perf_counter()

        try:
            with _obs.suppress_nested():
                WebDriverWait(
                    self.driver,
                    timeout,
                ).until(
                    EC.visibility_of_element_located(locator)
                )

            duration = time.perf_counter() - start
            _obs.log_validation(
                f"Element visible: {label}",
                module=_MODULE,
            )
            _obs.log_performance("is_visible", duration, module=_MODULE)
            return True

        except TimeoutException:
            _obs.log_performance(
                "is_visible",
                time.perf_counter() - start,
                module=_MODULE,
            )
            return False

    def is_enabled(self, locator):

        try:
            with _obs.suppress_nested():
                return self.wait_for_element(locator, _internal=True).is_enabled()
        except Exception:
            return False

    # =========================================================
    # NAVIGATION METHODS
    # =========================================================

    def navigate_back(self):
        _obs.log_navigation("Navigating Back (device back button)", module=_MODULE)
        start = time.perf_counter()
        self.driver.back()
        _obs.log_performance("navigate_back", time.perf_counter() - start, module=_MODULE)

    # =========================================================
    # SCROLL METHODS
    # =========================================================

    def scroll_to_text(self, text):

        _obs.log_action(f"Scrolling to text: {text}", module=_MODULE)

        locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiScrollable('
            'new UiSelector().scrollable(true)'
            ').scrollIntoView('
            f'new UiSelector().textContains("{text}")'
            ')',
        )

        return self.wait_for_element(locator)

    def scroll_down(self):

        _obs.log_action("Scrolling down", module=_MODULE)
        start = time.perf_counter()

        size = self.driver.get_window_size()
        start_x = size["width"] // 2
        start_y = int(size["height"] * 0.8)
        end_y = int(size["height"] * 0.3)

        self.driver.swipe(start_x, start_y, start_x, end_y, 1000)

        _obs.log_performance("scroll_down", time.perf_counter() - start, module=_MODULE)

    # =========================================================
    # UTILITY METHODS
    # =========================================================

    def sleep(self, seconds):
        _obs.log_wait(f"Sleeping for {seconds}s", module=_MODULE)
        start = time.perf_counter()
        time.sleep(seconds)
        _obs.log_performance("sleep", time.perf_counter() - start, module=_MODULE)

    def press_android_key(self, keycode):
        _obs.log_action(f"Pressing Android keycode: {keycode}", module=_MODULE)
        self.driver.press_keycode(keycode)

    def safe_toggle(self, locator, desired_state=True):

        with _obs.suppress_nested():
            element = self.wait_for_element(locator, _internal=True)

        current_state = (
            str(element.get_attribute("checked")).lower() == "true"
        )

        if current_state != desired_state:
            self.click(locator)

    def get_element_attribute(self, locator, attribute):
        with _obs.suppress_nested():
            element = self.wait_for_element(locator, _internal=True)
        return element.get_attribute(attribute)

    def get_text_locator(self, text):
        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().text("{text}")',
        )

    def find_elements(self, locator):
        return self.driver.find_elements(*locator)

    # =========================================================
    # APPLICATION STATE
    # =========================================================

    def is_home_page(self):

        home_indicators = [

            (
                AppiumBy.ACCESSIBILITY_ID,
                "Home"
            ),

            (
                AppiumBy.ACCESSIBILITY_ID,
                "Notifications"
            ),

            (
                AppiumBy.ACCESSIBILITY_ID,
                "More"
            )
        ]

        visible_count = 0

        for locator in home_indicators:

            try:

                if self.is_visible(
                        locator,
                        timeout=1
                ):
                    visible_count += 1

            except Exception:
                pass

        return visible_count >= 2

    def ensure_on_home_page(self):

        if self.is_home_page():
            self.logger.info(
                "Already on Home page"
            )

            return True

        self.logger.info(
            "Not on Home page. "
            "Attempting recovery."
        )

        try:

            NavigationHelper.return_to_home_page(
                self
            )

        except Exception:

            pass

        if self.is_home_page():
            self.logger.info(
                "Successfully recovered "
                "to Home page"
            )

            return True

        raise AssertionError(
            "Unable to recover "
            "to Home page"
        )

    def capture_screenshot(self, file_path: str, *, attach_allure: bool = True) -> str:
        """Capture a screenshot with enterprise tracking."""
        from pathlib import Path

        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        start = time.perf_counter()
        self.driver.save_screenshot(str(path))
        duration = time.perf_counter() - start
        _obs.log_screenshot(
            path.name,
            str(path.resolve()),
            module=_MODULE,
            attach_allure=attach_allure,
        )
        _obs.log_performance("screenshot", duration, module=_MODULE)
        return str(path)

    def wait_until(
            self,
            condition,
            timeout=30,
            poll_frequency=1
    ):

        end_time = time.time() + timeout

        while time.time() < end_time:

            try:

                if condition():
                    return True

            except Exception:

                pass

            time.sleep(
                poll_frequency
            )

        raise TimeoutException(
            "Condition not satisfied "
            f"within {timeout} seconds"
        )


