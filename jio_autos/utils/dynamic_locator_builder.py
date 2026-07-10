from appium.webdriver.common.appiumby import (
    AppiumBy
)


class DynamicLocatorBuilder:

    # =====================================================
    # MEMBER LOCATORS
    # =====================================================

    @staticmethod
    def get_member_locator(member_name):

        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().textContains("{member_name}")'
        )

    # =====================================================
    # DEVICE LOCATORS
    # =====================================================

    @staticmethod
    def get_device_locator(device_name):

        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().textContains("{device_name}")'
        )

    # =====================================================
    # BUTTON LOCATORS
    # =====================================================

    @staticmethod
    def get_button_locator(button_name):

        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().textContains("{button_name}")'
        )

    # =====================================================
    # TEXT LOCATORS
    # =====================================================

    @staticmethod
    def get_text_locator(text):

        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().textContains("{text}")'
        )

    # =====================================================
    # ACCESSIBILITY LOCATORS
    # =====================================================

    @staticmethod
    def get_accessibility_locator(content_desc):

        return (
            AppiumBy.ACCESSIBILITY_ID,
            content_desc
        )