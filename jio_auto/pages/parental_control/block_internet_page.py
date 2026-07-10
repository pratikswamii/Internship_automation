import time

from appium.webdriver.common.appiumby import (
    AppiumBy
)

from locators.parental_control.block_internet_locators import (
    BlockInternetLocators,
)

from pages.parental_control.member_management_page import (
    MemberManagementPage
)

from utils.smart_scroll import (
    SmartScroll
)

from utils.dynamic_locator_builder import (
    DynamicLocatorBuilder
)


class BlockInternetPage(
    MemberManagementPage
):

    # ==========================================================
    # COMPLETE BLOCK INTERNET FLOW
    # ==========================================================

    def create_block_internet_schedule(
            self,
            member_name,
            schedule_name,
            duration_type="custom",
            all_days=True,
            days=None,
    ):

        print(
            f"Starting block internet "
            f"schedule flow for: "
            f"{member_name}"
        )

        # ==========================================
        # STEP 1
        # OPEN PARENTAL CONTROL
        # ==========================================

        self.open_parental_control_page()

        # ==========================================
        # STEP 2
        # OPEN MEMBER
        # ==========================================

        self.open_member(
            member_name
        )

        # ==========================================
        # STEP 3
        # OPEN BLOCK INTERNET
        # ==========================================

        self.open_block_internet()

        # ==========================================
        # STEP 4
        # OPEN ADD SCHEDULE
        # ==========================================

        self.open_add_schedule()

        # ==========================================
        # STEP 5
        # ENTER SCHEDULE NAME
        # ==========================================

        self.enter_schedule_name(
            schedule_name
        )

        # ==========================================
        # STEP 6
        # SELECT DURATION
        # ==========================================

        self.select_duration(
            duration_type
        )

        # ==========================================
        # STEP 7
        # START TIME
        # ==========================================

        self.set_start_time(

        )

        # ==========================================
        # STEP 8
        # END TIME
        # ==========================================

        self.set_end_time(

        )

        # ==========================================
        # STEP 9
        # DAYS
        # ==========================================

        self.handle_days(
            all_days,
            days
        )

        # ==========================================
        # STEP 10
        # SAVE
        # ==========================================

        self.save_schedule()

        # ==========================================
        # STEP 11
        # VERIFY
        # ==========================================

        self.verify_schedule_created(
            schedule_name
        )

        # ==========================================
        # STEP 12
        # RETURN HOME
        # ==========================================

        self.return_to_home_page_safely()

        print(
            "Block internet schedule "
            "flow completed successfully"
        )

    # ==========================================================
    # OPEN BLOCK INTERNET
    # ==========================================================

    def open_block_internet(self):

        print(
            "Opening Block Internet"
        )

        self.click(
            BlockInternetLocators
            .BLOCK_INTERNET
        )

        self.sleep(2)

    # ==========================================================
    # OPEN ADD SCHEDULE
    # ==========================================================

    def open_add_schedule(self):

        print(
            "Opening Add Schedule"
        )

        self.click(
            BlockInternetLocators
            .ADD_SCHEDULE
        )

        self.sleep(2)

    # ==========================================================
    # ENTER SCHEDULE NAME
    # ==========================================================

    def enter_schedule_name(
            self,
            schedule_name
    ):

        print(
            f"Entering schedule name: "
            f"{schedule_name}"
        )

        self.enter_text(
            BlockInternetLocators
            .SCHEDULE_NAME_INPUT,
            schedule_name
        )

        self.sleep(2)

    # ==========================================================
    # SELECT DURATION
    # ==========================================================

    def select_duration(
            self,
            duration_type
    ):

        print(
            f"Selecting duration type: "
            f"{duration_type}"
        )

        duration_map = {

            "custom":
                BlockInternetLocators
                .CUSTOM_DURATION,

            "sleep_time":
                BlockInternetLocators
                .SLEEP_TIME_DURATION,

            "study_time":
                BlockInternetLocators
                .STUDY_TIME_DURATION,
        }

        locator = (
            duration_map.get(
                duration_type.lower()
            )
        )

        if not locator:

            raise Exception(
                f"Invalid duration type: "
                f"{duration_type}"
            )

        self.click(locator)

        self.sleep(2)

    # ==========================================================
    # START TIME
    # ==========================================================

    def set_start_time(
            self
    ):

        print(
            "Opening start time picker"
        )

        self.click(
            BlockInternetLocators
            .START_TIME
        )

        self.sleep(2)

        self.click(
            BlockInternetLocators
            .NEXT_BUTTON
        )

        print(
            "Default start time confirmed"
        )

        self.sleep(2)

    # ==========================================================
    # END TIME
    # ==========================================================

    def set_end_time(
            self
    ):

        print(
            "Opening end time picker"
        )

        self.sleep(2)

        self.click(
            BlockInternetLocators
            .CONFIRM_BUTTON
        )

        print(
            "Default end time confirmed"
        )

        self.sleep(2)

    # ==========================================================
    # TIME PICKER
    # ==========================================================

    def select_time_from_picker(
            self,
            time_value
    ):

        print(
            f"Selecting time: "
            f"{time_value}"
        )

        hour, minute_ampm = (
            time_value.split(":")
        )

        minute, ampm = (
            minute_ampm.split(" ")
        )

        self.select_picker_value(
            hour.strip()
        )

        self.select_picker_value(
            minute.strip()
        )

        self.select_picker_value(
            ampm.strip()
        )

    # ==========================================================
    # PICKER VALUE
    # ==========================================================

    def select_picker_value(
            self,
            value
    ):

        picker_locator = (
            AppiumBy.XPATH,
            f'//*[@text="{value}"]'
        )

        picker = (
            SmartScroll
            .scroll_until_visible(
                self,
                picker_locator
            )
        )

        if not picker:

            raise Exception(
                f"Picker value not found: "
                f"{value}"
            )

        picker.click()

        self.sleep(1)

    # ==========================================================
    # DAYS HANDLING
    # ==========================================================

    def handle_days(
            self,
            all_days=True,
            days=None
    ):

        print(
            "Handling days selection"
        )

        if all_days:

            self.enable_all_days()

        else:

            self.select_specific_days(
                days
            )

    # ==========================================================
    # ENABLE ALL DAYS
    # ==========================================================

    def enable_all_days(self):

        print(
            "Enabling all days"
        )

        self.click(
            BlockInternetLocators
            .ALL_DAYS_TOGGLE
        )

        self.sleep(2)

    # ==========================================================
    # SELECT SPECIFIC DAYS
    # ==========================================================

    def select_specific_days(
            self,
            days
    ):

        print(
            f"Selecting days: "
            f"{days}"
        )

        if not days:

            raise Exception(
                "Days list cannot be empty"
            )

        day_elements = (
            self.driver.find_elements(
                AppiumBy.XPATH,
                '//android.widget.TextView'
            )
        )

        available_days = {}

        for element in day_elements:

            try:

                text = (
                    element.text.strip()
                )

                if text in [
                    "S",
                    "M",
                    "T",
                    "W",
                    "F"
                ]:

                    if text not in available_days:

                        available_days[
                            text
                        ] = element

            except Exception:
                pass

        for day in days:

            if day in available_days:

                available_days[
                    day
                ].click()

                print(
                    f"Selected day: "
                    f"{day}"
                )

                self.sleep(1)

            else:

                print(
                    f"Day not found: "
                    f"{day}"
                )

    # ==========================================================
    # SAVE SCHEDULE
    # ==========================================================

    def save_schedule(self):

        print(
            "Saving schedule"
        )

        self.click(
            BlockInternetLocators
            .SAVE_BUTTON
        )

        self.wait_for_success_message()

    # ==========================================================
    # WAIT FOR SUCCESS
    # ==========================================================

    def wait_for_success_message(self):

        print(
            "Waiting for success message"
        )

        try:

            self.wait_for_element(
                BlockInternetLocators
                .SUCCESS_MESSAGE,
                timeout=10
            )

            print(
                "Success message displayed"
            )

        except Exception:

            print(
                "Success message not displayed"
            )

    # ==========================================================
    # VERIFY SCHEDULE
    # ==========================================================

    def verify_schedule_created(
            self,
            schedule_name
    ):

        print(
            f"Verifying schedule: "
            f"{schedule_name}"
        )

        locator = (
            AppiumBy.XPATH,
            f'//android.widget.TextView'
            f'[@text="{schedule_name}"]'
        )

        if self.is_visible(locator):

            print(
                f"Schedule verified: "
                f"{schedule_name}"
            )

        else:

            raise Exception(
                f"Schedule verification failed: "
                f"{schedule_name}"
            )