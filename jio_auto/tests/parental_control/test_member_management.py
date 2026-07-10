import allure

from core.base_test import (
    BaseTest
)

from pages.parental_control.member_management_page import (
    MemberManagementPage
)


@allure.feature(
    "Member Management"
)
class TestMemberManagement(
    BaseTest
):

    # =====================================================
    # RENAME MEMBER
    # =====================================================

    def test_rename_member(
            self
    ):

        page = (
            MemberManagementPage(
                self.driver
            )
        )

        page.return_to_home_page_safely()

        page.open_parental_control_page()

        page.rename_member(
            member_name="Sreekar",
            new_name="Sreekar_Updated"
        )

    # =====================================================
    # CHANGE PROFILE TYPE
    # =====================================================

    def test_change_profile_type(
            self
    ):

        page = (
            MemberManagementPage(
                self.driver
            )
        )

        page.return_to_home_page_safely()

        page.open_parental_control_page()

        page.change_profile_type(
            member_name="Jio",
            target_profile="Teen"

        )

    # =====================================================
    # RESTRICTED CATEGORIES
    # =====================================================

    def test_restricted_categories(
            self
    ):

        page = (
            MemberManagementPage(
                self.driver
            )
        )

        page.return_to_home_page_safely()

        page.open_parental_control_page()

        page.open_restricted_categories(
            member_name="Sreekar_Updated"
        )

    # =====================================================
    # REMOVE MEMBER
    # =====================================================

    def test_remove_member(
            self
    ):

        page = (
            MemberManagementPage(
                self.driver
            )
        )

        page.return_to_home_page_safely()

        page.open_parental_control_page()

        page.remove_member(
            member_name="Sreekar_Updated"
        )