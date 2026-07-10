from selenium.webdriver.support import expected_conditions as EC

from appium.webdriver.common.appiumby import (
    AppiumBy
)
from selenium.webdriver.support.wait import WebDriverWait

from pages.parental_control.parental_control_page import (
    ParentalControlPage
)

from utils.smart_scroll import (
    SmartScroll
)


class BlockContentPage(
    ParentalControlPage
):

    # =====================================================
    # LOCATORS
    # =====================================================

    BLOCK_CONTENT_CARD = (
        AppiumBy.XPATH,
        '//*[@text="Block Content"]'
    )

    APPS_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Apps"
    )

    WEBSITE_TAB = (
        AppiumBy.ACCESSIBILITY_ID,
        "Website"
    )

    SCROLLABLE_CONTAINER = (
        AppiumBy.XPATH,
        '//*[@scrollable="true"]'
    )

    WEBSITE_INPUT = (
        AppiumBy.CLASS_NAME,
        "android.widget.EditText"
    )

    BLOCK_URL_BUTTON = (
        AppiumBy.ACCESSIBILITY_ID,
        "block_url_button"
    )

    # =====================================================
    # MAIN FLOW
    # =====================================================

    def block_content(
            self,
            member_name,
            apps=None,
            websites=None
    ):

        apps = apps or []
        websites = websites or []

        self.logger.info(
            f"Starting block content flow "
            f"for member: {member_name}"
        )

        # ==============================================
        # OPEN PARENTAL CONTROL
        # ==============================================

        self.return_to_home_page_safely()

        self.open_parental_control_page()

        # ==============================================
        # OPEN MEMBER
        # ==============================================

        self.open_member(
            member_name
        )

        # ==============================================
        # OPEN BLOCK CONTENT
        # ==============================================

        self.open_block_content()

        # ==============================================
        # BLOCK APPS
        # ==============================================

        if apps:

            self.open_apps_tab()

            self.block_apps(
                apps
            )

        # ==============================================
        # BLOCK WEBSITES
        # ==============================================

        if websites:

            self.open_website_tab()

            self.block_websites(
                websites
            )

        # ==============================================
        # RETURN HOME
        # ==============================================

        self.return_to_home_page_safely()

    # =====================================================
    # OPEN BLOCK CONTENT
    # =====================================================

    def open_block_content(
            self
    ):

        self.click(
            self.BLOCK_CONTENT_CARD
        )

        self.logger.info(
            "Opened Block Content"
        )

    # =====================================================
    # OPEN APPS TAB
    # =====================================================

    def open_apps_tab(
            self
    ):

        self.click(
            self.APPS_TAB
        )

        self.logger.info(
            "Opened Apps tab"
        )

    # =====================================================
    # OPEN WEBSITE TAB
    # =====================================================

    def open_website_tab(
            self
    ):

        self.click(
            (
                AppiumBy.ACCESSIBILITY_ID,
                "Website"
            )
        )

        self.sleep(2)

        self.logger.info(
            "Opened Website tab"
        )

        # wait until URL section loads

        self.wait_for_element(
            (
                AppiumBy.XPATH,
                '//*[contains(@text,"URL")]'
            )
        )


    # =====================================================
    # BLOCK MULTIPLE APPS
    # =====================================================

    def block_apps(
            self,
            apps
    ):

        self.logger.info(
            f"Apps to block: {apps}"
        )

        for app_name in apps:

            self.block_single_app(
                app_name
            )

    # =====================================================
    # BLOCK SINGLE APP
    # =====================================================

    def block_single_app(
            self,
            app_name
    ):

        self.logger.info(
            f"Searching app: "
            f"{app_name}"
        )

        for _ in range(20):

            mapping = (
                self.get_visible_app_toggle_mapping()
            )

            visible_apps = list(
                mapping.keys()
            )

            self.logger.info(
                f"Visible apps: "
                f"{visible_apps}"
            )

            if app_name in mapping:

                toggle = mapping[
                    app_name
                ]

                checked = (
                    toggle.get_attribute(
                        "checked"
                    )
                )

                if checked == "true":

                    self.logger.info(
                        f"App already blocked: "
                        f"{app_name}"
                    )

                    return

                toggle.click()

                self.logger.info(
                    f"Blocked app: "
                    f"{app_name}"
                )

                return

            SmartScroll.scroll_down(
                self.driver
            )

        raise Exception(
            f"App not found: "
            f"{app_name}"
        )

    def unblock_single_app(
            self,
            app_name
    ):

        self.logger.info(
            f"Searching app for unblock: {app_name}"
        )

        for _ in range(20):

            mapping = (
                self.get_visible_app_toggle_mapping()
            )

            if app_name in mapping:

                toggle = mapping[
                    app_name
                ]

                checked = (
                    toggle.get_attribute(
                        "checked"
                    )
                )

                # already unblocked
                if checked == "false":
                    self.logger.info(
                        f"App already unblocked: {app_name}"
                    )

                    return

                toggle.click()

                self.logger.info(
                    f"Unblocked app: {app_name}"
                )

                self.sleep(2)

                return

            SmartScroll.scroll_down(
                self.driver
            )

        raise Exception(
            f"App not found: {app_name}"
        )

    def unblock_apps(
            self,
            apps
    ):

        self.logger.info(
            f"Apps to unblock: {apps}"
        )

        for app_name in apps:
            self.unblock_single_app(
                app_name
            )

    def unblock_content_apps(
            self,
            member_name,
            apps
    ):

        self.return_to_home_page_safely()

        self.open_parental_control_page()

        self.open_member(
            member_name
        )

        self.open_block_content()

        self.open_apps_tab()

        self.unblock_apps(
            apps
        )

        self.return_to_home_page_safely()

    # =====================================================
    # ENTERPRISE APP → TOGGLE MAPPING
    # =====================================================

    def get_visible_app_toggle_mapping(
            self
    ):

        mapping = {}

        container = (
            self.wait_for_element(
                self.SCROLLABLE_CONTAINER
            )
        )

        app_elements = (
            container.find_elements(
                AppiumBy.CLASS_NAME,
                "android.widget.TextView"
            )
        )

        toggle_elements = (
            container.find_elements(
                AppiumBy.XPATH,
                './/*[contains(@content-desc,"app_block_toggle_button")]'
            )
        )

        valid_apps = []

        ignored_texts = [

            "Block Select Apps",

            "Block app access from this list",

            "List of content categories already",

            "Apps",

            "Website",

            "Block Content"
        ]

        for app in app_elements:

            try:

                app_name = (
                    app.text.strip()
                )

                if not app_name:
                    continue

                if any(
                        ignored in app_name
                        for ignored in ignored_texts
                ):
                    continue

                valid_apps.append(
                    app
                )

            except Exception:
                pass

        pair_count = min(
            len(valid_apps),
            len(toggle_elements)
        )

        for i in range(pair_count):

            try:

                app_name = (
                    valid_apps[i]
                    .text
                    .strip()
                )

                mapping[app_name] = (
                    toggle_elements[i]
                )

            except Exception:
                pass

        return mapping




    # =====================================================
    # BLOCK SINGLE WEBSITE
    # =====================================================

    def block_single_website(
            self,
            website
    ):

        self.logger.info(
            f"Blocking website: "
            f"{website}"
        )

        # ==========================================
        # REFRESH WEBSITE TAB
        # ==========================================

        self.open_website_tab()

        self.sleep(2)

        # ==========================================
        # FIND FRESH URL INPUT
        # ==========================================

        url_inputs = (
            self.driver.find_elements(
                AppiumBy.XPATH,
                '//android.widget.EditText'
            )
        )

        if not url_inputs:
            raise Exception(
                "Website input not found"
            )

        website_input = url_inputs[0]

        # ==========================================
        # CLICK INPUT
        # ==========================================

        website_input.click()

        self.sleep(1)

        # ==========================================
        # CLEAR OLD VALUE SAFELY
        # ==========================================

        try:

            website_input.clear()

        except Exception:

            pass

        self.sleep(1)

        # ==========================================
        # ENTER WEBSITE
        # ==========================================

        website_input.send_keys(
            website
        )

        self.logger.info(
            f"Entered website: "
            f"{website}"
        )

        # ==========================================
        # CLICK BLOCK BUTTON
        # ==========================================

        self.click(
            self.BLOCK_URL_BUTTON
        )

        self.logger.info(
            f"Clicked block button "
            f"for: {website}"
        )

        self.sleep(3)

        # ==========================================
        # VERIFY
        # ==========================================

        self.verify_website_blocked(
            website
        )

        self.logger.info(
            f"Blocked website: "
            f"{website}"
        )

    # =====================================================
    # VERIFY WEBSITE BLOCKED
    # =====================================================

    def verify_website_blocked(
            self,
            website
    ):

        locator = (
            AppiumBy.XPATH,
            f'//*[contains(@text,"{website}")]'
        )

        blocked_website = (
            SmartScroll.scroll_until_visible(
                self,
                locator,
                max_scrolls=5
            )
        )

        if not blocked_website:

            raise Exception(
                f"Website not blocked: "
                f"{website}"
            )

        self.logger.info(
            f"Verified blocked website: "
            f"{website}"
        )

    def block_websites(
            self,
            websites
    ):

        self.logger.info(
            f"Websites to block: "
            f"{websites}"
        )

        for website in websites:
            self.block_single_website(
                website
            )

    def delete_all_websites(self):

        self.logger.info(
            "Deleting blocked websites"
        )

        while True:

            no_urls = self.driver.find_elements(
                AppiumBy.XPATH,
                '//*[@text="No URL blocked"]'
            )

            if no_urls:
                self.logger.info(
                    "All websites removed"
                )

                return

            delete_icons = self.driver.find_elements(
                AppiumBy.XPATH,
                '//*[contains(@content-desc,"unblock_url_icon")]'
            )

            if not delete_icons:
                raise Exception(
                    "Delete icons not found"
                )

            delete_icons[0].click()

            self.logger.info(
                "Delete icon clicked"
            )

            success_locator = (
                AppiumBy.XPATH,
                '//*[@text="Success!"]'
            )

            WebDriverWait(
                self.driver,
                5
            ).until(
                EC.visibility_of_element_located(
                    success_locator
                )
            )

            WebDriverWait(
                self.driver,
                10
            ).until(
                EC.invisibility_of_element_located(
                    success_locator
                )
            )

    def unblock_content_websites(
            self,
            member_name
    ):

        self.return_to_home_page_safely()

        self.open_parental_control_page()

        self.open_member(
            member_name
        )

        self.open_block_content()

        self.open_website_tab()

        self.delete_all_websites()

        self.return_to_home_page_safely()