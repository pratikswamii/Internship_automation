from pages.parental_control.parental_control_page import (
    ParentalControlPage
)

from appium.webdriver.common.appiumby import (
    AppiumBy
)

from locators.parental_control.parental_control_locators import (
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

        print(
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

            print(
                "Direct Add Member flow detected"
            )

            return

        # ==========================================
        # FLOW 2:
        # EXISTING MEMBERS DASHBOARD
        # ==========================================

        print(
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

        print(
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

            print(
                "Opened DOB calendar"
            )

        except Exception as e:

            print(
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

        print(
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

        print(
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

        print(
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

        print(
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

        print(
            "Clicked Save Member"
        )

        # ==========================================
        # WAIT FOR ASSIGN DEVICE SCREEN
        # ==========================================

        if self.is_visible(
                ParentalControlLocators
                .CONFIRM_ASSIGN_DEVICE_BUTTON,
                timeout=15
        ):

            print(
                "Assign Devices screen opened"
            )

            return

        print(
            "Waiting for Assign Devices screen"
        )

        self.sleep(3)

    # =====================================================
    # ASSIGN DEVICES
    # =====================================================

    def assign_devices(
            self,
            devices=None
    ):

        self.sleep(3)

        # ==========================================
        # NO DEVICE PROVIDED
        # ==========================================

        if not devices:

            print(
                "No devices provided"
            )

            self.click(
                ParentalControlLocators
                .SKIP_AND_SAVE_BUTTON
            )

            print(
                "Clicked Skip and Save"
            )

            return

        # ==========================================
        # FETCH DEVICE TEXTS
        # ==========================================

        device_elements = self.driver.find_elements(
            AppiumBy.XPATH,
            '//android.widget.TextView'
        )

        available_devices = []

        for element in device_elements:

            try:

                text = (
                    element.text.strip()
                )

                if (
                        text
                        and text.lower()
                        not in [
                            "assign devices",
                            "all",
                            "unassigned"
                        ]
                        and "here’s a list"
                        not in text.lower()
                ):

                    available_devices.append(
                        text
                    )

            except:
                pass

        # ==========================================
        # REMOVE DUPLICATES
        # ==========================================

        available_devices = list(
            dict.fromkeys(
                available_devices
            )
        )

        print(
            f"Available devices: "
            f"{available_devices}"
        )

        # ==========================================
        # FETCH CHECKBOXES
        # ==========================================

        checkboxes = self.driver.find_elements(
            AppiumBy.CLASS_NAME,
            "android.widget.CheckBox"
        )

        # ==========================================
        # SELECT REQUIRED DEVICES
        # ==========================================

        for required_device in devices:

            found = False

            for index, device_name in enumerate(
                    available_devices
            ):

                if (
                        required_device.lower()
                        in device_name.lower()
                ):

                    print(
                        f"Selecting device: "
                        f"{device_name}"
                    )

                    try:

                        checkboxes[index].click()

                        found = True

                        self.sleep(1)

                        break

                    except Exception as e:

                        print(
                            f"Checkbox selection failed: "
                            f"{e}"
                        )

            if not found:

                print(
                    f"Device not found: "
                    f"{required_device}"
                )

        # ==========================================
        # CLICK CONFIRM
        # ==========================================

        self.click(
            ParentalControlLocators
            .CONFIRM_ASSIGN_DEVICE_BUTTON
        )

        print(
            "Clicked Confirm"
        )

    # =====================================================
    # COMPLETE MEMBER CREATION
    # =====================================================

    def complete_member_creation(
            self,
            is_last_member=True
    ):

        self.sleep(3)

        if is_last_member:

            self.click(
                ParentalControlLocators
                .DONE_BUTTON
            )

            print(
                "Clicked Done"
            )

        else:

            self.click(
                ParentalControlLocators
                .ADD_MORE_MEMBER_BUTTON
            )

            print(
                "Clicked Add More Members"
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

            print(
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

        self.save_member()

        # ==========================================
        # ASSIGN DEVICES
        # ==========================================

        self.assign_devices(
            devices
        )

        # ==========================================
        # COMPLETE FLOW
        # ==========================================

        self.complete_member_creation(
            is_last_member
        )

        print(
            f"Member created successfully: "
            f"{member_name}"
        )