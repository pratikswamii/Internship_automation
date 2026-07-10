
from appium.webdriver.common.appiumby import AppiumBy


class HomeNavigationLocators:

    MODULES = {
        "jio_router": (AppiumBy.ACCESSIBILITY_ID, "Jio Router"),
        "plus_icon": (AppiumBy.ACCESSIBILITY_ID, "Add Device icon"),
        "bell_icon": (AppiumBy.ACCESSIBILITY_ID, "Notification Icon"),
        "guest_wifi": (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Remote")'),
        "reboot": (AppiumBy.XPATH, '//android.widget.TextView[@text="Reboot"]'),
        "REMOTE": (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().textContains("Remote")'
    ),
        "PARENTAL_CONTROL" : (AppiumBy.ANDROID_UIAUTOMATOR,'new UiSelector().textContains("Parental")'),
        "more": (AppiumBy.ACCESSIBILITY_ID, "More"),
    }

    HOME_TAB = (AppiumBy.ACCESSIBILITY_ID, "Home")

    SWITCH_ACCOUNT_CLOSE = (
        AppiumBy.ACCESSIBILITY_ID,
        "Close Button"
    )

    SWITCH_ACCOUNT_ROUTER_NAMES = (
        AppiumBy.XPATH,
        "//android.widget.TextView[@text='Jio Router']/following-sibling::android.widget.TextView"
    )

    SWITCH_ACCOUNT_RADIOS = (
        AppiumBy.CLASS_NAME,
        "android.widget.RadioButton"
    )
    JIO_ROUTER = (
        AppiumBy.ACCESSIBILITY_ID,
        "Jio Router"
    )



#add device
    ADD_DEVICE_ICON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Add Device icon"
    )

    ADD_DEVICE_TITLE = (
        AppiumBy.ACCESSIBILITY_ID,
        "Add Device"
    )

    ADD_DEVICE_CLOSE = (
        AppiumBy.ACCESSIBILITY_ID,
        "Close Button"
    )

    ADD_DEVICE_OPTIONS = (
        AppiumBy.XPATH,
        "//android.widget.TextView"
    )

# notification
    # Notifications

    NOTIFICATION_ICON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Notification Icon"
    )

    BACK_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "Back"
    )

    ALERTS_TAB = (
        AppiumBy.XPATH,
        '//android.widget.TextView[@text="Alerts"]'
    )

    SECURITY_EVENTS_TAB = (
        AppiumBy.XPATH,
        '//android.widget.TextView[@text="Security Events"]'
    )

    # Security Events

    NOTIFICATION_FILTER_BTN = (
        AppiumBy.ACCESSIBILITY_ID,
        "NotificationFilterBtn"
    )

    FILTER_DIALOG = (
        AppiumBy.ACCESSIBILITY_ID,
        "Filter notifications Bottom Sheet, Dialog"
    )

    FILTER_OPTION_LABELS = (
        AppiumBy.XPATH,
        "//android.view.View[@content-desc='Filter notifications Bottom Sheet, Dialog']//android.widget.TextView"
    )

    FILTER_RADIOS = (
        AppiumBy.CLASS_NAME,
        "android.widget.RadioButton"
    )

    FILTER_CONFIRM_BTN = (
        AppiumBy.ACCESSIBILITY_ID,
        "Confirm"
    )
    FILTER_CLOSE_BTN = (
        AppiumBy.ACCESSIBILITY_ID,
        "Close Button"
    )
    FILTER_30_DAYS = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.RadioButton").instance(1)'
    )

    FILTER_7_DAYS = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.RadioButton").instance(2)'
    )

    FILTER_24_HOURS = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().className("android.widget.RadioButton").instance(3)'
    )


    SECURITY_EVENT_CARDS = (
        AppiumBy.XPATH,
        "//android.view.View[contains(@content-desc,'event')]"
    )


    VIEW_DETAILS = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("View Details")'
    )

    ALLOW_INTERNET_ACCESS = (
        AppiumBy.ACCESSIBILITY_ID,
        "Allow Internet Access"
    )

    BLOCK_INTERNET_ACCESS = (
        AppiumBy.ACCESSIBILITY_ID,
        "Block Internet Access"
    )

    LINK_TO_MEMBER = (
        AppiumBy.ACCESSIBILITY_ID,
        "Link to member"
    )

    CONFIRM_MEMBER = (
        AppiumBy.ACCESSIBILITY_ID,
        "Confirm"
    )

    CLOSE_BOTTOM_SHEET = (
        AppiumBy.XPATH,
        '//android.view.View[@content-desc="Close Button"]'
    )




# online card
    ONLINE = (
        AppiumBy.XPATH,
        '//android.widget.TextView[@text="Online"]'
    )

    SPEED = (
        AppiumBy.XPATH,
        '//android.widget.TextView[contains(@text,"Mbps")]'
    )

    CONNECTED_DEVICES = (
        AppiumBy.XPATH,
        '//android.widget.TextView[contains(@text,"Online")]'
    )