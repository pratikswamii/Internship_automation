from time import sleep

SETTINGS_PACKAGE = "com.android.settings"


def wait_for_element(driver, by, locator, timeout=15):

    for _ in range(timeout):

        elements = driver.find_elements(by, locator)

        if elements:
            return elements[0]

        sleep(1)

    raise Exception(f"Element not found: {locator}")


def click_element(driver, by, locator, description):

    element = wait_for_element(driver, by, locator)

    print(f"Clicking: {description}")

    element.click()

    sleep(1)

    return element


def scroll_to_top(driver):

    size = driver.get_window_size()

    start_x = size["width"] // 2

    for _ in range(5):

        driver.swipe(
            start_x,
            int(size["height"] * 0.25),
            start_x,
            int(size["height"] * 0.90),
            500
        )

        sleep(0.5)

    print("Scrolled to top")


def scroll_until_visible(driver, text, max_scrolls=8):

    for _ in range(max_scrolls):

        elements = driver.find_elements(
            "-android uiautomator",
            f'new UiSelector().text("{text}")'
        )

        if elements:
            return elements[0]

        size = driver.get_window_size()

        driver.swipe(
            size["width"] // 2,
            int(size["height"] * 0.80),
            size["width"] // 2,
            int(size["height"] * 0.30),
            500
        )

        sleep(1)

    raise Exception(f"{text} not found after scrolling")


def navigate_to_wifi_details(driver):

    driver.activate_app(SETTINGS_PACKAGE)

    sleep(2)

    scroll_to_top(driver)

    click_element(
        driver,
        "-android uiautomator",
        'new UiSelector().text("Connections")',
        "Connections"
    )

    click_element(
        driver,
        "-android uiautomator",
        'new UiSelector().text("Wi-Fi")',
        "Wi-Fi"
    )

    click_element(
        driver,
        "id",
        "com.android.settings:id/wifi_details",
        "Connected WiFi Details"
    )

    print("Connected WiFi Details Opened")


def expand_advanced_section(driver):

    click_element(
        driver,
        "-android uiautomator",
        'new UiSelector().text("Advanced")',
        "Advanced Section"
    )

    print("Advanced Expanded")


def open_mac_address_type(driver):

    mac_option = scroll_until_visible(
        driver,
        "MAC address type"
    )

    mac_option.click()

    sleep(1)

    print("MAC Address Type Opened")


def update_mac_type_if_required(driver):

    randomised_mac = wait_for_element(
        driver,
        "-android uiautomator",
        'new UiSelector().text("Randomised MAC")'
    )

    phone_mac = wait_for_element(
        driver,
        "-android uiautomator",
        'new UiSelector().text("Phone MAC")'
    )

    randomised_selected = (
        randomised_mac.get_attribute("checked") == "true"
    )

    phone_selected = (
        phone_mac.get_attribute("checked") == "true"
    )

    if randomised_selected:

        print("Randomised MAC currently selected")

        phone_mac.click()

        sleep(1)

        print("Changed to Phone MAC")

    elif phone_selected:

        print("Phone MAC already selected")

    else:

        raise Exception(
            "Unable to determine selected MAC type"
        )

# static ip methods
def save_ip_settings(driver):

    click_element(
        driver,
        "id",
        "com.android.settings:id/save_button",
        "Save"
    )

    print("IP Configuration Saved")

def change_ip_address(driver, new_ip):

    # Scroll until "IP address" section is visible
    scroll_until_visible(
        driver,
        "IP address"
    )

    # Locate the EditText
    ip_field = wait_for_element(
        driver,
        "id",
        "com.android.settings:id/edittext"
    )

    print("IP Address field found")

    ip_field.clear()

    ip_field.send_keys(new_ip)

    print(f"IP Address changed to {new_ip}")

def select_static(driver):

    click_element(
        driver,
        "-android uiautomator",
        'new UiSelector().text("Static")',
        "Static"
    )

    print("Static IP Selected")

def open_ip_settings(driver):

    click_element(
        driver,
        "-android uiautomator",
        'new UiSelector().text("IP settings")',
        "IP Settings"
    )

    print("IP Settings Opened")





def return_to_home(driver):

    for _ in range(5):
        driver.back()
        sleep(1)

    print("Returned to Home")

# forget wifi

def forget_wifi(driver):

    click_element(
        driver,
        "id",
        "com.android.settings:id/forget_button",
        "Forget WiFi"
    )

    print("WiFi Forgotten")

# reconnect
def open_wifi(driver):

    driver.activate_app(SETTINGS_PACKAGE)

    sleep(2)

    scroll_to_top(driver)

    click_element(
        driver,
        "-android uiautomator",
        'new UiSelector().text("Connections")',
        "Connections"
    )

    click_element(
        driver,
        "-android uiautomator",
        'new UiSelector().text("Wi-Fi")',
        "WiFi"
    )

    print("WiFi Screen Opened")
def connect_to_wifi(driver, ssid):

    wifi = scroll_until_visible(
        driver,
        ssid
    )

    wifi.click()

    sleep(2)

    print(f"{ssid} Selected")
def enter_wifi_password(driver, password):

    password_box = wait_for_element(
        driver,
        "id",
        "com.android.settings:id/edittext"
    )

    password_box.send_keys(password)

    print("Password Entered")
def connect_wifi(driver):

    click_element(
        driver,
        "-android uiautomator",
        'new UiSelector().text("Connect")',
        "Connect"
    )

    sleep(5)

    print("Connected to WiFi")




def test_change_randomized_mac_to_phone_mac(driver):

    try:

        navigate_to_wifi_details(driver)

        expand_advanced_section(driver)

        open_mac_address_type(driver)

        update_mac_type_if_required(driver)

        return_to_home(driver)

        print("Test Completed Successfully")

    except Exception as e:

        print(f"Test Failed: {e}")
        raise

def test_change_static_ip(driver):

    try:

        navigate_to_wifi_details(driver)

        expand_advanced_section(driver)

        open_ip_settings(driver)

        select_static(driver)

        change_ip_address(
            driver,
            "192.168.1.20"
        )

        save_ip_settings(driver)

        return_to_home(driver)

        print("Static IP Test Completed Successfully")

    except Exception as e:

        print(f"Test Failed: {e}")
        raise

def test_forget_wifi(driver):

    try:

        navigate_to_wifi_details(driver)

        forget_wifi(driver)

        return_to_home(driver)

        print("Forget WiFi Test Completed Successfully")

    except Exception as e:

        print(f"Test Failed: {e}")
        raise

def test_reconnect(driver):
    try:
        navigate_to_wifi_details(driver)
        return_to_home(driver)

    except Exception as e:
        print(f"Test Failed: {e}")
        raise
def test_reconnect_wifi(driver):

    try:

        open_wifi(driver)

        connect_to_wifi(
            driver,
            "Achal_Test"
        )

        enter_wifi_password(
            driver,
            "12345678"
        )

        connect_wifi(driver)

        return_to_home(driver)

        print("Reconnect WiFi Test Completed Successfully")

    except Exception as e:

        print(f"Test Failed: {e}")
        raise