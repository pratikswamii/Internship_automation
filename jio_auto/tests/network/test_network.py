from pages.network.devices.devices_page import DevicesPage
from pages.network.diagnostics.diagnostics_page import RunDiagnosticsPage
from pages.network.guest_wifi.guest_wifi_page import GuestWiFiPage
from pages.network.router.router_page import (
    RouterPage
)
from pages.network.network_security.network_security_page import (
    NetworkSecurityPage
)
from pages.network.wifi.wifi_page import (
    WiFiPage
)
from pages.network.speed_test.speed_test_page import (
    SpeedTestPage
)


class TestJioRouter:

    def test_jio_router(
            self,
            driver
    ):

        router_page = (
            RouterPage(driver)
        )
        # =====================================
        # STEP 1 → OPEN NETWORK
        # =====================================
        router_page.open_network_page()
        # =====================================
        # STEP 2 → OPEN JIO ROUTER
        # =====================================
        router_page.open_jio_router()
        # =====================================
        # STEP 3 → REVIEW DEVICE DETAILS
        # =====================================
        router_page.review_device_details()
        # =====================================
        # STEP 4 → RETURN NETWORK PAGE
        # =====================================
        router_page.return_to_network_homepage()
        # =====================================
        # STEP 5 → RETURN HOME PAGE
        # =====================================
        router_page.return_to_jiohome_homepage()



class TestNetworkSecurity:

    def test_enable_network_security(
            self,
            driver
    ):

        network_security_page = (
            NetworkSecurityPage(driver)
        )

        network_security_page.enable_network_security()

    def test_disable_network_security(
            self,
            driver
    ):

        network_security_page = (
            NetworkSecurityPage(driver)
        )

        network_security_page.disable_network_security()



class TestWiFi:

    def test_wifi_flow(
            self,
            driver
    ):

        wifi_page = (
            WiFiPage(driver)
        )

        wifi_page.perform_wifi_flow(
            wifi_name="Jio_Auto_Test",
            password="12345678"
        )



class TestSpeedTest:

    def test_speed_test(
            self,
            driver
    ):

        speed_test_page = (
            SpeedTestPage(driver)
        )

        speed_test_page.perform_speed_test_flow(
            device_name="Jio Router"
            # device_name="This Device"
        )





class TestDevices:

    def test_devices_flow(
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

    def test_unassign_device_flow(
            self,
            driver
    ):
        devices_page = (
            DevicesPage(driver)
        )

        devices_page.perform_unassign_flow(
            device_name="new_devices",

        )





class TestGuestWiFi:

    def test_guest_wifi_flow(
            self,
            driver
    ):

        guest_wifi_page = (
            GuestWiFiPage(driver)
        )

        guest_wifi_page.perform_guest_wifi_flow(
            wifi_name="Guest_Auto",
            password="12345678"
        )


from pages.network.reboot.reboot_page import (
    RebootPage
)


class TestReboot:

    def test_reboot_flow(
            self,
            driver
    ):

        reboot_page = (
            RebootPage(driver)
        )

        reboot_page.perform_reboot_flow()


class TestRunDiagnostics:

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
            # "Wi-Fi coverage and health"
            # "Set-Top Box device health"
            # "Set-Top Box remote connectivity"
        )