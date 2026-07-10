import pytest

from pages.urls_page import UrlsPage
from utils.loggers import (
    log_test_start, log_test_end,
    log_assertion, log_failure_reason
)


EXPECTED_BLOCKED_STATE = False


class TestUrls:

    @pytest.mark.parametrize(
        "driver",
        ["com.android.chrome"],
        indirect=True
    )
    def test_urls_blocking(self, driver):

        log_test_start("test_urls_blocking", UrlsPage.APP_PACKAGE)

        page = UrlsPage(
            driver,
            UrlsPage.APP_PACKAGE
        )

        blocked = page.validate_blocking()

        print(f"\nURL FILTERING BLOCKED: {blocked}")

        log_test_end("test_urls_blocking", blocked, EXPECTED_BLOCKED_STATE)

        passed = blocked == EXPECTED_BLOCKED_STATE
        log_assertion(passed, f"URLs blocked={blocked} expected={EXPECTED_BLOCKED_STATE}")
        if not passed:
            log_failure_reason(
                f"URL filtering assertion failed — blocked={blocked} expected={EXPECTED_BLOCKED_STATE}"
            )

        assert blocked == EXPECTED_BLOCKED_STATE
