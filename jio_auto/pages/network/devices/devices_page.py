from pages.network.network_home_page import (
    NetworkHomePage
)
from appium.webdriver.common.appiumby import AppiumBy

from locators.network.devices.devices_locators import DevicesLocators


class DevicesPage(NetworkHomePage):

    # =====================================================
    # OPEN DEVICES PAGE
    # =====================================================

    def open_devices_page(self):

        self.open_network_tab()

        self.sleep(3)

        try:

            self.click(
                DevicesLocators
                .DEVICES_TILE
            )

        except:

            print(
                "Devices tile not visible, scrolling..."
            )

            self.driver.execute_script(
                "mobile: swipeGesture",
                {
                    "left": 300,
                    "top": 1200,
                    "width": 400,
                    "height": 600,
                    "direction": "up",
                    "percent": 0.5
                }
            )

            self.sleep(2)

            self.click(
                DevicesLocators
                .DEVICES_TILE
            )

        self.sleep(3)

        print(
            "Opened Devices page"
        )

    # =====================================================
    # PRINT DEVICES
    # =====================================================

    def print_devices(
            self,
            tab_locator,
            tab_name
    ):

        self.click(
            tab_locator
        )

        self.sleep(3)

        devices = self.find_elements(
            DevicesLocators
            .DEVICE_NAMES
        )

        ignore_keywords = [

            "online",
            "offline",
            "all",
            "connected devices",
            "all devices",
            "jio router",
            "select any device",
            "device",
            "internet",
            "access",
            "1w",
            "2w",
            "3w",
            "4w"
        ]

        filtered_devices = []

        for device in devices:

            text = device.text.strip()

            if not text:
                continue

            lower_text = text.lower()

            # =====================================
            # SKIP STATIC TEXTS
            # =====================================

            if any(
                    keyword in lower_text
                    for keyword in ignore_keywords
            ):
                continue



            if text in filtered_devices:
                continue

            filtered_devices.append(
                text
            )


        devices_output = ", ".join(
            filtered_devices
        )

        print(
            f"{tab_name} Devices: "
            f"{devices_output}"
        )


    # =====================================================
    # GET DEVICE LOCATOR
    # =====================================================

    def get_device_locator(
            self,
            device_name
    ):

        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().text("{device_name}")'
        )

    # =====================================================
    # SELECT DEVICE
    # =====================================================

    def select_device(
            self,
            device_name
    ):

        device_locator = (
            self.get_device_locator(
                device_name
            )
        )

        elements = self.driver.find_elements(
            *device_locator
        )

        # ==========================================
        # DEVICE NOT FOUND
        # ==========================================

        if not elements:
            print(
                f"Device not found in Online tab: "
                f"{device_name}"
            )

            return False

        # ==========================================
        # DEVICE FOUND
        # ==========================================

        elements[0].click()

        self.sleep(3)

        print(
            f"Selected device: "
            f"{device_name}"
        )

        return True


    # =====================================================
    # EDIT DEVICE NAME
    # =====================================================

    def edit_device_name(
            self,
            new_device_name
    ):

        self.click(
            DevicesLocators
            .EDIT_DEVICE_NAME_BUTTON
        )

        self.sleep(2)

        input_field = self.wait_for_element(
            DevicesLocators
            .DEVICE_NAME_INPUT
        )

        input_field.clear()

        input_field.send_keys(
            new_device_name
        )

        self.sleep(2)

        self.click(
            DevicesLocators
            .SAVE_BUTTON
        )

        print(
            f"Device name updated to: "
            f"{new_device_name}"
        )

        self.sleep(12)

    # =====================================================
    # BLOCK INTERNET
    # =====================================================

    def block_internet(self):

        self.click(
            DevicesLocators
            .BLOCK_INTERNET_TOGGLE
        )

        self.sleep(3)

        # ==========================================
        # CHECK ERROR POPUP
        # ==========================================

        error_popup = self.driver.find_elements(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().text("Error !")'
        )

        # ==========================================
        # IF ERROR POPUP EXISTS
        # ==========================================

        if error_popup:
            print(
                "Error popup appeared while "
                "blocking internet"
            )

            self.click(
                DevicesLocators
                .CANCEL_BUTTON
            )

            self.sleep(2)

            return False

        # ==========================================
        # SUCCESS
        # ==========================================

        print(
            "Internet blocked successfully"
        )

        return True

    # =====================================================
    # UNASSIGN DEVICE
    # =====================================================

    def unassign_device(
            self,
            device_name
    ):

        # ==========================================
        # CHECK IF DEVICE IS NOT ASSIGNED
        # ==========================================

        assign_buttons = self.driver.find_elements(
            AppiumBy.ACCESSIBILITY_ID,
            "AssignToMember"
        )

        # ==========================================
        # DEVICE NOT ASSIGNED
        # ==========================================

        if assign_buttons:
            print(
                f"Device already unassigned: "
                f"{device_name}"
            )

            return False

        # ==========================================
        # CHECK UNASSIGN BUTTON
        # ==========================================

        unassign_buttons = self.driver.find_elements(
            AppiumBy.ACCESSIBILITY_ID,
            "UnAssignDevice"
        )

        if not unassign_buttons:
            print(
                "Unassign button not found"
            )

            return False

        # ==========================================
        # CLICK UNASSIGN
        # ==========================================

        unassign_buttons[0].click()

        self.sleep(2)

        self.click(
            DevicesLocators
            .CONTINUE_BUTTON
        )

        self.sleep(3)

        print(
            f"Device unassigned: "
            f"{device_name}"
        )

        return True

    # =====================================================
    # RETURN NETWORK PAGE
    # =====================================================

    def return_to_network_page(self):

        self.driver.back()

        self.sleep(3)

        print(
            "Returned to Network page"
        )

    # =====================================================
    # RETURN HOME PAGE
    # =====================================================

    def return_to_home_page(self):

        self.click(
            DevicesLocators
            .HOME_TAB
        )

        self.sleep(3)

        print(
            "Returned to Home page"
        )

    # =====================================================
    # COMPLETE ASSIGN FLOW
    # =====================================================

    def perform_devices_flow(
            self,
            device_name,
            new_device_name
    ):

        # ==========================================
        # OPEN DEVICES PAGE
        # ==========================================

        self.open_devices_page()

        # ==========================================
        # PRINT ONLINE DEVICES
        # ==========================================

        self.print_devices(
            DevicesLocators.ONLINE_TAB,
            "Online"
        )

        # ==========================================
        # PRINT OFFLINE DEVICES
        # ==========================================

        self.print_devices(
            DevicesLocators.OFFLINE_TAB,
            "Offline"
        )

        # ==========================================
        # PRINT ALL DEVICES
        # ==========================================

        self.print_devices(
            DevicesLocators.ALL_TAB,
            "All"
        )

        # ==========================================
        # BACK TO ONLINE TAB
        # ==========================================

        self.click(
            DevicesLocators
            .ONLINE_TAB
        )

        self.sleep(2)

        # ==========================================
        # SELECT DEVICE
        # ==========================================

        device_found = self.select_device(
            device_name
        )

        # ==========================================
        # DEVICE NOT FOUND
        # ==========================================

        if not device_found:
            print(
                f"Device not found in "
                f"Online tab: {device_name}"
            )

            self.return_to_network_page()

            self.return_to_home_page()

            print(
                "Skipped device actions"
            )

            return

        # ==========================================
        # EDIT DEVICE NAME
        # ==========================================

        self.edit_device_name(
            new_device_name
        )

        internet_blocked = (
            self.block_internet()
        )

        # ==========================================
        # ERROR POPUP CAME
        # ==========================================

        if not internet_blocked:
            self.return_to_network_page()

            self.return_to_home_page()

            print(
                "Stopped flow due to "
                "block internet error"
            )

            return

        # ==========================================
        # CONTINUE FLOW
        # ==========================================

        self.assign_member()

        # ==========================================
        # RETURN BACK
        # ==========================================

        self.driver.back()

        self.sleep(2)

        self.return_to_network_page()

        self.return_to_home_page()

        print(
            "Devices flow completed"
        )

    # =====================================================
    # COMPLETE UNASSIGN FLOW
    # =====================================================

    def perform_unassign_flow(
            self,
            device_name
    ):

        # ==========================================
        # OPEN DEVICES PAGE
        # ==========================================

        self.open_devices_page()

        # ==========================================
        # PRINT ONLINE DEVICES
        # ==========================================

        self.print_devices(
            DevicesLocators.ONLINE_TAB,
            "Online"
        )

        # ==========================================
        # PRINT OFFLINE DEVICES
        # ==========================================

        self.print_devices(
            DevicesLocators.OFFLINE_TAB,
            "Offline"
        )

        # ==========================================
        # PRINT ALL DEVICES
        # ==========================================

        self.print_devices(
            DevicesLocators.ALL_TAB,
            "All"
        )

        # ==========================================
        # BACK TO ONLINE TAB
        # ==========================================

        self.click(
            DevicesLocators
            .ONLINE_TAB
        )

        self.sleep(2)

        # ==========================================
        # SELECT DEVICE
        # ==========================================

        device_found = self.select_device(
            device_name
        )

        # ==========================================
        # DEVICE NOT FOUND
        # ==========================================

        if not device_found:
            print(
                f"Device not found in "
                f"Online tab: {device_name}"
            )

            self.return_to_network_page()

            self.return_to_home_page()

            print(
                "Skipped unassign flow"
            )

            return

        # ==========================================
        # UNASSIGN DEVICE
        # ==========================================

        unassigned = self.unassign_device(
            device_name
        )

        # ==========================================
        # RETURN BACK
        # ==========================================

        if not unassigned:
            self.driver.back()

            self.sleep(2)

            self.return_to_network_page()

            self.return_to_home_page()

            print(
                "Returned to home page"
            )

            return

        # ==========================================
        # RETURN BACK
        # ==========================================

        self.driver.back()

        self.sleep(2)

        self.return_to_network_page()

        self.return_to_home_page()