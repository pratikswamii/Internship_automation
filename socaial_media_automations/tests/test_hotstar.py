import pytest

from pages.hotstar_page import HotstarPage
from utils.loggers import (
    log_test_start, log_test_end,
    log_assertion, log_failure_reason
)

EXPECTED_BLOCKED_STATE = False


class TestHotstar:

    @pytest.mark.parametrize(
        "driver",
        ["in.startv.hotstar"],
        indirect=True
    )
    def test_hotstar_blocking(self, driver):

        log_test_start("test_hotstar_blocking", HotstarPage.APP_PACKAGE)

        page = HotstarPage(
            driver,
            HotstarPage.APP_PACKAGE
        )

        blocked = page.validate_blocking()

        print(f"\nHOTSTAR BLOCKED: {blocked}")

        log_test_end("test_hotstar_blocking", blocked, EXPECTED_BLOCKED_STATE)

        passed = blocked == EXPECTED_BLOCKED_STATE
        log_assertion(passed, f"Hotstar blocked={blocked} expected={EXPECTED_BLOCKED_STATE}")
        if not passed:
            log_failure_reason(
                f"Hotstar assertion failed — blocked={blocked} expected={EXPECTED_BLOCKED_STATE}"
            )

        assert blocked == EXPECTED_BLOCKED_STATE
