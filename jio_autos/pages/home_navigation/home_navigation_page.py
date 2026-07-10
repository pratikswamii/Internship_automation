import time
from selenium.webdriver.support import expected_conditions as EC

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.wait import WebDriverWait

from core.base_page import BasePage
from locators.homepage.home_navigation_locators import HomeNavigationLocators

from utils.logger import get_observability

class HomeNavigationPage(BasePage):

    def __init__(self, driver):
        super().__init__(driver)
        self.obs = get_observability()

    def discover_dashboard_modules(self):

        available = []
        unavailable = []

        self.obs.log_validation(
            "Fetching dashboard modules"
        )

        for module_name, locator in HomeNavigationLocators.MODULES.items():

            if self.is_visible(locator, timeout=3):

                available.append(module_name)

                self.obs.log_pass(
                    f"{module_name} available"
                )

            else:

                unavailable.append(module_name)

                self.obs.log_warning(
                    f"{module_name} unavailable"
                )

        summary = (
            f"Available Tabs:\n"
            + "\n".join([f"✓ {x}" for x in available])
            + "\n\nUnavailable Tabs:\n"
            + ("\n".join([f"✗ {x}" for x in unavailable]) if unavailable else "None")
        )

        self.obs.log_validation(summary)

        return available, unavailable

    def get_available_routers(self):

        elements = self.driver.find_elements(
            *HomeNavigationLocators.SWITCH_ACCOUNT_ROUTER_NAMES
        )

        return [
            element.text.strip()
            for element in elements
            if element.text.strip()
        ]

    def get_selected_router(self):

        routers = self.get_available_routers()

        radios = self.driver.find_elements(
            *HomeNavigationLocators.SWITCH_ACCOUNT_RADIOS
        )

        for router, radio in zip(routers, radios):

            if radio.get_attribute("checked") == "true":
                return router

        return None

    def get_next_router(self):

        routers = self.get_available_routers()

        current_router = self.get_selected_router()

        current_index = routers.index(current_router)

        next_index = (
                             current_index + 1
                     ) % len(routers)

        return routers[next_index]

    def select_router(self, router_name):

        locator = (
            AppiumBy.XPATH,
            f"//android.widget.TextView[@text='{router_name}']"
            f"/following-sibling::android.widget.RadioButton"
        )

        self.click(locator)

    def open_switch_account(self):
        self.ensure_on_home_page()
        self.obs.log_navigation(
            "Opening Switch Account"
        )

        self.click(
            HomeNavigationLocators.JIO_ROUTER
        )

    def close_switch_account_popup(self):

        self.click(
            HomeNavigationLocators.SWITCH_ACCOUNT_CLOSE
        )

    def wait_until_router_selected(
            self,
            expected_router,
            timeout=20,
            poll_frequency=2
    ):

        self.obs.log_action(
            f"Waiting for router switch: {expected_router}"
        )

        start_time = time.time()

        while time.time() - start_time < timeout:

            self.open_switch_account()

            current_router = self.get_selected_router()

            self.obs.log_validation(
                f"Current selected router: {current_router}"
            )

            if current_router == expected_router:
                self.obs.log_pass(
                    f"Router switched successfully: {current_router}"
                )

                self.close_switch_account_popup()

                return True

            self.close_switch_account_popup()

            time.sleep(poll_frequency)

        raise AssertionError(
            f"Router switch timeout.\n"
            f"Expected Router : {expected_router}\n"
            f"Timeout         : {timeout}s"
        )

    def switch_to_next_router(self):

        current_router = self.get_selected_router()

        target_router = self.get_next_router()

        self.obs.log_action(
            f"Switching router\n"
            f"FROM: {current_router}\n"
            f"TO: {target_router}"
        )

        self.select_router(target_router)

        self.wait_until_router_selected(
            target_router
        )

        return current_router, target_router


# add device(+ icon)

    def open_add_device(self):
        self.ensure_on_home_page()
        self.obs.log_navigation(
            "Opening Add Device"
        )

        self.click(
            HomeNavigationLocators.ADD_DEVICE_ICON
        )

    def close_add_device(self):

        self.click(
            HomeNavigationLocators.ADD_DEVICE_CLOSE
        )

    def get_add_device_options(self):

        elements = self.driver.find_elements(
            AppiumBy.XPATH,
            "//android.widget.TextView"
        )

        options = []

        for element in elements:

            text = element.text.strip()

            if not text:
                continue

            if text in [
                "Add Device"
            ]:
                continue

            options.append(text)

        return list(dict.fromkeys(options))

    def explore_add_device(self):

        self.open_add_device()

        self.wait_for_element(
            HomeNavigationLocators.ADD_DEVICE_TITLE
        )

        self.obs.log_pass(
            "Add Device popup displayed"
        )

        options = self.get_add_device_options()

        self.obs.log_validation(
            f"Available Device Types ({len(options)})"
        )

        for option in options:
            self.obs.log_pass(option)

        self.close_add_device()

        return options

