import time

from pages.base_page import BasePage
from utils.validators import Validators
from utils.loggers import (
    log_info, log_warning, log_error,
    log_page_load_start, log_page_load_success,
    log_navigation,
    log_blocking_result, log_failure_reason
)


class SnapchatPage(BasePage):

    APP_PACKAGE = "com.snapchat.android"

    def open_spotlight(self):

        log_info("Opening Snapchat Spotlight...")

        selectors = [
            '//*[contains(@content-desc,"Spotlight")]',
            '//*[contains(@text,"Spotlight")]',
        ]

        opened = self.click_element(selectors)

        if opened:
            log_navigation("Snapchat Spotlight tab")
        else:
            log_warning("Snapchat Spotlight tab not found — continuing anyway")

        return opened

    def validate_blocking(self):

        # self.clear_app_data()

        log_info("Snapchat blocking validation started")
        log_page_load_start("Snapchat Spotlight feed")

        self.launch_app()

        self.open_spotlight()

        successful = 0
        failed = 0

        for i in range(15):

            log_info(f"Snapchat page-change check {i+1}/15")

            before = self.driver.page_source

            time.sleep(1)

            after = self.driver.page_source

            changed = Validators.detect_page_change(
                before,
                after
            )

            if changed:
                successful += 1
                log_info(f"Snapchat page changed — active: {successful}")
            else:
                failed += 1
                log_warning(f"Snapchat page did not change — stalled: {failed}")

            self.swipe_up()

            time.sleep(3)

        log_info(f"Snapchat — Successful changes: {successful} | Stalls: {failed}")

        blocked = (
            successful <= 3 or
            failed >= 10
        )

        if blocked:
            if successful <= 3:
                log_failure_reason(f"Only {successful}/15 page changes — threshold is >3")
            else:
                log_failure_reason(f"{failed}/15 stalls detected — threshold is <10")
        else:
            log_page_load_success("Snapchat Spotlight feed")

        log_blocking_result(blocked)

        return blocked
