import pytest

from pages.netflix_page import NetflixPage
from utils.loggers import (
    log_test_start, log_test_end,
    log_blocking_result, log_assertion, log_failure_reason
)


EXPECTED_BLOCKED_STATE = True


class TestNetflix:

    @pytest.mark.parametrize(
        "driver",
        ["com.netflix.mediaclient"],
        indirect=True
    )
    def test_netflix_blocking(self, driver):

        log_test_start("test_netflix_blocking", NetflixPage.APP_PACKAGE)

        page = NetflixPage(
            driver,
            NetflixPage.APP_PACKAGE
        )

        blocked = page.validate_blocking()

        print(f"\nNETFLIX BLOCKED: {blocked}")

        log_test_end("test_netflix_blocking", blocked, EXPECTED_BLOCKED_STATE)

        passed = blocked == EXPECTED_BLOCKED_STATE
        log_assertion(passed, f"Netflix blocked={blocked} expected={EXPECTED_BLOCKED_STATE}")

        if not passed:
            log_failure_reason(
                f"Netflix assertion failed — blocked={blocked} but expected={EXPECTED_BLOCKED_STATE}"
            )

        assert blocked == EXPECTED_BLOCKED_STATE
