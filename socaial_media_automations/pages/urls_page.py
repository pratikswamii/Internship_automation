import time

from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage
from utils.loggers import (
    log_info, log_warning, log_error,
    log_page_load_start, log_page_load_success, log_page_load_failed,
    log_url_opening, log_url_unreachable,
    log_navigation, log_timeout,
    log_blocking_result, log_failure_reason, log_retry
)


class UrlsPage(BasePage):

    APP_PACKAGE = "com.android.chrome"

    TEST_URLS = [
        "https://instagram.com",
        "https://facebook.com",
        "https://youtube.com",
        "https://linkedin.com"
    ]

    BLOCKED_KEYWORDS = [

        "site can't be reached",
        "this site can't be reached",
        "err_connection",
        "connection reset",
        "dns_probe_finished",
        "access denied",
        "blocked",
        "restricted",
        "unable to connect",
        "no internet",
        "network error",
        "timed out",
        "proxy error",
        "server unreachable"
    ]

    def open_browser(self):

        log_info("Launching Chrome browser...")
        print("Launching Chrome...")

        self.launch_app()

        time.sleep(8)

    def open_url(self, url):

        log_url_opening(url)
        print(f"\nOpening URL: {url}")

        clicked = self.click_element([
            '//*[@resource-id="com.android.chrome:id/search_box_text"]',
            '//*[@resource-id="com.android.chrome:id/url_bar"]'
        ])

        if not clicked:
            log_failure_reason(f"Failed to open Chrome URL bar for: {url}")
            print("Failed to open URL bar")
            return False

        time.sleep(2)

        typed = self.type_text([
            '//*[@resource-id="com.android.chrome:id/url_bar"]',
            '//android.widget.EditText'
        ], url)

        if not typed:
            log_failure_reason(f"Failed to type URL: {url}")
            print("Failed to type URL")
            return False

        time.sleep(2)

        self.driver.press_keycode(66)

        log_info(f"Waiting for website response: {url}")
        print("Waiting for website response...")

        time.sleep(15)

        return True

    def detect_loading_stuck(self):

        try:

            progress_bars = self.driver.find_elements(
                AppiumBy.XPATH,
                "//android.widget.ProgressBar"
            )

            if len(progress_bars) > 0:

                log_timeout()
                print("Chrome still loading page")

                return True

        except Exception:
            pass

        return False

    def detect_block_page(self):

        source = self.get_page_source().lower()

        for keyword in self.BLOCKED_KEYWORDS:

            if keyword.lower() in source:

                log_error(f"Blocked keyword detected: {keyword}")
                print(f"Blocked keyword detected: {keyword}")

                return True

        return False

    def validate_real_website_loaded(self):

        valid_locators = [

            # images/videos
            "//android.widget.Image",

            "//android.widget.ImageView",

            "//android.widget.VideoView",

            # social/video text
            '//*[contains(@text,"Reel")]',
            '//*[contains(@text,"Watch")]',
            '//*[contains(@text,"Video")]',
            '//*[contains(@text,"Shorts")]',

            # webpage content
            "//android.webkit.WebView"
        ]

        detected = 0

        for locator in valid_locators:

            try:

                elements = self.driver.find_elements(
                    AppiumBy.XPATH,
                    locator
                )

                if len(elements) > 0:
                    detected += 1

            except Exception:
                pass

        log_info(f"Real webpage elements detected: {detected}")
        print(f"Real webpage elements detected: {detected}")

        return detected >= 2

    def validate_url(self):

        if self.detect_loading_stuck():

            log_failure_reason("Website stuck while loading — blocked by layer 7")
            print("Website stuck while loading and blocked by layer 7")

            return False

        if self.detect_block_page():

            log_failure_reason("Block page content detected in Chrome")
            print("Blocked page detected")

            return False

        if self.validate_real_website_loaded():

            log_page_load_success("website loaded in Chrome")
            print("Website loaded successfully and unblocked")

            return True

        log_failure_reason("Website content not loaded — blocked on layer 7")
        print("Website content not loaded and blocked on layer 7")

        return False

    def validate_blocking(self):

        log_info("URL filtering blocking validation started")
        log_page_load_start("Chrome browser")

        self.open_browser()

        success = 0
        failed = 0

        for idx, url in enumerate(self.TEST_URLS, 1):

            if failed > 0:
                log_retry(idx, len(self.TEST_URLS), f"previous URL failed ({failed} so far)")

            log_info(f"Testing URL {idx}/{len(self.TEST_URLS)}: {url}")

            opened = self.open_url(url)

            if not opened:

                log_url_unreachable(url)
                failed += 1
                continue

            valid = self.validate_url()

            if valid:
                success += 1
                log_info(f"URL accessible: {url}")
            else:
                failed += 1
                log_url_unreachable(url)

        log_info(f"URL validation — Successful: {success} | Failed: {failed}")
        print(f"\nSuccessful URLs: {success}")
        print(f"Failed URLs: {failed}")

        blocked = failed >= 2

        if blocked:
            log_failure_reason(f"{failed}/{len(self.TEST_URLS)} URLs failed — threshold is <2")
        else:
            log_page_load_success("URL accessibility validation")

        log_blocking_result(blocked)

        return blocked
