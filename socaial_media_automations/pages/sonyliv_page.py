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


class SonyLivPage(BasePage):

    APP_PACKAGE = "com.sonyliv"

    SEARCH_TEXT = "ipl"

    WATCH_DURATION = 300

    def open_search(self):

        log_info("Opening Sony LIV search...")
        print("Opening Sony LIV search...")

        time.sleep(10)

        opened = self.click_element([
            '//*[contains(@content-desc,"Search")]',
            '//*[contains(@resource-id,"search")]',
            '//android.widget.ImageView[contains(@content-desc,"Search")]'
        ])

        if not opened:
            log_failure_reason("Sony LIV search button not found")
            print("Search button not found")
            return False

        log_navigation("Sony LIV search")
        time.sleep(5)

        return True

    def search_ipl(self):

        log_info(f"Searching Sony LIV for: {self.SEARCH_TEXT}")
        print(f"Searching for: {self.SEARCH_TEXT}")

        search_box = self.find_element([
            '//android.widget.EditText',
            '//*[contains(@resource-id,"search")]'
        ])

        if not search_box:
            log_failure_reason("Sony LIV search box not found")
            print("Search box not found")
            return False

        try:
            search_box.click()
            search_box.clear()
            search_box.send_keys(self.SEARCH_TEXT)

        except Exception as e:
            log_error(f"Sony LIV search typing failed: {e}")
            print(f"Failed typing text: {e}")
            return False

        time.sleep(3)

        try:
            # Android ENTER key
            self.driver.press_keycode(66)
        except:
            pass

        time.sleep(10)

        log_info(f"Sony LIV search submitted: {self.SEARCH_TEXT}")
        return True

    def open_first_video(self):

        log_info("Opening first Sony LIV video...")
        print("Opening first Sony LIV video...")

        time.sleep(10)

        possible_video_locators = [

            # RecyclerView thumbnails
            '(//androidx.recyclerview.widget.RecyclerView//android.widget.ImageView)[1]',

            # Generic thumbnails
            '(//android.widget.ImageView)[5]',

            # Content cards
            '(//android.view.ViewGroup)[10]',

            # IPL content
            '//*[contains(@content-desc,"IPL")]',
            '//*[contains(@text,"IPL")]',

            # Fallback clickable result
            '(//*[@clickable="true"])[15]'
        ]

        for idx, locator in enumerate(possible_video_locators, 1):

            try:

                log_info(f"Sony LIV video locator attempt {idx}: {locator}")
                print(f"Trying locator: {locator}")

                elements = self.driver.find_elements(
                    AppiumBy.XPATH,
                    locator
                )

                if len(elements) == 0:
                    continue

                elements[0].click()

                time.sleep(15)

                source = self.get_page_source().lower()

                playback_keywords = [
                    "pause",
                    "player",
                    "video",
                    "buffer",
                    "seek",
                    "play"
                ]

                playback_detected = any(
                    keyword in source
                    for keyword in playback_keywords
                )

                if playback_detected:

                    log_info("Sony LIV video playback screen opened")
                    print("Video playback screen opened")
                    return True

            except Exception as e:

                log_warning(f"Sony LIV locator {idx} failed: {locator} — {e}")
                print(f"Locator failed: {locator}")
                print(e)

        log_failure_reason("Unable to open Sony LIV video")
        print("Unable to open Sony LIV video")

        return False

    def validate_video_playing(self):

        log_info("Validating Sony LIV playback for 5 minutes...")
        print("Validating playback for 5 minutes...")

        start_time = time.time()

        playback_checks = 0
        check_count = 0

        while time.time() - start_time < self.WATCH_DURATION:

            check_count += 1
            source = self.get_page_source().lower()

            network_error = Validators.detect_network_error(source)

            playback_keywords = [
                "pause",
                "player",
                "video",
                "seek",
                "buffer",
                "play"
            ]

            playback_detected = any(
                keyword in source
                for keyword in playback_keywords
            )

            if network_error:

                log_network_error()
                print("Network error detected")
                return False

            if playback_detected:

                playback_checks += 1
                log_media_loaded(f"check #{check_count}")

                print(
                    f"Playback running... "
                    f"{playback_checks}"
                )

            else:

                log_warning(f"Sony LIV playback check {check_count}: not detected")
                print("Playback not detected")

            time.sleep(15)

        return playback_checks >= 10

    def validate_blocking(self):

        log_info("Sony LIV blocking validation started")
        log_page_load_start("Sony LIV homepage")

        self.launch_app()

        if not self.open_search():
            log_blocking_result(True)
            return True

        if not self.search_ipl():
            log_blocking_result(True)
            return True

        if not self.open_first_video():
            log_failure_reason("Sony LIV video could not be opened")
            log_blocking_result(True)
            return True

        played = self.validate_video_playing()

        blocked = not played

        if blocked:
            log_media_not_loading()
            log_failure_reason("Sony LIV video playback not sustained for 5 minutes")
        else:
            log_page_load_success("Sony LIV IPL video playback")

        log_blocking_result(blocked)

        return blocked
