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
from utils import logger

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

        self.logger.info(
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

        self.logger.info(
            "Block internet schedule "
            "flow completed successfully"
        )

    # ==========================================================
    # OPEN BLOCK INTERNET
    # ==========================================================

    def open_block_internet(self):

        self.logger.info(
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

        self.logger.info(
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

        self.logger.info(
            f"Entering schedule name: "
            f"{schedule_name}"
        )

        self.clear(
            BlockInternetLocators
            .SCHEDULE_NAME_INPUT
        )


        self.enter_text(
            BlockInternetLocators
            .SCHEDULE_NAME_INPUT,
            schedule_name
        )
        # ==========================================
        # HIDE KEYBOARD
        # ==========================================

        try:

            self.driver.hide_keyboard()

        except:

            pass

        self.sleep(2)



    # ==========================================================
    # SELECT DURATION
    # ==========================================================

    def select_duration(
            self,
            duration_type
    ):

        self.logger.info(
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

        self.logger.info(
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

        self.logger.info(
            "Default start time confirmed"
        )

        self.sleep(2)

    # ==========================================================
    # END TIME
    # ==========================================================

    def set_end_time(
            self
    ):

        self.logger.info(
            "Opening end time picker"
        )

        self.sleep(2)

        self.click(
            BlockInternetLocators
            .CONFIRM_BUTTON
        )

        self.logger.info(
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

        self.logger.info(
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

        self.logger.info(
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



    def disable_all_days_if_enabled(self):

        self.safe_toggle(
            BlockInternetLocators.ALL_DAYS_TOGGLE,
            False
        )

        self.sleep(1)

    # ==========================================================
    # SELECT SPECIFIC DAYS
    # ==========================================================

    def select_specific_days(
            self,
            days
    ):

        if not days:
            raise Exception(
                "Days list cannot be empty"
            )

        locator_map = {

            "SUNDAY":
                (
                    AppiumBy.XPATH,
                    "(//android.widget.TextView[@text='S'])[1]"
                ),

            "MONDAY":
                (
                    AppiumBy.XPATH,
                    "//android.widget.TextView[@text='M']"
                ),

            "TUESDAY":
                (
                    AppiumBy.XPATH,
                    "(//android.widget.TextView[@text='T'])[1]"
                ),

            "WEDNESDAY":
                (
                    AppiumBy.XPATH,
                    "//android.widget.TextView[@text='W']"
                ),

            "THURSDAY":
                (
                    AppiumBy.XPATH,
                    "(//android.widget.TextView[@text='T'])[2]"
                ),

            "FRIDAY":
                (
                    AppiumBy.XPATH,
                    "//android.widget.TextView[@text='F']"
                ),

            "SATURDAY":
                (
                    AppiumBy.XPATH,
                    "(//android.widget.TextView[@text='S'])[2]"
                )
        }

        for day in days:

            day = day.upper()

            locator = locator_map.get(day)

            if not locator:
                raise Exception(
                    f"Invalid day: {day}"
                )

            self.click(locator)

            self.logger.info(
                f"Selected day: {day}"
            )

            self.sleep(1)

    # ==========================================================
    # SAVE SCHEDULE
    # ==========================================================

    def save_schedule(self):

        self.logger.info(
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

        self.logger.info(
            "Waiting for success message"
        )

        try:

            self.wait_for_element(
                BlockInternetLocators
                .SUCCESS_MESSAGE,
                timeout=10
            )

            self.logger.info(
                "Success message displayed"
            )

        except Exception:

            self.logger.info(
                "Success message not displayed"
            )

    # ==========================================================
    # VERIFY SCHEDULE
    # ==========================================================

    def verify_schedule_created(
            self,
            schedule_name
    ):

        self.logger.info(
            f"Verifying schedule: "
            f"{schedule_name}"
        )

        locator = (
            AppiumBy.XPATH,
            f'//android.widget.TextView'
            f'[@text="{schedule_name}"]'
        )

        if self.is_visible(locator):

            self.logger.info(
                f"Schedule verified: "
                f"{schedule_name}"
            )

        else:

            raise Exception(
                f"Schedule verification failed: "
                f"{schedule_name}"
            )

    # edit and delete

    def open_schedule_actions(
            self,
            schedule_name
    ):

        self.logger.info(
            f"Opening actions for schedule: {schedule_name}"
        )

        self.click(
            BlockInternetLocators.MORE_ICON
        )

        self.sleep(2)

    def edit_schedule_name(
            self,
            member_name,
            schedule_name,
            new_name
    ):

        self.ensure_on_home_page()

        self.open_parental_control_page()

        self.open_member(member_name)

        self.open_block_internet()

        self.open_schedule_actions(
            schedule_name
        )

        self.click(
            BlockInternetLocators.EDIT_OPTION
        )

        self.replace_text(
            BlockInternetLocators
            .EDIT_SCHEDULE_NAME_INPUT,
            new_name
        )
        # ==========================================
        # HIDE KEYBOARD
        # ==========================================

        try:

            self.driver.hide_keyboard()

        except:

            pass

        self.sleep(2)

        self.click(
            BlockInternetLocators
            .EDIT_SCHEDULE_SAVE_BUTTON
        )

        self.logger.info(
            f"Schedule renamed to: {new_name}"
        )

        self.return_to_home_page_safely()

    def edit_schedule_duration(
            self,
            member_name,
            schedule_name,
            duration_type,
            days=None
    ):

        self.ensure_on_home_page()

        self.open_parental_control_page()

        self.open_member(member_name)

        self.open_block_internet()

        self.open_schedule_actions(
            schedule_name
        )

        self.click(
            BlockInternetLocators.EDIT_OPTION
        )

        duration = duration_type.lower()

        if duration == "custom":

            self.click(
                BlockInternetLocators.CUSTOM_DURATION_EDIT
            )

            self.sleep(2)

            if days:

                self.disable_all_days_if_enabled()

                self.select_specific_days(days)

            else:

                self.enable_alldays()

        elif duration == "sleep":

            self.click(
                BlockInternetLocators.SLEEP_TIME_DURATION_EDIT
            )

        elif duration == "study":

            self.click(
                BlockInternetLocators.STUDY_TIME_DURATION_EDIT
            )

        else:

            raise Exception(
                f"Invalid duration type: {duration_type}"
            )

        self.sleep(2)

        self.click(
            BlockInternetLocators.EDIT_SCHEDULE_SAVE_BUTTON
        )

        self.logger.info(
            f"Duration updated to {duration_type}"
        )

        self.return_to_home_page_safely()



    def delete_schedule(
            self,
            member_name,
            schedule_name
    ):

        self.ensure_on_home_page()

        self.open_parental_control_page()

        self.open_member(member_name)

        self.open_block_internet()

        self.open_schedule_actions(
            schedule_name
        )

        self.click(
            BlockInternetLocators.DELETE_OPTION
        )

        self.wait_for_element(
            BlockInternetLocators
            .DELETE_POPUP_TITLE
        )

        self.click(
            BlockInternetLocators
            .DELETE_CONFIRM_BUTTON
        )

        self.logger.info(
            f"Deleted schedule: "
            f"{schedule_name}"
        )

        self.return_to_home_page_safely()

