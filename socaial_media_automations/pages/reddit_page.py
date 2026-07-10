import time

from pages.base_page import BasePage
from utils.validators import Validators
from utils.loggers import (
    log_info, log_warning, log_error,
    log_page_load_start, log_page_load_success,
    log_network_error,
    log_blocking_result, log_failure_reason
)


class RedditPage(BasePage):

    APP_PACKAGE = "com.reddit.frontpage"

    def validate_blocking(self):

        # self.clear_app_data()

        log_info("Reddit blocking validation started")
        log_page_load_start("Reddit feed")

        self.launch_app()

        error_detected = False
        feed_loaded = False

        for i in range(5):

            log_info(f"Checking Reddit feed — iteration {i+1}/5")
            print(f"Checking Reddit Feed {i+1}/5")

            source = self.get_page_source()

            if Validators.detect_network_error(source):
                log_network_error()
                error_detected = True

            content_keywords = [
                "upvote",
                "comments",
                "share",
                "join",
                "r/"
            ]

            count = 0

            for keyword in content_keywords:

                if keyword in source:
                    count += 1

            if count >= 2:
                log_info(f"Reddit feed loaded — {count} content keywords found")
                feed_loaded = True
            else:
                log_warning(f"Reddit feed check {i+1}: only {count}/5 content keywords detected")

            time.sleep(5)

        blocked = (
            error_detected or
            not feed_loaded
        )

        if blocked:
            if error_detected:
                log_failure_reason("Reddit blocked — network error was detected")
            else:
                log_failure_reason("Reddit blocked — feed never loaded sufficient content keywords")
        else:
            log_page_load_success("Reddit feed")

        log_blocking_result(blocked)

        return blocked
