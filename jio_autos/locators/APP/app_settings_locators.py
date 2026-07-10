from appium.webdriver.common.appiumby import (
    AppiumBy
)


class AppSettingsLocators:

    STORAGE_OPTION = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Storage")'
    )

    CLEAR_DATA_BUTTON = (
        AppiumBy.ID,
        "com.android.settings:id/button1"
    )

    CLEAR_CACHE_BUTTON = (
        AppiumBy.ID,
        "com.android.settings:id/button2"
    )

    CONFIRM_CLEAR_DATA_BUTTON = (
        AppiumBy.ID,
        "android:id/button1"
    )

    DATA_USAGE_VALUE = (
        AppiumBy.XPATH,
        '//android.widget.TextView[@text="Data"]/following-sibling::android.widget.TextView'
    )

    CACHE_USAGE_VALUE = (
        AppiumBy.XPATH,
        '//android.widget.TextView[@text="Cache"]/following-sibling::android.widget.TextView'
    )