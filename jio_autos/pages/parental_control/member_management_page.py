from appium.webdriver.common.appiumby import (
    AppiumBy
)

from locators.parental_control.member_options_locators import MemberManagementLocators
from pages.parental_control.create_member_page import (
    CreateMemberPage
)



from utils.smart_scroll import (
    SmartScroll
)

from utils.dynamic_locator_builder import (
    DynamicLocatorBuilder
)


class MemberManagementPage(
    CreateMemberPage
):

    # =====================================================
    # FETCH ALL MEMBERS
    # =====================================================

    def fetch_all_members(self):

        visible_members = []

        text_views = self.driver.find_elements(
            AppiumBy.CLASS_NAME,
            "android.widget.TextView"
        )

        for element in text_views:

            try:

                text = (
                    element.text.strip()
                )

                if (
                        text
                        and len(text) > 1
                        and text.lower()
                        not in [
                            "devices:",
                            "add member",
                            "parental parental_control"
                        ]
                ):

                    visible_members.append(
                        text
                    )

            except Exception:
                pass

        # REMOVE DUPLICATES
        visible_members = list(
            dict.fromkeys(
                visible_members
            )
        )

        self.logger.info(
            f"Visible members: "
            f"{visible_members}"
        )

        return visible_members

    # =====================================================
    # OPEN MEMBER
    # =====================================================

    def open_member(
            self,
            member_name
    ):

        self.logger.info(
            f"Opening member: "
            f"{member_name}"
        )

        self.fetch_all_members()

        locator = (
            DynamicLocatorBuilder
            .get_text_locator(
                member_name
            )
        )

        member = (
            SmartScroll.scroll_until_visible(
                self,
                locator
            )
        )

        if not member:

            raise Exception(
                f"Member not found: "
                f"{member_name}"
            )

        member.click()

        self.sleep(3)

        self.validate_member_details_page()

        self.logger.info(
            f"Opened member: "
            f"{member_name}"
        )

    # =====================================================
    # VALIDATE MEMBER DETAILS PAGE
    # =====================================================

    def validate_member_details_page(self):

        self.wait_for_element(
            MemberManagementLocators
            .EDIT_MEMBER_BUTTON
        )

        self.logger.info(
            "Member details page opened"
        )

    # =====================================================
    # OPEN MEMBER OPTIONS
    # =====================================================

    def open_member_options(self):

        self.click(
            MemberManagementLocators
            .EDIT_MEMBER_BUTTON
        )

        self.wait_for_element(
            MemberManagementLocators
            .OPTIONS_TITLE
        )

        self.logger.info(
            "Member options opened"
        )

    # =====================================================
    # OPEN SPECIFIC OPTION
    # =====================================================

    def open_member_option(
            self,
            option_name
    ):

        self.open_member_options()

        option_locator = (
            DynamicLocatorBuilder
            .get_text_locator(
                option_name
            )
        )

        option = (
            SmartScroll.scroll_until_visible(
                self,
                option_locator
            )
        )

        if not option:

            raise Exception(
                f"Option not found: "
                f"{option_name}"
            )

        option.click()

        self.sleep(2)

        self.logger.info(
            f"Opened option: "
            f"{option_name}"
        )

    # =====================================================
    # RENAME MEMBER
    # =====================================================

    def rename_member(
            self,
            member_name,
            new_name
    ):

        self.open_member(
            member_name
        )

        self.open_member_option(
            "Rename"
        )

        self.wait_for_element(
            MemberManagementLocators
            .RENAME_INPUT_FIELD
        )

        self.clear(
            MemberManagementLocators
            .RENAME_INPUT_FIELD
        )

        self.enter_text(
            MemberManagementLocators
            .RENAME_INPUT_FIELD,
            new_name
        )

        self.click(
            MemberManagementLocators
            .SAVE_BUTTON
        )

        self.sleep(3)

        self.logger.info(
            f"Member renamed to: "
            f"{new_name}"
        )

    # =====================================================
    # CHANGE PROFILE TYPE
    # =====================================================

    def change_profile_type(
            self,
            member_name,
            target_profile
    ):

        self.open_member(
            member_name
        )

        self.open_member_option(
            "Change profile type"
        )

        # ==========================================
        # CONTINUE
        # ==========================================

        if self.is_visible(
                MemberManagementLocators
                .CONTINUE_BUTTON,
                timeout=5
        ):

            self.click(
                MemberManagementLocators
                .CONTINUE_BUTTON
            )

        # ==========================================
        # SELECT PROFILE
        # ==========================================

        profile_locator = (
            DynamicLocatorBuilder
            .get_text_locator(
                target_profile
            )
        )

        profile = (
            SmartScroll.scroll_until_visible(
                self,
                profile_locator
            )
        )

        if not profile:

            raise Exception(
                f"Profile not found: "
                f"{target_profile}"
            )

        profile.click()

        self.sleep(2)

        # ==========================================
        # CONFIRM
        # ==========================================

        if self.is_visible(
                MemberManagementLocators
                .CONFIRM_BUTTON,
                timeout=5
        ):

            self.click(
                MemberManagementLocators
                .CONFIRM_BUTTON
            )

        self.sleep(5)

        self.logger.info(
            f"Profile changed to: "
            f"{target_profile}"
        )

    # =====================================================
    # OPEN RESTRICTED CATEGORIES
    # =====================================================

    def open_restricted_categories(
            self,
            member_name
    ):

        self.open_member(
            member_name
        )

        self.open_member_option(
            "Restricted categories"
        )

        if self.is_visible(
                MemberManagementLocators
                .OK_BUTTON,
                timeout=5
        ):

            self.click(
                MemberManagementLocators
                .OK_BUTTON
            )

        self.logger.info(
            "Restricted categories handled"
        )

    # =====================================================
    # REMOVE MEMBER
    # =====================================================

    def remove_member(
            self,
            member_name
    ):

        self.open_member(
            member_name
        )

        self.open_member_option(
            "Remove member"
        )

        self.wait_for_element(
            MemberManagementLocators
            .REMOVE_CONFIRM_BUTTON
        )

        self.click(
            MemberManagementLocators
            .REMOVE_CONFIRM_BUTTON
        )

        self.sleep(5)

        self.logger.info(
            f"Removed member: "
            f"{member_name}"
        )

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
            "Profile settings opened"
        )