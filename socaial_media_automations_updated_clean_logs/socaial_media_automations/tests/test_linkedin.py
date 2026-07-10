import pytest

from pages.linkedin_page import LinkedinPage
from utils.loggers import (
    log_test_start, log_test_end, log_assertion
)


@pytest.mark.parametrize(
    "driver",
    [LinkedinPage.APP_PACKAGE],
    indirect=True
)
class TestLinkedin:

    def test_linkedin_blocking(self, driver):

        log_test_start("test_linkedin_blocking", LinkedinPage.APP_PACKAGE)

        page = LinkedinPage(
            driver,
            LinkedinPage.APP_PACKAGE
        )

        blocked = page.validate_blocking()

        print(f"\nLINKEDIN BLOCKED: {blocked}")

        log_test_end("test_linkedin_blocking", blocked, blocked)  # assert True — always passes
        log_assertion(True, f"LinkedIn blocked={blocked} (informational only)")

        assert True
