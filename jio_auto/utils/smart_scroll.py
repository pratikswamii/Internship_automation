import time

from selenium.common import NoSuchElementException


class SmartScroll:

    @staticmethod
    def scroll_to_text(
            driver,
            text
    ):

        driver.find_element(
            "android uiautomator",
            f'''
            new UiScrollable(
                new UiSelector().scrollable(true)
            ).scrollIntoView(
                new UiSelector().textContains("{text}")
            )
            '''
        )

    @staticmethod
    def scroll_until_visible(
            page,
            locator,
            max_scrolls=5
    ):

        for _ in range(max_scrolls):

            elements = (
                page.driver.find_elements(*locator)
            )

            if elements:

                return elements[0]

            page.driver.execute_script(
                "mobile: scrollGesture",
                {
                    "left": 100,
                    "top": 1200,
                    "width": 800,
                    "height": 1000,
                    "direction": "down",
                    "percent": 0.7
                }
            )

        return None




class SmartScroll:

    @staticmethod
    def scroll_until_visible(
            page,
            locator,
            max_scrolls=10
    ):

        for _ in range(max_scrolls):

            try:

                element = (
                    page.driver.find_element(
                        *locator
                    )
                )

                if element.is_displayed():
                    return element

            except NoSuchElementException:
                pass

            SmartScroll.scroll_down(
                page.driver
            )

        return None




    @staticmethod
    def scroll_down(
            driver,
            percent=0.75,
            duration=800
    ):

        size = driver.get_window_size()

        width = size["width"]
        height = size["height"]

        start_x = width // 2

        start_y = int(
            height * 0.80
        )

        end_y = int(
            height * (1 - percent)
        )

        driver.swipe(
            start_x,
            start_y,
            start_x,
            end_y,
            duration
        )

        time.sleep(1)