from utils.loggers import (
    log_info, log_warning, log_error,
    log_network_error, log_blank_screen,
    log_partial_load, log_crash, log_timeout,
    log_inaccessible, log_media_not_loading,
    log_retry, log_element_visible, log_element_not_visible
)


class Validators:

    @staticmethod
    def detect_network_error(page_source):

        error_keywords = [
            "retry",
            "try again",
            "network error",
            "no internet",
            "unable to connect",
            "failed",
            "offline",
            "something went wrong",
            "connection"
        ]

        for keyword in error_keywords:

            if keyword in page_source:
                log_network_error()
                return True

        return False

    @staticmethod
    def detect_blank_screen(driver):

        elements = driver.find_elements(
            "xpath",
            "//*"
        )

        is_blank = len(elements) < 15

        if is_blank:
            log_blank_screen()
        else:
            log_info(f"Screen element count: {len(elements)} — screen populated")

        return is_blank

    @staticmethod
    def detect_page_change(before, after):

        return before != after

    # =========================================================
    # ADDITIONAL SAFE VALIDATIONS (non-breaking additions)
    # =========================================================

    @staticmethod
    def detect_partial_load(page_source: str, expected_keywords: list) -> bool:
        """
        Returns True if only SOME expected keywords are present,
        indicating partial app loading.
        """
        found = [kw for kw in expected_keywords if kw.lower() in page_source.lower()]
        total = len(expected_keywords)
        found_count = len(found)

        if found_count == 0:
            log_inaccessible()
            return False   # not even partial — fully blocked
        elif found_count < total:
            log_partial_load()
            log_info(f"Partial load — {found_count}/{total} keywords visible: {found}")
            return True
        else:
            return False   # fully loaded

    @staticmethod
    def detect_app_crash(driver) -> bool:
        """
        Heuristic crash detection: fewer than 5 elements on screen
        AND page source does not contain package-specific UI strings.
        """
        try:
            source = driver.page_source
            elements = driver.find_elements("xpath", "//*")
            if len(elements) < 5 and len(source) < 500:
                log_crash()
                return True
        except Exception:
            log_crash()
            return True
        return False

    @staticmethod
    def detect_timeout_loading(driver, progress_bar_xpath: str = "//android.widget.ProgressBar") -> bool:
        """
        Returns True if a progress/loading bar is still present,
        indicating the page is stuck loading.
        """
        try:
            bars = driver.find_elements("xpath", progress_bar_xpath)
            if bars:
                log_timeout()
                return True
        except Exception:
            pass
        return False

    @staticmethod
    def validate_element_visible(driver, xpath: str, desc: str = "") -> bool:
        """Safe element visibility check with logging."""
        try:
            elements = driver.find_elements("xpath", xpath)
            if elements:
                log_element_visible(desc or xpath)
                return True
            else:
                log_element_not_visible(desc or xpath)
                return False
        except Exception as e:
            log_warning(f"Element visibility check failed for '{desc or xpath}': {e}")
            return False

    @staticmethod
    def validate_media_playing(page_source: str, keywords: list) -> bool:
        """
        Check media playback by looking for control keywords.
        Logs the result with semantic helpers.
        """
        source_lower = page_source.lower()
        for keyword in keywords:
            if keyword.lower() in source_lower:
                log_info(f"Media playback confirmed — keyword found: {keyword}")
                return True
        log_media_not_loading()
        return False

    @staticmethod
    def validate_url_accessible(page_source: str, blocked_keywords: list) -> bool:
        """
        Returns True if NO blocked keywords are found in page source.
        Logs appropriate messages.
        """
        source_lower = page_source.lower()
        for keyword in blocked_keywords:
            if keyword.lower() in source_lower:
                log_error(f"Blocked keyword detected: {keyword}")
                return False
        log_info("URL accessible — no blocking keywords found")
        return True

    @staticmethod
    def validate_retry_attempt(attempt: int, total: int, reason: str = "") -> None:
        """Log a retry attempt with context."""
        log_retry(attempt, total, reason)
