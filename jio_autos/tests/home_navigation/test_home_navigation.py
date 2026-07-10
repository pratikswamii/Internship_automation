import time

import allure
import pytest
from appium.webdriver.common.appiumby import AppiumBy

from locators.homepage.home_navigation_locators import HomeNavigationLocators
from pages.home_navigation.home_navigation_page import HomeNavigationPage
from pages.network.devices.devices_page import DevicesPage
from pages.network.guest_wifi.guest_wifi_page import GuestWiFiPage
from pages.network.speed_test.speed_test_page import SpeedTestPage
from utils.test_case import tc

@tc(
        "TC-0060",
        "Verify navigation to Jio Home dashboard"
    )
def test_home_dashboard_discovery(driver):

    home = HomeNavigationPage(driver)

    available, unavailable = home.discover_dashboard_modules()

    assert len(available) > 0


@tc(
    "TC-0059",
    "Verify Switch Account details"
)
def test_switch_account(driver):

    home_page = HomeNavigationPage(driver)

    home_page.open_switch_account()

    selected_router = (
        home_page.get_selected_router()
    )

    available_routers = (
        home_page.get_available_routers()
    )

    home_page.obs.log_validation(
        f"Selected Router : {selected_router}"
    )

    home_page.obs.log_validation(
        f"Available Routers : {available_routers}"
    )

    assert len(available_routers) > 0

    home_page.close_switch_account_popup()

    home_page.ensure_on_home_page()

    home_page.obs.log_pass(
        "Switch Account details fetched successfully"
    )

def test_add_device_navigation(driver):

    home_page = HomeNavigationPage(driver)

    options = home_page.explore_add_device()

    assert len(options) > 0

    home_page.obs.log_pass(
        "Add Device explored successfully"
    )

# notification

@tc(
    "TC-0055",
    "Verify notification for newly connected device"
)
def test_notifications(driver):

    page = HomeNavigationPage(driver)

    page.open_notifications()

    alerts = page.get_alert_data()

    page.obs.log_validation(
        f"Alerts Count: {len(alerts)}"
    )

    page.obs.log_validation(
        f"Alerts Data: {alerts}"
    )

    assert alerts is not None

    page.close_notifications()

@tc(
    "TC-0051",
    "Verify display of different types of security threats"
)
def test_security_events(driver):

    page = HomeNavigationPage(driver)

    page.open_notifications()

    page.open_security_events()

    security_events = (
        page.get_security_event_data()
    )

    page.obs.log_validation(
        f"Security Event Count: "
        f"{len(security_events)}"
    )

    page.obs.log_validation(
        f"Security Events Data: "
        f"{security_events}"
    )

    assert security_events is not None

    page.close_notifications()
@tc(
    "TC-0052",
    "Verify viewing detailed information of a security threat"
)
def test_security_events(driver):

    page = HomeNavigationPage(driver)

    page.open_notifications()

    page.open_security_events()

    security_events = (
        page.get_security_event_data()
    )

    page.obs.log_validation(
        f"Security Event Count: "
        f"{len(security_events)}"
    )

    page.obs.log_validation(
        f"Security Events Data: "
        f"{security_events}"
    )

    assert security_events is not None

    page.close_notifications()


@tc(
    "TC-0050",
    "Verify filtering of security events for last 24 hours, last 7 days, last 30 days"
)
def test_security_event_filtering(driver):

    page = HomeNavigationPage(driver)

    filters = [
        "30 Days",
        "7 Days",
        "24 Hours"
    ]

    page.open_notifications()

    page.open_security_events()

    for filter_name in filters:

        page.obs.log_step(
            f"Applying Filter: {filter_name}"
        )

        page.apply_security_event_filter(
            filter_name
        )

        events = (
            page.get_security_event_data()
        )

        page.obs.log_validation(
            f"\nFilter: {filter_name}"
            f"\nEvent Count: {len(events)}"
            f"\nEvents: {events}"
        )

    page.close_notifications()


    page = HomeNavigationPage(driver)



def test_online_status(driver):

    home_page = HomeNavigationPage(driver)

    status = home_page.get_online_status()

    home_page.obs.log_validation(
        f"Online Status: {status}"
    )

    assert status

