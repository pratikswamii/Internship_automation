import time

from pages.base_page import BasePage
from utils.validators import Validators
from utils.loggers import (
    log_info, log_warning, log_error,
    log_page_load_start, log_page_load_success, log_page_load_failed,
    log_navigation, log_click, log_network_error,
    log_media_loaded, log_media_not_loading,
    log_blocking_result, log_failure_reason
)


class NetflixPage(BasePage):

    APP_PACKAGE = "com.netflix.mediaclient"

    def select_profile(self):

        log_info("Selecting Netflix profile...")
        print("Selecting Netflix profile...")

        time.sleep(10)

        clicked = self.click_element([
            '(//android.widget.ImageView)[1]',
            '(//android.view.ViewGroup)[1]'
        ])

        if clicked:
            log_info("Netflix profile selected")
        else:
            log_warning("Netflix profile selection failed — element not found")

        time.sleep(8)

        return clicked

    def click_first_content(self):

        log_info("Opening first Netflix content...")
        print("Opening first Netflix content...")

        clicked = self.click_element([
            '(//android.widget.ImageView)[3]',
            '(//android.view.ViewGroup)[3]'
        ])

        if clicked:
            log_info("First Netflix content item clicked")
        else:
            log_failure_reason("First content item not clickable — possible blank or blocked screen")

        time.sleep(10)

        return clicked

    def validate_playback(self):

        log_info("Validating Netflix playback...")
        print("Validating Netflix playback...")

        source = self.get_page_source().lower()

        if Validators.detect_network_error(source):
            log_network_error()
            print("Network error detected")
            return False

        keywords = [
            "pause",
            "play",
            "episode",
            "next episode",
            "audio",
            "subtitle"
        ]

        for keyword in keywords:

            if keyword.lower() in source:
                log_media_loaded(keyword)
                print(f"Playback keyword found: {keyword}")
                return True

        log_media_not_loading()
        log_failure_reason("No Netflix playback keywords found in page source")
        return False

    def validate_blocking(self):

        log_info("Netflix blocking validation started")
        log_page_load_start("Netflix homepage")

        self.launch_app()

        time.sleep(12)

        blocked = False

        self.select_profile()

        opened = self.click_first_content()

        if not opened:
            log_failure_reason("Unable to click Netflix content — treating as blocked")
            blocked = True

        elif not self.validate_playback():
            log_failure_reason("Netflix playback validation failed — treating as blocked")
            blocked = True

        if not blocked:
            log_page_load_success("Netflix content playback")

        log_blocking_result(blocked)

        return blocked
