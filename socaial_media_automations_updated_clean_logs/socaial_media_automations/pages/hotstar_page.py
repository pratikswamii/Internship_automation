import time

from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage
from utils.validators import Validators
from utils.loggers import (
    log_info, log_warning, log_error,
    log_page_load_start, log_page_load_success, log_page_load_failed,
    log_navigation, log_network_error,
    log_media_loaded, log_media_not_loading,
    log_blocking_result, log_failure_reason, log_retry
)


class HotstarPage(BasePage):

    APP_PACKAGE = "in.startv.hotstar"

    SEARCH_TEXT = "ipl"

    WATCH_DURATION = 300

    def open_search(self):

        log_info("Opening Hotstar search...")
        print("Opening Hotstar search...")

        opened = self.click_element([
            '//*[contains(@content-desc,"Search")]',
            '//*[contains(@text,"Search")]',
            '//*[contains(@resource-id,"search")]'
        ])

        if opened:
            log_navigation("Hotstar search")
        else:
            log_failure_reason("Hotstar search button not found")

        return opened

    def search_ipl(self):

        log_info(f"Searching Hotstar for: {self.SEARCH_TEXT}")
        print(f"Searching for: {self.SEARCH_TEXT}")

        time.sleep(3)

        try:

            search_boxes = self.driver.find_elements(
                AppiumBy.CLASS_NAME,
                "android.widget.EditText"
            )

            if not search_boxes:
                log_failure_reason("Hotstar search box not found")
                return False

            search_box = search_boxes[0]

            search_box.click()
            search_box.send_keys(self.SEARCH_TEXT)

            time.sleep(5)

            self.driver.press_keycode(66)

            log_info(f"Hotstar search submitted: {self.SEARCH_TEXT}")
            return True

        except Exception as e:
            log_error(f"Hotstar search failed: {e}")
            print(f"Search failed: {e}")
            return False

    def open_video(self):

        log_info("Opening Hotstar IPL video...")
        print("Opening IPL video...")

        time.sleep(8)

        clicked = self.click_element([
            '(//android.widget.ImageView)[1]',
            '(//android.view.ViewGroup)[1]',
            '//*[contains(@text,"IPL")]'
        ])

        if clicked:
            log_navigation("Hotstar IPL video player")
        else:
            log_failure_reason("Hotstar video item not found")

        return clicked

    def validate_video_playing(self):

        log_info("Validating Hotstar playback for 5 minutes...")
        print("Validating playback for 5 minutes...")

        start = time.time()

        success_checks = 0
        check_count = 0

        while time.time() - start < self.WATCH_DURATION:

            check_count += 1
            source = self.get_page_source().lower()

            if Validators.detect_network_error(source):
                log_network_error()
                print("Network error detected")
                return False

            playback_keywords = [
                "pause",
                "playing",
                "live",
                "watch",
                "video"
            ]

            for keyword in playback_keywords:
                if keyword in source:
                    success_checks += 1
                    log_media_loaded(keyword)
                    break
            else:
                log_warning(f"Hotstar playback check {check_count}: no playback keyword found")

            log_info(f"Hotstar playback validation count: {success_checks}")
            print(f"Playback validation count: {success_checks}")

            time.sleep(20)

        return success_checks >= 5

    def validate_blocking(self):

        log_info("Hotstar blocking validation started")
        log_page_load_start("Hotstar homepage")

        self.launch_app()

        time.sleep(15)

        if not self.open_search():
            log_blocking_result(True)
            return True

        if not self.search_ipl():
            log_blocking_result(True)
            return True

        if not self.open_video():
            log_failure_reason("Could not open Hotstar IPL video")
            log_blocking_result(True)
            return True

        played = self.validate_video_playing()

        blocked = not played

        if blocked:
            log_media_not_loading()
            log_failure_reason("Hotstar video playback did not sustain for 5 minutes")
        else:
            log_page_load_success("Hotstar IPL video playback")

        log_blocking_result(blocked)

        return blocked
