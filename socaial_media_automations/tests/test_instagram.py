import pytest

from pages.instagram_page import InstagramPage
from utils.loggers import (
    log_test_start, log_test_end,
    log_assertion, log_failure_reason
)


# TRUE  = app should be blocked
# FALSE = app should work
EXPECTED_BLOCKED_STATE = False


@pytest.mark.usefixtures("driver")
class TestInstagram:

    @pytest.mark.parametrize(
        "driver",
        ["com.instagram.android"],
        indirect=True
    )
    def test_instagram_blocking(self, driver):

        log_test_start("test_instagram_blocking", InstagramPage.APP_PACKAGE)

        page = InstagramPage(
            driver,
            InstagramPage.APP_PACKAGE
        )

        blocked = page.validate_blocking()

        print(f"\nINSTAGRAM BLOCKED: {blocked}")

        log_test_end("test_instagram_blocking", blocked, EXPECTED_BLOCKED_STATE)

        passed = blocked == EXPECTED_BLOCKED_STATE
        log_assertion(passed, f"Instagram blocked={blocked} expected={EXPECTED_BLOCKED_STATE}")
        if not passed:
            log_failure_reason(
                f"Instagram assertion failed — blocked={blocked} expected={EXPECTED_BLOCKED_STATE}"
            )

        assert blocked == EXPECTED_BLOCKED_STATE
