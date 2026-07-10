class ValidationHelper:

    @staticmethod
    def validate_element_visible(
            page,
            locator,
            error_message
    ):

        assert page.is_visible(
            locator,
            timeout=10
        ), error_message

    @staticmethod
    def validate_text_present(
            text_list,
            expected_text
    ):

        assert expected_text in text_list, (
            f"{expected_text} not found"
        )