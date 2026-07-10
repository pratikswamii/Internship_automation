import pytest

from pages.jiosaavn_page import JioSaavnPage
from utils.loggers import (
    log_test_start, log_test_end,
    log_assertion, log_failure_reason
)

EXPECTED_BLOCKED_STATE = False


class TestJioSaavn:

    @pytest.mark.parametrize(
        "driver",
        ["com.jio.media.jiobeats"],
        indirect=True
    )
    def test_jiosaavn_blocking(self, driver):

        log_test_start("test_jiosaavn_blocking", JioSaavnPage.APP_PACKAGE)

        page = JioSaavnPage(
            driver,
            JioSaavnPage.APP_PACKAGE
        )

        blocked = page.validate_blocking()

        print(f"\nJIOSAAVN BLOCKED: {blocked}")

        log_test_end("test_jiosaavn_blocking", blocked, EXPECTED_BLOCKED_STATE)

        passed = blocked == EXPECTED_BLOCKED_STATE
        log_assertion(passed, f"JioSaavn blocked={blocked} expected={EXPECTED_BLOCKED_STATE}")
        if not passed:
            log_failure_reason(
                f"JioSaavn assertion failed — blocked={blocked} expected={EXPECTED_BLOCKED_STATE}"
            )

        assert blocked == EXPECTED_BLOCKED_STATE
