"""
Scrolling helpers for Appium.

NOTE: This module previously defined the ``SmartScroll`` class twice. In
Python the second definition silently replaced the first, so the first
class (and its ``scroll_to_text`` method plus the gesture-based
``scroll_until_visible``) was dead code that never executed.

This consolidated version keeps a single ``SmartScroll`` class whose
RUNTIME BEHAVIOUR is identical to what was actually in effect before
(the second definition):
    * ``scroll_until_visible(page, locator, max_scrolls=10)`` using
      ``scroll_down``.
    * ``scroll_down(driver, percent=0.75, duration=800)``.
The previously-shadowed ``scroll_to_text`` is preserved (no functionality
removed) so any future caller can still use it.
"""

import time

from selenium.common import NoSuchElementException

from utils.logger import get_logger

logger = get_logger(__name__)


class SmartScroll:

    @staticmethod
    def scroll_to_text(driver, text):
        """Scroll a scrollable container until an element containing `text`."""
        logger.info(f"Scrolling to text: {text}")
        driver.find_element(
            "android uiautomator",
            f'''
            new UiScrollable(
                new UiSelector().scrollable(true)
            ).scrollIntoView(
                new UiSelector().textContains("{text}")
            )
            '''
        )

    @staticmethod
    def scroll_until_visible(page, locator, max_scrolls=10):
        """Scroll down until `locator` is displayed, or give up after N tries."""
        logger.info(f"Scrolling until visible: {locator} [max_scrolls={max_scrolls}]")
        for attempt in range(max_scrolls):
            try:
                element = page.driver.find_element(*locator)
                if element.is_displayed():
                    logger.info(f"Element became visible after {attempt} scroll(s): {locator}")
                    return element
            except NoSuchElementException:
                pass

            SmartScroll.scroll_down(page.driver)

        logger.warning(f"Element not visible after {max_scrolls} scrolls: {locator}")
        return None

    @staticmethod
    def scroll_down(driver, percent=0.75, duration=800):
        size = driver.get_window_size()

        width = size["width"]
        height = size["height"]

        start_x = width // 2
        start_y = int(height * 0.80)
        end_y = int(height * (1 - percent))

        driver.swipe(
            start_x,
            start_y,
            start_x,
            end_y,
            duration
        )

        time.sleep(1)
