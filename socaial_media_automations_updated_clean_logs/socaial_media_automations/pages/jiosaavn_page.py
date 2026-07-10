import time

from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage
from utils.validators import Validators
from utils.loggers import (
    log_info, log_warning, log_error,
    log_page_load_start, log_page_load_success,
    log_navigation, log_network_error,
    log_media_loaded, log_media_not_loading,
    log_blocking_result, log_failure_reason, log_retry
)


class JioSaavnPage(BasePage):

    APP_PACKAGE = "com.jio.media.jiobeats"

    SEARCH_TEXT = "perfect"

    PLAY_DURATION = 30

    def open_search(self):

        log_info("Opening JioSaavn search...")
        print("Opening JioSaavn search...")

        time.sleep(8)

        opened = self.click_element([
            '//*[contains(@content-desc,"Search")]',
            '//*[contains(@resource-id,"search")]',
            '//android.widget.TextView[contains(@text,"Search")]'
        ])

        if not opened:
            log_failure_reason("JioSaavn search button not found")
            print("Search button not found")
            return False

        log_navigation("JioSaavn search")
        time.sleep(4)

        return True

    def search_song(self):

        log_info(f"Searching JioSaavn for: {self.SEARCH_TEXT}")
        print(f"Searching song: {self.SEARCH_TEXT}")

        search_box = self.find_element([
            '//android.widget.EditText',
            '//*[contains(@resource-id,"search")]'
        ])

        if not search_box:
            log_failure_reason("JioSaavn search box not found")
            print("Search box not found")
            return False

        try:

            search_box.click()

            search_box.clear()

            search_box.send_keys(self.SEARCH_TEXT)

        except Exception as e:

            log_error(f"JioSaavn search typing failed: {e}")
            print(f"Failed typing song name: {e}")

            return False

        time.sleep(3)

        try:
            # ENTER key
            self.driver.press_keycode(66)
        except:
            pass

        time.sleep(8)

        log_info(f"JioSaavn search submitted: {self.SEARCH_TEXT}")
        return True

    def open_first_song(self):

        log_info("Opening first JioSaavn song...")
        print("Opening first song...")

        locators = [

            # First result text
            '(//android.widget.TextView)[1]',

            # Recycler view item
            '(//androidx.recyclerview.widget.RecyclerView//*[@clickable="true"])[1]',

            # Generic clickable
            '(//*[@clickable="true"])[10]'
        ]

        for idx, locator in enumerate(locators, 1):

            try:

                log_info(f"JioSaavn song locator attempt {idx}: {locator}")
                print(f"Trying locator: {locator}")

                elements = self.driver.find_elements(
                    AppiumBy.XPATH,
                    locator
                )

                if len(elements) == 0:
                    continue

                elements[0].click()

                time.sleep(10)

                source = self.get_page_source().lower()

                playback_keywords = [
                    "pause",
                    "play",
                    "next",
                    "like"
                ]

                playback_screen = any(
                    keyword in source
                    for keyword in playback_keywords
                )

                if playback_screen:

                    log_info("JioSaavn song playback screen opened")
                    print("Song playback screen opened")

                    return True

            except Exception as e:

                log_warning(f"JioSaavn locator {idx} failed: {locator} — {e}")
                print(f"Locator failed: {locator}")
                print(e)

        log_failure_reason("Unable to open JioSaavn song")
        print("Unable to open song")

        return False

    def validate_song_playing(self):

        log_info("Validating JioSaavn song playback...")
        print("Validating song playback...")

        start_time = time.time()

        success_checks = 0
        check_count = 0

        while time.time() - start_time < self.PLAY_DURATION:

            check_count += 1
            source = self.get_page_source().lower()

            network_error = Validators.detect_network_error(source)

            playback_controls = [
                "pause",
                "play",
                "next",
                "like"
            ]

            playback_detected = any(
                keyword in source
                for keyword in playback_controls
            )

            if network_error:

                log_network_error()
                print("Network error detected")

                return False

            if playback_detected:

                success_checks += 1
                log_media_loaded(f"check #{check_count}")

                print(
                    f"Playback active... "
                    f"{success_checks}"
                )

            else:

                log_warning(f"JioSaavn playback check {check_count}: controls not visible")
                print("Playback controls not visible")

            time.sleep(5)

        return success_checks >= 4

    def validate_blocking(self):

        log_info("JioSaavn blocking validation started")
        log_page_load_start("JioSaavn homepage")

        self.launch_app()

        if not self.open_search():
            log_blocking_result(True)
            return True

        if not self.search_song():
            log_blocking_result(True)
            return True

        if not self.open_first_song():
            log_failure_reason("JioSaavn song could not be opened")
            log_blocking_result(True)
            return True

        played = self.validate_song_playing()

        blocked = not played

        if blocked:
            log_media_not_loading()
            log_failure_reason("JioSaavn audio playback not sustained")
        else:
            log_page_load_success("JioSaavn song playback")

        log_blocking_result(blocked)

        return blocked
