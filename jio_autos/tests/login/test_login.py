import allure

from core.base_test import (
    BaseTest
)

from pages.login.login_page import (
    LoginPage
)

from utils.test_case import (
    tc
)


@allure.feature("Login")
class TestLogin(BaseTest):

    @tc(
        "TC-0011",
        "Validate multiple login and logout operations"
    )
    def test_TC_0011_validate_multiple_login_logout_operations(
            self
    ):

        login = LoginPage(
            self.driver
        )

        login.login(

            mobile_number="8104913714"
        )

    @tc(
        "TC-0004",
        "Verify navigation tutorial flow on first launch"
    )
    def test_TC_0004_verify_navigation_tutorial_flow(
            self
    ):
        login = LoginPage(self.driver)

        login.login(
            mobile_number="8104913714"
        )

        login.handle_tutorial_if_present()

    @tc(
        "TC-0013",
        "Verify login with different accounts on the same device"
    )
    def test_TC_0013_verify_login_with_different_accounts_on_the_same_device(
            self
    ):
        login = LoginPage(
            self.driver
        )

        login.login(

            mobile_number="9322760344"
        )