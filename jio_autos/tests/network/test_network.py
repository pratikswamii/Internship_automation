import allure

from locators.network.devices.devices_locators import DevicesLocators
from pages.network.devices.devices_page import DevicesPage
from pages.network.diagnostics.diagnostics_page import RunDiagnosticsPage
from pages.network.guest_wifi.guest_wifi_page import GuestWiFiPage
from pages.network.router.router_page import RouterPage
from pages.network.network_security.network_security_page import (
    NetworkSecurityPage
)
from pages.network.wifi.wifi_page import WiFiPage
from pages.network.speed_test.speed_test_page import SpeedTestPage
from pages.network.reboot.reboot_page import RebootPage

from utils.test_case import tc

@tc(
        "TC-0061",
        "Verify navigation to Network Page"
    )
# ==========================================================
# ROUTER
# ==========================================================

@allure.feature("Network")
class TestJioRouter:

    @tc(
        "TC-0039",
        "Verify viewing of device details"
    )


    def test_TC_0039_verify_viewing_of_device_details(
            self,
            driver
    ):

        router_page = RouterPage(driver)

        router_page.open_network_page()

        router_page.open_jio_router()

        router_page.review_device_details()

        router_page.return_to_network_homepage()

        router_page.return_to_jiohome_homepage()


# ==========================================================
# NETWORK SECURITY
# ==========================================================

@allure.feature("Network Security")
class TestNetworkSecurity:

    @tc(
        "TC-0049",
        "Verify enabling of network security feature"
    )
    def test_TC_0049_verify_enabling_network_security_feature(
            self,
            driver
    ):

        network_security_page = (
            NetworkSecurityPage(driver)
        )

        network_security_page.enable_network_security()

    @tc(
        "TC-0049",
        "Verify enabling of network security feature"
    )
    def test_TC_0049_verify_enabling_of_network_security_feature(
            self,
            driver
    ):

        network_security_page = (
            NetworkSecurityPage(driver)
        )

        network_security_page.disable_network_security()


# ==========================================================
# WIFI
# ==========================================================

@allure.feature("WiFi")
class TestWiFi:

    @tc(
        "TC-0075",
        "Verify edit WiFi SSID name under Network tab"
    )
    def test_TC_0075_verify_edit_wifi_ssid_name_under_network_tab(
            self,
            driver
    ):

        wifi_page = (
            WiFiPage(driver)
        )

        wifi_page.perform_wifi_flow(
            wifi_name="New-Dev-130",
            password="12345678"
        )
    @tc(
        "TC-0076",
        "Verify edit WiFi password under Network tab"
    )
    def test_TC_0076_verify_password_under_network_tab(
            self,
            driver
    ):

        wifi_page = (
            WiFiPage(driver)
        )

        wifi_page.perform_wifi_flow(
            wifi_name="New-jio",
            password="12345678"
        )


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












# ==========================================================
# DEVICES
# ==========================================================

@allure.feature("Devices")
class TestDevices:

    @tc(
        "TC-0036",
        "Verify display of all devices in Devices section"
    )
    def test_TC_0036_verify_display_of_all_devices(
            self,
            driver
    ):
        devices_page = DevicesPage(driver)

        devices_page.open_devices_page()

        devices_page.print_devices(
            DevicesLocators.ALL_TAB,
            "All"
        )

        devices_page.return_to_home_page()

    @tc(
        "TC-0037",
        "Verify display of online devices only"
    )
    def test_TC_0037_verify_display_of_online_devices(
            self,
            driver
    ):
        devices_page = DevicesPage(driver)

        devices_page.open_devices_page()

        devices_page.print_devices(
            DevicesLocators.ONLINE_TAB,
            "Online"
        )

        devices_page.return_to_home_page()

    @tc(
        "TC-0038",
        "Verify display of offline devices only"
    )
    def test_TC_0038_verify_display_of_offline_devices(
            self,
            driver
    ):
        devices_page = DevicesPage(driver)

        devices_page.open_devices_page()

        devices_page.print_devices(
            DevicesLocators.OFFLINE_TAB,
            "Offline"
        )

        devices_page.return_to_home_page()

    @tc(
        "TC-0039",
        "Verify viewing of device details"
    )
    def test_TC_0039_verify_viewing_of_device_details(
            self,
            driver
    ):
        devices_page = DevicesPage(driver)

        devices_page.open_devices_page()

        assert devices_page.select_device(
            "new_device"
        )

        devices_page.logger.info(
            "Device details opened successfully"
        )

        devices_page.return_to_network_page()

        devices_page.return_to_home_page()

    @tc(
        "TC-0040",
        "Verify renaming of a device"
    )
    def test_TC_0040_verify_renaming_of_device(
            self,
            driver
    ):
        devices_page = DevicesPage(driver)

        devices_page.open_devices_page()

        assert devices_page.select_device(
            "new_device"
        )

        devices_page.edit_device_name(
            "new_devices"
        )

        devices_page.return_to_network_page()

        devices_page.return_to_home_page()

    @tc(
        "TC-0041",
        "Verify assigning a device to a member profile"
    )
    def test_TC_0041_verify_assigning_device_to_member_profile(
            self,
            driver
    ):
        devices_page = DevicesPage(driver)

        devices_page.assign_device_to_member(
            device_name="new_device"
        )


















# ==========================================================
# GUEST WIFI
# ==========================================================

@allure.feature("Guest WiFi")
class TestGuestWiFi:

    @tc(
        "TC-0075",
        "Verify Guest WiFi SSID creation and configuration"
    )
    def test_TC_0075_verify_guest_wifi_ssid_creation_and_configuration(
            self,
            driver
    ):

        guest_wifi_page = (
            GuestWiFiPage(driver)
        )

        guest_wifi_page.perform_guest_wifi_flow(
            wifi_name="Air_fiber_sub6_updated",
            password="12345678"
        )
    @tc(
        "TC-0076",
        "Verify edit WiFi password under Network tab"
    )
    def test_TC_0076_verify_edit_wifi_password_under_networkk_tab(
            self,
            driver
    ):

        guest_wifi_page = (
            GuestWiFiPage(driver)
        )

        guest_wifi_page.perform_guest_wifi_flow(
            wifi_name="Air_fiber_sub6_updated",
            password="12345678"
        )


# ==========================================================
# REBOOT
# ==========================================================

@allure.feature("Reboot")
class TestReboot:

    @tc(
        "TC-0068",
        "Verify Access Point reboot via application"
    )
    def test_TC_0068_verify_access_point_reboot_via_application(
            self,
            driver
    ):

        reboot_page = (
            RebootPage(driver)
        )

        reboot_page.perform_reboot_flow()
    @tc(
        "TC-0045",
        "Verify router reboot behavior when internet is blocked on a device"
    )
    def test_TC_0045_Verify_router_reboot_behavior_when_internet_is_blocked_on_a_device(
            self,
            driver
    ):

        reboot_page = (
            RebootPage(driver)
        )

        reboot_page.perform_reboot_flow()


# ==========================================================
# DIAGNOSTICS
# ==========================================================

@allure.feature("Diagnostics")
class TestRunDiagnostics:

    @tc(
        "TC-CUSTOM-002",
        "Verify diagnostics execution for Internet connectivity"
    )
    def test_run_diagnostics(
            self,
            driver
    ):

        diagnostics_page = (
            RunDiagnosticsPage(driver)
        )

        diagnostics_page.perform_run_diagnostics_flow(
            diagnostics_option=
            "Internet connectivity"
        )



