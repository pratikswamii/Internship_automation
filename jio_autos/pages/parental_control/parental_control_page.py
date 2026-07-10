from core.base_page import (
    BasePage
)

from locators.parental_control.member_creation_locators import (
    ParentalControlLocators
)

from utils.dynamic_locator_builder import (
    DynamicLocatorBuilder
)

from utils.smart_scroll import (
    SmartScroll
)

from utils.navigation_helper import (
    NavigationHelper
)


class ParentalControlPage(
    BasePage
):

    # =====================================================
    # RETURN TO HOME PAGE SAFELY
    # =====================================================

    def return_to_home_page_safely(self):

        NavigationHelper.return_to_home_page(
            self
        )

        self.logger.info(
            "Returned safely to Home page"
        )

    # =====================================================
    # OPEN PARENTAL CONTROL PAGE
    # =====================================================

    def open_parental_control_page(self):

        self.ensure_on_home_page()

        self.sleep(3)
        self.logger.info(
            f"Current package: "
            f"{self.driver.current_package}"
        )

        self.logger.info(
            f"Current activity: "
            f"{self.driver.current_activity}"
        )
        parental_tile = (
            SmartScroll.scroll_until_visible(
                self,
                ParentalControlLocators
                .PARENTAL_CONTROL_TILE
            )
        )

        if not parental_tile:
            raise Exception(
                "Parental Control tile not found"
            )

        parental_tile.click()

        self.sleep(3)

        self.logger.info(
            "Opened Parental Control page"
        )

    # =====================================================
    # FETCH ALL MEMBERS
    # =====================================================

    def fetch_all_members(self):

        members = self.driver.find_elements(
            *DynamicLocatorBuilder
            .get_text_locator("")
        )

        member_names = []

        for member in members:

            text = member.text.strip()

            if (
                    text
                    and text not in member_names
            ):

                member_names.append(
                    text
                )

        self.logger.info(
            f"Available Members: "
            f"{member_names}"
        )

        return member_names

    # =====================================================
    # OPEN MEMBER
    # =====================================================

    def open_member(
            self,
            member_name
    ):

        member_locator = (
            DynamicLocatorBuilder
            .get_member_locator(
                member_name
            )
        )

        member = (
            SmartScroll.scroll_until_visible(
                self,
                member_locator
            )
        )

        if not member:

            raise Exception(
                f"Member not found: "
                f"{member_name}"
            )

        member.click()

        self.sleep(3)

        self.logger.info(
            f"Opened member: "
            f"{member_name}"
        )

    # =====================================================
    # FETCH AVAILABLE DEVICES
    # =====================================================

    def fetch_available_devices(self):

        devices = self.driver.find_elements(
            *DynamicLocatorBuilder
            .get_text_locator("")
        )

        device_names = []

        for device in devices:

            text = device.text.strip()

            if (
                    text
                    and text not in device_names
            ):

                device_names.append(
                    text
                )

        self.logger.info(
            f"Available Devices: "
            f"{device_names}"
        )

        return device_names

    # =====================================================
    # SELECT DEVICE
    # =====================================================

    def select_device(
            self,
            device_name
    ):

        device_locator = (
            DynamicLocatorBuilder
            .get_device_locator(
                device_name
            )
        )

        device = (
            SmartScroll.scroll_until_visible(
                self,
                device_locator
            )
        )

        if not device:

            self.logger.info(
                f"Device not found: "
                f"{device_name}"
            )

            return False

        device.click()

        self.sleep(2)

        self.logger.info(
            f"Selected device: "
            f"{device_name}"
        )

        return True