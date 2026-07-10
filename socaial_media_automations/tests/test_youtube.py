import pytest

from pages.youtube_page import YouTubePage
from utils.loggers import (
    log_test_start, log_test_end,
    log_assertion, log_failure_reason
)


EXPECTED_BLOCKED_STATE = True


class TestYouTube:

    @pytest.mark.parametrize(
        "driver",
        ["com.google.android.youtube"],
        indirect=True
    )
    def test_youtube_blocking(self, driver):

        log_test_start("test_youtube_blocking", YouTubePage.APP_PACKAGE)

        page = YouTubePage(
            driver,
            YouTubePage.APP_PACKAGE
        )

        blocked = page.validate_blocking()

        print(f"\nYOUTUBE BLOCKED: {blocked}")

        log_test_end("test_youtube_blocking", blocked, EXPECTED_BLOCKED_STATE)

        passed = blocked == EXPECTED_BLOCKED_STATE
        log_assertion(passed, f"YouTube blocked={blocked} expected={EXPECTED_BLOCKED_STATE}")
        if not passed:
            log_failure_reason(
                f"YouTube assertion failed — blocked={blocked} expected={EXPECTED_BLOCKED_STATE}"
            )

        assert blocked == EXPECTED_BLOCKED_STATE
