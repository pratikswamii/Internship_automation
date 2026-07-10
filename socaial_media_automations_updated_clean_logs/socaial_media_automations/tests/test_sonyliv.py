import pytest

from pages.sonyliv_page import SonyLivPage
from utils.loggers import (
    log_test_start, log_test_end,
    log_assertion, log_failure_reason
)


EXPECTED_BLOCKED_STATE = True


class TestSonyLiv:

    @pytest.mark.parametrize(
        "driver",
        ["com.sonyliv"],
        indirect=True
    )
    def test_sonyliv_blocking(self, driver):

        log_test_start("test_sonyliv_blocking", SonyLivPage.APP_PACKAGE)

        page = SonyLivPage(
            driver,
            SonyLivPage.APP_PACKAGE
        )

        blocked = page.validate_blocking()

        print(f"\nSONY LIV BLOCKED: {blocked}")

        log_test_end("test_sonyliv_blocking", blocked, EXPECTED_BLOCKED_STATE)

        passed = blocked == EXPECTED_BLOCKED_STATE
        log_assertion(passed, f"SonyLiv blocked={blocked} expected={EXPECTED_BLOCKED_STATE}")
        if not passed:
            log_failure_reason(
                f"SonyLiv assertion failed — blocked={blocked} expected={EXPECTED_BLOCKED_STATE}"
            )

        assert blocked == EXPECTED_BLOCKED_STATEc
