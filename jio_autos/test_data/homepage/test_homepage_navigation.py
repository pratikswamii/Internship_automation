
import allure
from core.base_test import BaseTest
from locators.homepage.home_navigation_locators import HomeNavigationLocators


@allure.feature("Homepage Navigation")
class TestHomepageNavigation(BaseTest):

    def test_homepage_navigation(self):
        navigation = HomeNavigationLocators(self.driver)

        navigation.verify_homepage_loaded()

        modules = [
            "jio_router",
            "plus_icon",
            "bell_icon",
            "guest_wifi",
            "Remote",
            "reboot",
            "block_access",
            "parental_control",
            "smart_devices",
            "network",
            "more"
        ]

        for module in modules:
            navigation.open_module_and_return(module)


def test_switch_account(
        home_page,
        switch_account_page
):

    home_page.open_switch_account()

    routers = switch_account_page.get_available_routers()

    current_router = switch_account_page.get_selected_router()

    assert current_router is not None
    assert len(routers) > 1

    target_router = next(
        router
        for router in routers
        if router != current_router
    )

    switch_account_page.select_router(target_router)

    home_page.wait_for_refresh()

    home_page.open_switch_account()

    selected_router = switch_account_page.get_selected_router()

    assert selected_router == target_router

    switch_account_page.close_popup()
