import time

from pages.base_page import BasePage
from utils.validators import Validators
from utils.loggers import (
    log_info, log_warning, log_error,
    log_page_load_start, log_page_load_success,
    log_navigation, log_network_error,
    log_blocking_result, log_failure_reason, log_retry
)


class WhatsAppPage(BasePage):

    APP_PACKAGE = "com.whatsapp"

    TEST_MESSAGES = [
        "testing",
        "hello",
        "layer7"
    ]

    def open_first_chat(self):

        log_info("Opening first available WhatsApp chat...")
        print("Opening first available chat...")

        time.sleep(5)

        possible_xpaths = [

            # WhatsApp chat list rows
            '(//androidx.recyclerview.widget.RecyclerView/*)[1]',

            '(//*[contains(@resource-id,"conversation_row")])[1]',

            '(//*[contains(@resource-id,"contact_row")])[1]',

            '(//android.widget.ListView/*)[1]'
        ]

        for xpath in possible_xpaths:

            try:

                clicked = self.click_element([xpath])

                if clicked:

                    log_navigation("WhatsApp chat conversation")
                    print("Chat opened successfully")

                    time.sleep(3)

                    return True

            except Exception:
                pass

        log_failure_reason("No WhatsApp chat found in list")
        print("No chat found")

        return False

    def send_message(self, message):

        log_info(f"Sending WhatsApp message: {message}")
        print(f"Sending message: {message}")

        message_box_xpaths = [

            '//android.widget.EditText',

            '//*[contains(@resource-id,"entry")]',

            '//*[contains(@resource-id,"message_input")]'
        ]

        typed = self.type_text(
            message_box_xpaths,
            message
        )

        if not typed:

            log_failure_reason("Failed typing WhatsApp message — input box not found")
            print("Failed typing message")

            return False

        send_button_xpaths = [

            '//*[contains(@content-desc,"Send")]',

            '//*[contains(@resource-id,"send")]',

            '//*[contains(@resource-id,"send_button")]'
        ]

        send_clicked = self.click_element(
            send_button_xpaths
        )

        if not send_clicked:

            log_failure_reason("WhatsApp send button not found")
            print("Send button click failed")

            return False

        log_info("WhatsApp message sent — validating network state...")
        print("Message sent. Validating network state...")

        time.sleep(8)

        source = self.get_page_source()

        if Validators.detect_network_error(source):

            log_network_error()
            print("Network error detected")

            return False

        log_info(f"WhatsApp message delivered successfully: {message}")
        print("Message delivered successfully")

        return True

    def validate_blocking(self):

        log_info("WhatsApp blocking validation started")
        log_page_load_start("WhatsApp homepage")

        self.launch_app()

        time.sleep(10)

        opened = self.open_first_chat()

        if not opened:

            log_failure_reason("Unable to open any WhatsApp chat")
            print("Unable to open any chat")
            log_blocking_result(True)
            return True

        success = 0
        failed = 0

        for idx, msg in enumerate(self.TEST_MESSAGES, 1):

            if failed > 0:
                log_retry(idx, len(self.TEST_MESSAGES), f"previous message failed")

            result = self.send_message(msg)

            if result:
                success += 1
                log_info(f"WhatsApp message {idx} delivered — total success: {success}")
            else:
                failed += 1
                log_warning(f"WhatsApp message {idx} failed — total failures: {failed}")

            time.sleep(3)

        log_info(f"WhatsApp — Success: {success} | Failed: {failed}")
        print(f"\nSuccess Count : {success}")
        print(f"Failed Count  : {failed}")

        blocked = failed >= 2

        if blocked:
            log_failure_reason(f"{failed} messages failed — threshold is <2 failures")
        else:
            log_page_load_success("WhatsApp messaging")

        log_blocking_result(blocked)

        return blocked