# notification

    def open_notifications(self):
        self.ensure_on_home_page()
        self.obs.log_step(
            "Opening Notifications"
        )

        self.click(
            HomeNavigationLocators.NOTIFICATION_ICON
        )

    def get_alert_data(self):

        alert_elements = self.driver.find_elements(
            AppiumBy.XPATH,
            '//android.widget.TextView'
        )

        alert_data = []

        for element in alert_elements:

            text = element.text.strip()

            if text:
                alert_data.append(text)

        return alert_data

    def open_security_events(self):

        self.obs.log_step(
            "Opening Security Events Tab"
        )

        self.click(
            HomeNavigationLocators.SECURITY_EVENTS_TAB
        )

    def get_security_event_data(self):

        event_elements = self.driver.find_elements(
            AppiumBy.XPATH,
            '//android.widget.TextView'
        )

        event_data = []

        for element in event_elements:

            text = element.text.strip()

            if text:
                event_data.append(text)

        return event_data

    def apply_security_event_filter(
            self,
            filter_name
    ):

        self.click(
            HomeNavigationLocators.NOTIFICATION_FILTER_BTN
        )

        filter_map = {
            "30 Days":
                HomeNavigationLocators.FILTER_30_DAYS,

            "7 Days":
                HomeNavigationLocators.FILTER_7_DAYS,

            "24 Hours":
                HomeNavigationLocators.FILTER_24_HOURS,
        }

        self.click(
            filter_map[filter_name]
        )

        self.click(
            HomeNavigationLocators.FILTER_CONFIRM_BTN
        )

        self.sleep(2)

    def close_notifications(self):

        self.click(
            HomeNavigationLocators.BACK_BUTTON
        )

    def open_new_device_details(self):

        self.open_notifications()

        self.click(
            HomeNavigationLocators.VIEW_DETAILS
        )

        self.obs.log_pass(
            "Opened new device details"
        )

    def block_internet_access(self):

        self.click(
            HomeNavigationLocators.BLOCK_INTERNET_ACCESS
        )

        self.obs.log_pass(
            "Internet blocked"
        )

    def allow_internet_access(self):

        self.click(
            HomeNavigationLocators.ALLOW_INTERNET_ACCESS
        )

        self.obs.log_pass(
            "Internet allowed"
        )

    def select_member(self, member_name: str):

        member = self.driver.find_element(
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().text("{member_name}")'
        )

        # Find radio button associated with this member
        radio = member.find_element(
            AppiumBy.XPATH,
            "./following-sibling::android.widget.RadioButton"
        )

        radio.click()

        confirm = self.driver.find_element(
            AppiumBy.ACCESSIBILITY_ID,
            "Confirm"
        )

        WebDriverWait(self.driver, 10).until(
            lambda d: confirm.get_attribute("enabled") == "true"
        )


    def get_device_details(self):

        texts = self.driver.find_elements(
            AppiumBy.CLASS_NAME,
            "android.widget.TextView"
        )

        values = [t.text for t in texts if t.text]

        return {
            "device_name": values[1],
            "linked_user": values[3]
        }


# online card
    def get_online_status(self):

        return self.get_text(
            HomeNavigationLocators.ONLINE
        )

    def get_internet_speed(self):

        return self.get_text(
            HomeNavigationLocators.SPEED
        )

    def get_connected_devices(self):

        return self.get_text(
            HomeNavigationLocators.CONNECTED_DEVICES
        )

    def get_available_members(self):
        members = []

        elements = self.driver.find_elements(
            AppiumBy.CLASS_NAME,
            "android.widget.TextView"
        )

        ignore_texts = {
            "",
            "Assign to member",
            "Create Member",
            "Confirm",
            "Devices"
        }

        for element in elements:

            text = element.text.strip()

            if text in ignore_texts:
                continue

            members.append(text)

        members = list(dict.fromkeys(members))

        self.obs.log_validation(
            f"Available Members: {members}"
        )

        return members

    def assign_member(self, member_name: str):

        member_locator = (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().text("{member_name}")'
        )

        member = self.wait.until(
            EC.presence_of_element_located(member_locator)
        )

        member.click()

        confirm = self.wait.until(
            EC.element_to_be_clickable(
                (AppiumBy.ACCESSIBILITY_ID, "Confirm")
            )
        )

        confirm.click()