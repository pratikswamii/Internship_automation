import allure

from core.base_test import (
    BaseTest
)

from pages.login.login_page import (
    LoginPage
)


@allure.feature("Login")
class TestLogin(BaseTest):

    def test_login_flow(self):

        login = LoginPage(
            self.driver
        )

        login.login(

            mobile_number=
            "8104913714"
        )