@tc(
        "TC-0058",
        "Verify blocking internet access for a device from Notification"
    )

def test_block_internet_from_notification(driver):

    page = HomeNavigationPage(driver)

    page.open_new_device_details()

    page.block_internet_access()

    page.navigate_back()


@tc(
    "TC-0044",
    "Verify unblocking internet access for a device"
)

def test_allow_internet_from_notification(driver):

    page = HomeNavigationPage(driver)

    page.open_new_device_details()

    page.allow_internet_access()

    page.navigate_back()


@pytest.mark.smoke
@pytest.mark.notifications
@tc(
    "TC-0056",
    "Verify assigning a newly connected device to an existing user profile"
)

def test_assign_member_from_notification(driver):

    page = HomeNavigationPage(driver)

    page.open_new_device_details()

    page.click(
        HomeNavigationLocators.LINK_TO_MEMBER
    )

    available_members = (
        page.get_available_members()
    )

    page.obs.log_validation(
        f"Available Members: {available_members}"
    )

    valid_members = []

    for member in available_members:

        if (
            member == "Custom categorie"
            or member == "No Device"
            or "Devices" in member
        ):
            continue

        valid_members.append(member)

    assert len(valid_members) > 0, (
        "No valid members available for assignment"
    )

    member_name = valid_members[0]

    page.obs.log_validation(
        f"Selected Member For Assignment: {member_name}"
    )

    page.select_member(member_name)

    page.obs.log_pass(
        f"Member Assigned Successfully: {member_name}"
    )

    page.navigate_back()


@tc(
    "TC-0056",
    "Verify notification for newly connected device"
)

def test_fetch_device_details(driver):

    page = HomeNavigationPage(driver)

    page.open_new_device_details()

    details = page.get_device_details()

    page.obs.log_validation(
        f"Device Name : {details['device_name']}"
    )

    page.obs.log_validation(
        f"Linked User : {details['linked_user']}"
    )

    page.navigate_back()


# ==========================================================
# SPEED TEST
# ==========================================================

@allure.feature("Speed Test")
class TestSpeedTest:

    @tc(
        "TC-0062",
        "Verify speed test on Access Point under Network tab"
    )
    def test_TC_0062_verify_speed_test_on_access_point(
            self,
            driver
    ):

        speed_test_page = (
            SpeedTestPage(driver)
        )

        speed_test_page.perform_speed_test_flow(
            device_name="Jio Router"
        )
    @tc(
        "tc-0063",
        "Verify multiple consecutive speed test executions"
    )
    def test_TC_0062_verify_speed_test_on_access_point(
            self,
            driver
    ):

        speed_test_page = (
            SpeedTestPage(driver)
        )

        speed_test_page.perform_speed_test_flow(
            device_name="Jio Router"
        )



# ==========================================================
# DEVICES
# ==========================================================

@allure.feature("Devices")
class TestDevices:

    @tc(
        "TC-0064",
        "Verify Devices page functionality"
    )
    def test_TC_0064_verify_devices_page_functionality(
            self,
            driver
    ):

        devices_page = (
            DevicesPage(driver)
        )

        devices_page.perform_devices_flow(
            device_name="new_device",
            new_device_name="new_devices"
        )

    @tc(
        "TC-0042",
        "Verify unassigning a device from a member profile"
    )
    def test_TC_0042_verify_unassigning_device_from_member_profile(
            self,
            driver
    ):

        devices_page = (
            DevicesPage(driver)
        )

        devices_page.perform_unassign_flow(
            device_name="new_devices"
        )


# ==========================================================
# GUEST WIFI
# ==========================================================

@allure.feature("Guest WiFi")
class TestGuestWiFi:

    @tc(
        "TC-0065 and tc-0067",
        "Verify creation of Guest WiFi SSID and Verify modification of Guest WiFi SSID password and expiry time",

    )
    def test_TC_0065_TC_0067_verify_guest_wifi_configuration(
            self,
            driver
    ):

        guest_wifi_page = (
            GuestWiFiPage(driver)
        )

        guest_wifi_page.perform_guest_wifi_flow(
            wifi_name="New-Dev-130",
            password="12345678"
        )

