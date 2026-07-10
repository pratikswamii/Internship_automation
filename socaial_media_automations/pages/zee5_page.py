import time

from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage
from utils.validators import Validators
from utils.loggers import (
    log_info, log_warning, log_error,
    log_page_load_start, log_page_load_success,
    log_navigation, log_network_error,
    log_media_loaded, log_media_not_loading,
    log_blocking_result, log_failure_reason
)


class Zee5Page(BasePage):

    APP_PACKAGE = "com.graymatrix.did"

    SEARCH_TEXT = "ipl"

    WATCH_DURATION = 300

    def open_search(self):

        log_info("Opening ZEE5 search...")
        print("Opening ZEE5 search...")

        time.sleep(10)

        search_opened = self.click_element([
            # Search icon beside language selector
            '//*[contains(@content-desc,"Search")]',
            '//*[contains(@resource-id,"search")]',
            '//android.widget.ImageView[contains(@content-desc,"Search")]',
            '//android.widget.FrameLayout[contains(@resource-id,"search")]'
        ])

        if not search_opened:
            log_failure_reason("ZEE5 search icon not found")
            print("Failed to open search icon")
            return False

        log_navigation("ZEE5 search")
        time.sleep(4)

        return True

    def search_ipl(self):

        log_info(f"Searching ZEE5 for: {self.SEARCH_TEXT}")
        print("Searching IPL...")

        search_box = self.find_element([
            '//android.widget.EditText',
            '//*[contains(@resource-id,"search_src_text")]',
            '//*[contains(@text,"Search")]'
        ])

        if not search_box:
            log_failure_reason("ZEE5 search box not found")
            print("Search box not found")
            return False

        try:
            search_box.click()
            search_box.clear()
            search_box.send_keys(self.SEARCH_TEXT)
        except Exception as e:
            log_error(f"ZEE5 search typing failed: {e}")
            print(f"Failed typing search text: {e}")
            return False

        time.sleep(3)

        # Press enter/search from keyboard
        try:
            self.driver.press_keycode(66)
        except:
            pass

        time.sleep(8)

        log_info(f"ZEE5 search submitted: {self.SEARCH_TEXT}")
        return True

    def open_first_video(self):

        log_info("Opening first ZEE5 IPL video...")
        print("Opening first IPL video...")

        opened = self.click_element([
            # Video cards
            '(//android.widget.ImageView)[1]',
            '(//android.view.ViewGroup)[1]',
            '(//android.widget.FrameLayout)[1]'
        ])

        if not opened:
            log_failure_reason("ZEE5 first video not found")
            print("Unable to open first video")
            return False

        log_navigation("ZEE5 IPL video player")
        time.sleep(15)

        return True

    def validate_video_playing(self):

        log_info("Validating ZEE5 video playback for 5 minutes...")
        print("Validating video playback for 5 minutes...")

        start_time = time.time()

        success_count = 0
        check_count = 0

        while time.time() - start_time < self.WATCH_DURATION:

            check_count += 1
            source = self.get_page_source().lower()

            network_error = Validators.detect_network_error(source)

            playback_indicators = [
                "pause",
                "playing",
                "buffer",
                "player",
                "seek",
                "watch",
                "video"
            ]

            playback_detected = any(
                text in source for text in playback_indicators
            )

            if network_error:
                log_network_error()
                print("Network error detected")
                return False

            if playback_detected:
                success_count += 1
                log_media_loaded(f"check #{check_count}")
                log_info(f"ZEE5 playback active: {success_count}")
                print(f"Playback active... {success_count}")
            else:
                log_warning(f"ZEE5 playback check {check_count}: not detected")

            time.sleep(15)

        return success_count >= 10

    def validate_blocking(self):

        log_info("ZEE5 blocking validation started")
        log_page_load_start("ZEE5 homepage")

        self.launch_app()

        if not self.open_search():
            log_blocking_result(True)
            return True

        if not self.search_ipl():
            log_blocking_result(True)
            return True

        if not self.open_first_video():
            log_failure_reason("ZEE5 video could not be opened")
            log_blocking_result(True)
            return True

        played = self.validate_video_playing()

        blocked = not played

        if blocked:
            log_media_not_loading()
            log_failure_reason("ZEE5 video playback not sustained for 5 minutes")
        else:
            log_page_load_success("ZEE5 IPL video playback")

        log_blocking_result(blocked)

        return blocked
