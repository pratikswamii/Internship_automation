import pytest

from pages.zee5_page import Zee5Page
from utils.loggers import (
    log_test_start, log_test_end,
    log_assertion, log_failure_reason
)


EXPECTED_BLOCKED_STATE = True


class TestZee5:

    @pytest.mark.parametrize(
        "driver",
        ["com.graymatrix.did"],
        indirect=True
    )
    def test_zee5_blocking(self, driver):

        log_test_start("test_zee5_blocking", Zee5Page.APP_PACKAGE)

        page = Zee5Page(
            driver,
            Zee5Page.APP_PACKAGE
        )

        blocked = page.validate_blocking()

        print(f"\nZEE5 BLOCKED: {blocked}")

        log_test_end("test_zee5_blocking", blocked, EXPECTED_BLOCKED_STATE)

        passed = blocked == EXPECTED_BLOCKED_STATE
        log_assertion(passed, f"ZEE5 blocked={blocked} expected={EXPECTED_BLOCKED_STATE}")
        if not passed:
            log_failure_reason(
                f"ZEE5 assertion failed — blocked={blocked} expected={EXPECTED_BLOCKED_STATE}"
            )

        assert blocked == EXPECTED_BLOCKED_STATE
