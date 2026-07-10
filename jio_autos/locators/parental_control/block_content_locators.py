from appium.webdriver.common.appiumby import AppiumBy


class BlockContentLocators:

    # ---------------------------------------------------------
    # MEMBER DETAILS
    # ---------------------------------------------------------

    BLOCK_CONTENT_BUTTON = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("Block Content")'
    )

    # ---------------------------------------------------------
    # TABS
    # ---------------------------------------------------------

    APPS_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Apps"
    )



    # ---------------------------------------------------------
    # APPS
    # ---------------------------------------------------------

    APP_NAME_TEXTS = (
        AppiumBy.CLASS_NAME,
        "android.widget.TextView"
    )

    APP_TOGGLE_PATTERN = "app_block_toggle_button"

    # ---------------------------------------------------------
    # WEBSITE
    # ---------------------------------------------------------

    WEBSITE_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Website"
    )

    WEBSITE_INPUT = (
        AppiumBy.XPATH,
        '//*[contains(@text,"URL")]'
    )

    BLOCK_URL_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "block_url_button"
    )

    URL_INPUT = (
        AppiumBy.CLASS_NAME,
        "android.widget.EditText"
    )


    BLOCKED_WEBSITE_TEXTS = (
        AppiumBy.CLASS_NAME,
        "android.widget.TextView"
    )

    UNBLOCK_URL_ICONS = (
        AppiumBy.XPATH,
        '//*[contains(@content-desc,"unblock_url_icon")]'
    )

    # ---------------------------------------------------------
    # SUCCESS MESSAGE
    # ---------------------------------------------------------

    SUCCESS_MESSAGE = (
        AppiumBy.XPATH,
        '//*[contains(@text,"blocked")]'
    )