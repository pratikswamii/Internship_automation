import pytest

from pages.whatsapp_page import WhatsAppPage
from utils.loggers import (
    log_test_start, log_test_end,
    log_assertion, log_failure_reason
)


EXPECTED_BLOCKED_STATE = False


@pytest.mark.usefixtures("driver")
class TestWhatsapp:

    @pytest.mark.parametrize(
        "driver",
        ["com.whatsapp"],
        indirect=True
    )
    def test_whatsapp_blocking(self, driver):

        log_test_start("test_whatsapp_blocking", WhatsAppPage.APP_PACKAGE)

        page = WhatsAppPage(
            driver,
            WhatsAppPage.APP_PACKAGE
        )

        blocked = page.validate_blocking()

        print(f"\nWHATSAPP BLOCKED: {blocked}")

        log_test_end("test_whatsapp_blocking", blocked, EXPECTED_BLOCKED_STATE)

        passed = blocked == EXPECTED_BLOCKED_STATE
        log_assertion(passed, f"WhatsApp blocked={blocked} expected={EXPECTED_BLOCKED_STATE}")
        if not passed:
            log_failure_reason(
                f"WhatsApp assertion failed — blocked={blocked} expected={EXPECTED_BLOCKED_STATE}"
            )

        assert blocked == EXPECTED_BLOCKED_STATE
