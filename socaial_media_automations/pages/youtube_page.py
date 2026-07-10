import time

from pages.base_page import BasePage
from utils.validators import Validators
from utils.loggers import (
    log_info, log_warning, log_error,
    log_page_load_start, log_page_load_success, log_page_load_failed,
    log_navigation, log_network_error,
    log_media_loaded, log_media_not_loading,
    log_blocking_result, log_failure_reason
)


class YouTubePage(BasePage):

    APP_PACKAGE = "com.google.android.youtube"

    SCROLL_COUNT = 15

    def open_shorts(self):

        log_info("Opening YouTube Shorts...")
        print("Opening YouTube Shorts...")

        opened = self.click_element([
            '//*[contains(@content-desc,"Shorts")]',
            '//*[contains(@text,"Shorts")]'
        ])

        if opened:
            log_navigation("YouTube Shorts tab")
        else:
            log_failure_reason("YouTube Shorts tab not found")

        time.sleep(5)

        return opened

    def reel_loaded(self):

        source = self.get_page_source().lower()

        if Validators.detect_network_error(source):
            log_network_error()
            return False

        keywords = [
            "like",
            "comments",
            "share",
            "subscribe",
            "shorts",
            "views"
        ]

        for keyword in keywords:
            if keyword.lower() in source:
                log_media_loaded(keyword)
                return True

        return False

    def scroll_shorts(self):

        loaded_count = 0

        for i in range(self.SCROLL_COUNT):

            log_info(f"Scrolling Short {i+1}/{self.SCROLL_COUNT}")
            print(f"Scrolling Short {i+1}")

            if self.reel_loaded():
                log_info(f"Short {i+1} loaded — total: {loaded_count + 1}")
                print("Short loaded successfully")
                loaded_count += 1
            else:
                log_warning(f"Short {i+1} failed to load")
                print("Short failed to load")

            self.swipe_up()

            time.sleep(5)

        log_info(f"Total Loaded YouTube Shorts: {loaded_count}/{self.SCROLL_COUNT}")
        print(f"\nLoaded Shorts Count: {loaded_count}")

        return loaded_count

    def validate_blocking(self):

        log_info("YouTube blocking validation started")
        log_page_load_start("YouTube homepage")

        self.launch_app()

        time.sleep(10)

        opened = self.open_shorts()

        if not opened:
            log_failure_reason("Could not open YouTube Shorts")
            print("Could not open Shorts")
            log_blocking_result(True)
            return True

        loaded = self.scroll_shorts()

        blocked = loaded <= 3

        if blocked:
            log_failure_reason(f"Only {loaded}/{self.SCROLL_COUNT} Shorts loaded — threshold is >3")
        else:
            log_page_load_success("YouTube Shorts feed")

        log_blocking_result(blocked)

        return blocked
