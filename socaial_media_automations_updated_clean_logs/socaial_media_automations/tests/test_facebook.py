import pytest

from pages.facebook_page import FacebookPage
from utils.loggers import (
    log_test_start, log_test_end,
    log_blocking_result, log_assertion, log_failure_reason
)


# ==========================================
# EXPECTED RESULT
# ==========================================
# True  = Facebook SHOULD be blocked
# False = Facebook SHOULD work normally
# ==========================================

EXPECTED_BLOCKED_STATE = False


class TestFacebook:

    @pytest.mark.parametrize(
        "driver",
        ["com.facebook.katana"],
        indirect=True
    )
    def test_facebook_blocking(self, driver):

        log_test_start("test_facebook_blocking", FacebookPage.APP_PACKAGE)

        page = FacebookPage(
            driver,
            FacebookPage.APP_PACKAGE
        )

        blocked = page.validate_blocking()

        print("\n===================================")
        print(f"FACEBOOK BLOCKED: {blocked}")
        print(f"EXPECTED STATE : {EXPECTED_BLOCKED_STATE}")
        print("===================================\n")

        log_test_end("test_facebook_blocking", blocked, EXPECTED_BLOCKED_STATE)

        if EXPECTED_BLOCKED_STATE:

            passed = blocked is True
            log_assertion(passed, "Facebook expected to be blocked")
            if not passed:
                log_failure_reason(
                    "Facebook traffic is NOT blocked but policy expects it to be blocked"
                )

            assert blocked is True, (
                "Facebook traffic is NOT blocked "
                "but policy expects it to be blocked"
            )

        else:

            passed = blocked is False
            log_assertion(passed, "Facebook expected to be unblocked")
            if not passed:
                log_failure_reason(
                    "Facebook appears blocked but policy expects it to work"
                )

            assert blocked is False, (
                "Facebook appears blocked "
                "but policy expects it to work"
            )
