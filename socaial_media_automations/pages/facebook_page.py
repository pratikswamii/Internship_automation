import time

from pages.base_page import BasePage
from utils.validators import Validators
from utils.loggers import (
    log_info, log_warning, log_error,
    log_page_load_start, log_page_load_success, log_page_load_failed,
    log_navigation, log_network_error,
    log_media_loaded, log_media_not_loading,
    log_blocking_result, log_failure_reason, log_retry
)


class FacebookPage(BasePage):

    APP_PACKAGE = "com.facebook.katana"

    def open_reels(self):

        log_info("Opening Facebook Reels...")
        print("Opening Facebook Reels...")

        reels_xpaths = [

            '//*[contains(@content-desc,"Reels")]',

            '//*[contains(@text,"Reels")]',

            '//*[contains(@resource-id,"reel")]'
        ]

        clicked = self.click_element(reels_xpaths)

        if clicked:
            log_navigation("Facebook Reels tab")
        else:
            log_failure_reason("Reels tab not found — app may be blocked or not loaded")

        time.sleep(5)

        return clicked

    def reel_loaded(self):

        source = self.get_page_source().lower()

        media_keywords = [

            "like",
            "comment",
            "share",
            "reels",
            "follow",
            "send"
        ]

        for keyword in media_keywords:

            if keyword in source:
                log_media_loaded(keyword)
                return True

        if Validators.detect_network_error(source):
            log_network_error()
            return False

        return False

    def scroll_reels(self, count=15):

        loaded_count = 0

        for i in range(count):

            log_info(f"Scrolling Reel {i + 1}/{count}")
            print(f"Scrolling Reel {i + 1}")

            if self.reel_loaded():

                loaded_count += 1
                log_info(f"Reel {i + 1} loaded successfully — total loaded: {loaded_count}")
                print("Reel loaded successfully")

            else:

                log_warning(f"Reel {i + 1} failed to load")
                print("Reel failed to load")

            self.driver.swipe(
                500,
                1700,
                500,
                400,
                400
            )

            time.sleep(4)

        return loaded_count

    def validate_blocking(self):

        log_info("Facebook blocking validation started")
        log_page_load_start("Facebook homepage")

        self.launch_app()

        time.sleep(10)

        opened = self.open_reels()

        if not opened:

            log_failure_reason("Unable to open Facebook Reels")
            print("Unable to open reels")
            log_blocking_result(True)
            return True

        loaded = self.scroll_reels(15)

        log_info(f"Total Loaded Reels Count: {loaded}/15")
        print(f"\nLoaded Reels Count: {loaded}")

        blocked = loaded <= 3

        if blocked:
            log_failure_reason(f"Only {loaded}/15 reels loaded — threshold is >3")
        else:
            log_page_load_success("Facebook Reels feed")

        log_blocking_result(blocked)

        return blocked
