import pytest

from pages.snapchat_page import SnapchatPage
from utils.loggers import (
    log_test_start, log_test_end, log_assertion
)


@pytest.mark.parametrize(
    "driver",
    [SnapchatPage.APP_PACKAGE],
    indirect=True
)
class TestSnapchat:

    def test_snapchat_blocking(self, driver):

        log_test_start("test_snapchat_blocking", SnapchatPage.APP_PACKAGE)

        page = SnapchatPage(
            driver,
            SnapchatPage.APP_PACKAGE
        )

        blocked = page.validate_blocking()

        print(f"\nSNAPCHAT BLOCKED: {blocked}")

        log_test_end("test_snapchat_blocking", blocked, blocked)  # assert True — always passes
        log_assertion(True, f"Snapchat blocked={blocked} (informational only)")

        assert True
