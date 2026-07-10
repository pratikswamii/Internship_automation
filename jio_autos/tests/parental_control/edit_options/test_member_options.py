import allure

from core.base_test import (
    BaseTest
)

from pages.parental_control.member_management_page import (
    MemberManagementPage
)
from utils.test_case import tc


@allure.feature(
    "Member Management"
)
class TestMemberManagement(
    BaseTest
):

    # =====================================================
    # RENAME MEMBER
    # =====================================================

    @tc(
        "TC-0034",
        "Verify renaming of member profile"
    )
    def test_TC_0034_verify_renaming_of_member_profile(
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
            member_name="Jio",
            new_name="Jio_updated"
        )

    # =====================================================
    # CHANGE PROFILE TYPE
    # =====================================================

    @tc(
        "TC-0031",
        "Verify changing profile type from Kid to Teen"
    )
    def test_TC_0031_verify_changing_profile_type_from_kid_to_teen(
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
            member_name="Jio_updated",
            target_profile="Teen"

        )



    @tc(
        "TC-0032",
        "Verify changing profile type from Kid to Adult"
    )

    def test_TC_0032_verify_changing_profile_type_from_kid_to_Adult(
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
            member_name="Aarav",
            target_profile="Adult"

        )


    @tc(
        "TC-0033",
        "Verify changing profile type from Teen to Adult"
    )
    def test_TC_0031_verify_changing_profile_type_from_Teen_to_Adult(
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
            member_name="Rahul",
            target_profile="Adult"

        )

    # =====================================================
    # RESTRICTED CATEGORIES
    # =====================================================

    @tc(
        "TC-0028",
        "Verify user can access Restricted Categories settings for a member profile"
    )
    def test_TC_0028_verify_users_can_access_Restricted_categories_settings_for_member_profile(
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
            member_name="Jio_Updated"
        )

    # =====================================================
    # REMOVE MEMBER
    # =====================================================

    @tc(
        "TC-0035",
        "Verify removal of member profile"
    )
    def test_TC_0035_verify_removal_of_member_profile(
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
            member_name="Jio_updated"
        )