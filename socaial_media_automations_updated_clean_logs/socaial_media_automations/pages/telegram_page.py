import time

from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage
from utils.loggers import (
    log_info, log_warning, log_error,
    log_page_load_start, log_page_load_success,
    log_navigation, log_network_error,
    log_blocking_result, log_failure_reason, log_retry
)


class TelegramPage(BasePage):

    APP_PACKAGE = "org.telegram.messenger"

    TEST_MESSAGES = [
        "hi",
        "hello",
        "telegram_test"
    ]

    def open_recent_chat(self):

        log_info("Opening Telegram recent chat...")
        time.sleep(10)

        selectors = [
            "//androidx.recyclerview.widget.RecyclerView/android.view.ViewGroup",
            "//android.widget.FrameLayout"
        ]

        for selector in selectors:

            try:
                chats = self.driver.find_elements(
                    AppiumBy.XPATH,
                    selector
                )

                if chats and len(chats) > 1:

                    chats[1].click()

                    log_navigation("Telegram recent chat")
                    print("Recent chat opened")

                    return True

            except:
                pass

        log_failure_reason("No Telegram chats found in list")
        return False

    def send_message(self, message):

        log_info(f"Sending Telegram message: {message}")

        try:

            input_box = self.driver.find_element(
                AppiumBy.XPATH,
                "//android.widget.EditText"
            )

            input_box.click()

            input_box.send_keys(message)

            time.sleep(2)

            send_buttons = self.driver.find_elements(
                AppiumBy.XPATH,
                '//*[contains(@content-desc,"Send")]'
            )

            if send_buttons:

                send_buttons[-1].click()

                log_info(f"Telegram message sent: {message}")
                print(f"Message sent -> {message}")

                time.sleep(5)

                page_source = self.driver.page_source.lower()

                failure_keywords = [
                    "retry",
                    "failed",
                    "waiting for network",
                    "connecting",
                    "no internet"
                ]

                for keyword in failure_keywords:

                    if keyword in page_source:

                        log_network_error()
                        log_failure_reason(f"Telegram message delivery failed: keyword '{keyword}' in source")
                        print(
                            f"Message failed -> {keyword}"
                        )

                        return False

                log_info(f"Telegram message delivered: {message}")
                return True

        except Exception as e:

            log_error(f"Telegram send_message exception: {e}")
            print(f"Send message failed: {e}")

        return False

    def validate_blocking(self):

        log_info("Telegram blocking validation started")
        log_page_load_start("Telegram homepage")

        self.launch_app()

        chat_opened = self.open_recent_chat()

        if not chat_opened:

            log_failure_reason("Could not open Telegram chat")
            log_blocking_result(True)
            return True

        success = 0
        failed = 0

        for idx, message in enumerate(self.TEST_MESSAGES, 1):

            if failed > 0:
                log_retry(idx, len(self.TEST_MESSAGES), "previous Telegram message failed")

            result = self.send_message(message)

            if result:
                success += 1
                log_info(f"Telegram message {idx} success — total: {success}")
            else:
                failed += 1
                log_warning(f"Telegram message {idx} failed — total: {failed}")

        log_info(f"Telegram — Successful: {success} | Failed: {failed}")
        print(f"\nSuccessful: {success}")
        print(f"Failed: {failed}")

        if failed >= 2:
            log_failure_reason(f"{failed} messages failed — threshold is <2")
            log_blocking_result(True)
            return True

        log_page_load_success("Telegram messaging")
        log_blocking_result(False)
        return False
