from appium.webdriver.common.appiumby import (
    AppiumBy
)

from locators.parental_control.profile_settings_locator import ProfileSettingsLocators
from pages.parental_control.member_management_page import (
    MemberManagementPage
)



from utils.dynamic_locator_builder import (
    DynamicLocatorBuilder
)

from utils.smart_scroll import (
    SmartScroll
)


class ProfileSettingsPage(
    MemberManagementPage
):

    # =====================================================
    # OPEN PROFILE SETTINGS
    # =====================================================

    def open_profile_settings(
            self,
            member_name
    ):

        self.open_member(
            member_name
        )

        self.logger.info(
            f"Opened profile settings for: "
            f"{member_name}"
        )

    # =====================================================
    # GET TOGGLE STATE
    # =====================================================

    def get_toggle_state(
            self,
            locator
    ):

        toggle = self.wait_for_element(
            locator
        )

        checked = str(
            toggle.get_attribute(
                "checked"
            )
        ).lower()

        return checked == "true"

    # =====================================================
    # CLICK DURATION
    # =====================================================

    def select_pause_duration(
            self,
            duration="10"
    ):

        duration_locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().text("{duration}")'
        )

        duration_element = (
            SmartScroll.scroll_until_visible(
                self,
                duration_locator
            )
        )

        if not duration_element:

            raise Exception(
                f"Duration not found: "
                f"{duration}"
            )

        duration_element.click()

        self.logger.info(
            f"Selected pause duration: "
            f"{duration}"
        )


    # =====================================================
    # PAUSE INTERNET
    # =====================================================

    def pause_internet(
            self,
            member_name,
            duration="10"
    ):
        self.ensure_on_home_page()

        self.open_parental_control_page()
        self.open_profile_settings(
            member_name
        )

        # ==========================================
        # CHECK CURRENT STATE
        # ==========================================

        current_state = (
            self.get_toggle_state(
                ProfileSettingsLocators
                .PAUSE_INTERNET_TOGGLE
            )
        )

        self.logger.info(
            f"Current pause state: "
            f"{current_state}"
        )

        # ==========================================
        # ALREADY PAUSED
        # ==========================================

        if current_state:
            self.logger.info(
                "Skip Action: Internet is already paused"
            )

            self.return_to_home_page_safely()

            return

        # ==========================================
        # ENABLE TOGGLE
        # ==========================================

        self.click(
            ProfileSettingsLocators
            .PAUSE_INTERNET_TOGGLE
        )

        self.logger.info(
            "Clicked pause internet toggle"
        )

        self.sleep(3)

        # ==========================================
        # ASSIGN DEVICE POPUP
        # ==========================================

        if self.is_visible(
                ProfileSettingsLocators
                        .ASSIGN_DEVICE_POPUP,
                timeout=5
        ):
            self.logger.info(
                "Device not assigned"
            )

            self.click(
                ProfileSettingsLocators
                .OK_BUTTON
            )

            return

        # ==========================================
        # ERROR POPUP
        # ==========================================

        if self.is_visible(
                ProfileSettingsLocators
                        .ERROR_POPUP,
                timeout=5
        ):
            self.logger.info(
                "Error popup displayed"
            )

            self.click(
                ProfileSettingsLocators
                .CANCEL_BUTTON
            )

            self.logger.info(
                "Clicked Cancel"
            )

            return

        # ==========================================
        # SELECT DURATION
        # ==========================================

        self.select_pause_duration(
            duration
        )

        # ==========================================
        # CONFIRM
        # ==========================================

        self.click(
            ProfileSettingsLocators
            .CONFIRM_BUTTON
        )

        self.sleep(3)

        self.logger.info(
            f"Internet paused for "
            f"{duration} minutes"
        )

        self.return_to_home_page_safely()



    # =====================================================
    # RESUME INTERNET
    # =====================================================

    def resume_internet(
            self,
            member_name
    ):
        self.ensure_on_home_page()

        self.open_parental_control_page()
        self.open_profile_settings(
            member_name
        )

        current_state = (
            self.get_toggle_state(
                ProfileSettingsLocators
                .PAUSE_INTERNET_TOGGLE
            )
        )

        self.logger.info(
            f"Current pause state: "
            f"{current_state}"
        )

        # ==========================================
        # ALREADY ACTIVE
        # ==========================================

        if not current_state:
            self.logger.info(
                "Skip Action: Internet is already unpaused"
            )

            self.return_to_home_page_safely()

            return

        # ==========================================
        # CLICK TOGGLE
        # ==========================================

        self.click(
            ProfileSettingsLocators
            .PAUSE_INTERNET_TOGGLE
        )

        self.logger.info(
            "Clicked resume internet toggle"
        )

        self.sleep(3)

        # ==========================================
        # ERROR POPUP
        # ==========================================

        if self.is_visible(
                ProfileSettingsLocators
                        .ERROR_POPUP,
                timeout=5
        ):
            self.logger.info(
                "Error popup displayed"
            )

            self.click(
                ProfileSettingsLocators
                .CANCEL_BUTTON
            )

            self.logger.info(
                "Clicked Cancel"
            )

            return

        self.logger.info(
            "Internet resumed successfully"
        )

        self.return_to_home_page_safely()
