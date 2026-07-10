from pages.parental_control.parental_control_page import (
    ParentalControlPage
)

from appium.webdriver.common.appiumby import (
    AppiumBy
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


class CreateMemberPage(
    ParentalControlPage
):

    # =====================================================
    # CHECK MEMBER EXISTS
    # =====================================================

    def is_member_present(
            self,
            member_name
    ):

        locator = (
            DynamicLocatorBuilder
            .get_member_locator(
                member_name
            )
        )

        elements = self.driver.find_elements(
            *locator
        )

        return len(elements) > 0

    # =====================================================
    # CLICK ADD MEMBER
    # =====================================================

    def click_add_member(self):

        self.click(
            ParentalControlLocators
            .ADD_MEMBER_BUTTON
        )

        self.sleep(3)

        self.logger.info(
            "Opened Add Member page"
        )

    # =====================================================
    # HANDLE MEMBER ENTRY FLOW
    # =====================================================

    def handle_member_creation_entry(self):

        # ==========================================
        # FLOW 1:
        # DIRECT MEMBER CREATION PAGE
        # ==========================================

        if self.is_visible(
                ParentalControlLocators
                .MEMBER_NAME_INPUT,
                timeout=5
        ):

            self.logger.info(
                "Direct Add Member flow detected"
            )

            return

        # ==========================================
        # FLOW 2:
        # EXISTING MEMBERS DASHBOARD
        # ==========================================

        self.logger.info(
            "Existing Members dashboard detected"
        )

        self.click_add_member()

    # =====================================================
    # ENTER MEMBER DETAILS
    # =====================================================

    def enter_member_details(
            self,
            member_name,
            dob
    ):

        # ==========================================
        # ENTER MEMBER NAME
        # ==========================================

        self.enter_text(
            ParentalControlLocators
            .MEMBER_NAME_INPUT,
            member_name
        )

        self.logger.info(
            f"Entered member name: "
            f"{member_name}"
        )

        self.sleep(2)

        # ==========================================
        # OPEN DOB
        # ==========================================

        try:

            dob_container = self.wait_for_element(
                ParentalControlLocators
                .DOB_CONTAINER
            )

            dob_container.click()

            self.sleep(2)

            self.logger.info(
                "Opened DOB calendar"
            )

        except Exception as e:

            self.logger.info(
                f"Unable to open DOB calendar: "
                f"{e}"
            )

        # ==========================================
        # CLICK CONFIRM
        # ==========================================

        self.click(
            ParentalControlLocators
            .CONFIRM_DOB_BUTTON
        )

        self.sleep(2)

        self.logger.info(
            f"DOB selected successfully: "
            f"{dob}"
        )

        # ==========================================
        # HIDE KEYBOARD
        # ==========================================

        try:

            self.driver.hide_keyboard()

        except:

            pass

        self.sleep(2)

    # =====================================================
    # SELECT PROFILE TYPE
    # =====================================================

    def select_profile_type(
            self,
            profile_type
    ):

        self.click(
            ParentalControlLocators
            .CHANGE_ACCESS_PROFILE_BUTTON
        )

        self.sleep(2)

        self.logger.info(
            "Opened Change Access Profile"
        )

        profile_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            profile_type
        )

        profile_elements = self.driver.find_elements(
            *profile_locator
        )

        if not profile_elements:

            raise Exception(
                f"Profile type not found: "
                f"{profile_type}"
            )

        profile_elements[0].click()

        self.sleep(2)

        self.logger.info(
            f"Selected profile type: "
            f"{profile_type}"
        )

    # =====================================================
    # SELECT AVATAR
    # =====================================================

    def select_avatar(
            self,
            avatar_type,
            profile_type
    ):

        profile_map = {
            "Kid": "kid",
            "Teen": "teen",
            "Adult": "adult"
        }

        gender_map = {
            "Male": "MAN",
            "Female": "WOMAN"
        }

        profile_key = profile_map.get(
            profile_type,
            "kid"
        )

        gender_key = gender_map.get(
            avatar_type
        )

        avatar_id = (
            f"PROFILE_{gender_key}"
            f"{profile_key}"
        )

        avatar_locator = (
            AppiumBy.ACCESSIBILITY_ID,
            avatar_id
        )

        avatars = self.driver.find_elements(
            *avatar_locator
        )

        if not avatars:

            raise Exception(
                f"Avatar not found: "
                f"{avatar_type}"
            )

        avatars[0].click()

        self.sleep(2)

        self.logger.info(
            f"Selected avatar: "
            f"{avatar_id}"
        )

    # =====================================================
    # SAVE MEMBER
    # =====================================================

    def save_member(self):

        self.click(
            ParentalControlLocators
            .SAVE_BUTTON
        )

        self.logger.info(
            "Clicked Save Member"
        )

        if self.handle_duplicate_username_popup():
            return False

        self.logger.info(
            "Member save successful"
        )

        return True

    def handle_duplicate_username_popup(self):

        if self.is_visible(
                ParentalControlLocators
                        .UNABLE_TO_PROCEED_TITLE,
                timeout=5
        ):
            self.logger.warning(
                "Username already exists"
            )

            self.click(
                ParentalControlLocators
                .UNABLE_TO_PROCEED_OK_BUTTON
            )

            self.logger.info(
                "Clicked OK on duplicate username popup"
            )

            self.return_to_home_page_safely()

            return True

        return False

    # =====================================================
    # ASSIGN DEVICES
    # =====================================================
    def assign_devices(self):

        if self.is_visible(
                ParentalControlLocators
                        .SKIP_AND_SAVE_BUTTON,
                timeout=5
        ):
            self.logger.info(
                "Assign Devices screen detected"
            )

            self.click(
                ParentalControlLocators
                .SKIP_AND_SAVE_BUTTON
            )

            self.logger.info(
                "Clicked Skip and Save"
            )

            return True

        self.logger.info(
            "Assign Devices screen not displayed"
        )

        return False

    def assign_first_available_device(self):

        if not self.is_visible(
                ParentalControlLocators.SKIP_AND_SAVE_BUTTON,
                timeout=5
        ):
            return False

        device_elements = self.driver.find_elements(
            *ParentalControlLocators.DEVICE_NAME_TEXTS
        )

        available_devices = []

        ignore_texts = {
            "",
            "Assign Devices",
            "Confirm",
            "Skip and save"
        }

        for element in device_elements:

            text = element.text.strip()

            if text in ignore_texts:
                continue

            available_devices.append(text)

        available_devices = list(
            dict.fromkeys(available_devices)
        )

        self.logger.info(
            f"Available Devices: {available_devices}"
        )

        assert len(available_devices) > 0, (
            "No devices available for assignment"
        )

        selected_device = available_devices[0]

        self.logger.info(
            f"Selected Device: {selected_device}"
        )

        checkboxes = self.driver.find_elements(
            *ParentalControlLocators.DEVICE_CHECKBOX
        )

        assert len(checkboxes) > 0, (
            "No device checkboxes found"
        )

        checkboxes[0].click()

        self.click(
            ParentalControlLocators
            .CONFIRM_ASSIGN_DEVICE_BUTTON
        )
        self.complete_member_creation(
            is_last_member=True
        )
        if self.is_visible(
                ParentalControlLocators.DONE_BUTTON,
                timeout=5
        ):
            self.click(
                ParentalControlLocators.DONE_BUTTON
            )

        self.logger.info(
            f"Assigned Device: {selected_device}"
        )

        return selected_device



    # =====================================================
    # COMPLETE MEMBER CREATION
    # =====================================================

    def complete_member_creation(
            self,
            is_last_member=True
    ):

        if self.is_visible(
                ParentalControlLocators
                        .ADD_MORE_MEMBER_BUTTON,
                timeout=5
        ):

            if is_last_member:

                if self.is_visible(
                        ParentalControlLocators
                                .DONE_BUTTON,
                        timeout=5
                ):
                    self.click(
                        ParentalControlLocators
                        .DONE_BUTTON
                    )

                    self.logger.info(
                        "Clicked Done"
                    )

            else:

                self.click(
                    ParentalControlLocators
                    .ADD_MORE_MEMBER_BUTTON
                )

                self.logger.info(
                    "Clicked Add More Members"
                )

            return

        self.logger.info(
            "No completion screen displayed"
        )

    # =====================================================
    # COMPLETE CREATE MEMBER FLOW
    # =====================================================

    def create_member(
            self,
            member_name,
            dob,
            profile_type,
            avatar_type,
            devices=None,
            is_last_member=True
    ):

        # ==========================================
        # MEMBER ALREADY EXISTS
        # ==========================================

        if self.is_member_present(
                member_name
        ):
            self.logger.info(
                f"Member already exists: "
                f"{member_name}"
            )

            return


        # ==========================================
        # HANDLE FLOW
        # ==========================================

        self.handle_member_creation_entry()

        # ==========================================
        # ENTER DETAILS
        # ==========================================

        self.enter_member_details(
            member_name,
            dob
        )

        # ==========================================
        # PROFILE TYPE
        # ==========================================

        self.select_profile_type(
            profile_type
        )

        # ==========================================
        # AVATAR
        # ==========================================

        self.select_avatar(
            avatar_type,
            profile_type
        )

        # ==========================================
        # SAVE
        # ==========================================

        save_successful = (
            self.save_member()
        )

        if not save_successful:
            self.logger.info(
                f"Skipping member creation. "
                f"Member already exists: "
                f"{member_name}"
            )

            return

        assign_screen_displayed = (
            self.assign_devices()
        )

        if assign_screen_displayed:

            self.complete_member_creation(
                is_last_member
            )

        else:

            self.logger.info(
                "First-member flow detected. "
                "App returned automatically."
            )

        self.logger.info(
            f"Member created successfully: "
            f"{member_name}"
        )


    # =====================================================
    # PREPARE FOR NEXT MEMBER
    # =====================================================

    def prepare_for_next_member(self):

        self.logger.info(
            "Preparing flow for next member"
        )

        self.return_to_home_page_safely()

        self.open_parental_control_page()

        self.logger.info(
            "Parental Control reopened"
        )


    # =====================================================
    # CREATE MULTIPLE MEMBERS
    # =====================================================

    def create_members(
            self,
            members
    ):

        total_members = len(
            members
        )

        self.logger.info(
            f"Creating {total_members} member(s)"
        )

        for index, member in enumerate(
                members
        ):

            self.logger.info(
                f"Creating member "
                f"{index + 1}/{total_members}"
            )

            # ----------------------------------
            # Member 2 onwards
            # ----------------------------------

            if index > 0:

                self.prepare_for_next_member()

            self.create_member(

                member_name=
                member["name"],

                dob=
                member["dob"],

                profile_type=
                member["profile"],

                avatar_type=
                member["avatar"],

                is_last_member=
                index == total_members - 1
            )

    def open_member(
            self,
            member_name
    ):

        locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().text("{member_name}")'
        )

        self.click(locator)

    def unassign_first_assigned_device(
            self,
            member_name
    ):

        self.open_member(member_name)

        self.click(
            ParentalControlLocators.FIRST_ASSIGNED_DEVICE_CARD
        )

        self.click(
            ParentalControlLocators.UNASSIGN_DEVICE_BUTTON
        )

        self.click(
            ParentalControlLocators.CONTINUE_BUTTON
        )

        self.logger.info(
            f"Successfully unassigned device from {member_name}"
        )

        # Return to Home Page

        self.return_to_home_page_safely()

