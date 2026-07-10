import allure

from core.base_test import BaseTest

from pages.parental_control.create_member_page import (
    CreateMemberPage
)

from test_data.createmember_data import (
    MemberData
)

from utils.test_case import tc


@allure.feature("Parental Control")
class TestCreateMember(
    BaseTest
):


    @tc(
        "TC-0017",
        "Verify device assignment to a member profile"
    )
    # =====================================================
    # ADULT MEMBER
    # =====================================================

    @tc(
        "TC-0014",
        "Verify addition of Adult member profile"
    )


    def test_TC_0014_verify_addition_of_adult_member_profile(
            self
    ):

        page = CreateMemberPage(
            self.driver
        )

        page.return_to_home_page_safely()

        page.open_parental_control_page()

        page.create_members(
            MemberData.ADULT_MEMBERS
        )

    # =====================================================
    # TEEN MEMBER
    # =====================================================

    @tc(
        "TC-0015",
        "Verify addition of Teen member profile"
    )
    def test_TC_0015_verify_addition_of_teen_member_profile(
            self
    ):

        page = CreateMemberPage(
            self.driver
        )

        page.return_to_home_page_safely()

        page.open_parental_control_page()

        page.create_members(
            MemberData.TEEN_MEMBERS
        )

    # =====================================================
    # KID MEMBER
    # =====================================================

    @tc(
        "TC-0016",
        "Verify addition of Kid member profile"
    )
    def test_TC_0016_verify_addition_of_kid_member_profile(
            self
    ):

        page = CreateMemberPage(
            self.driver
        )

        page.return_to_home_page_safely()

        page.open_parental_control_page()

        page.create_members(
            MemberData.KID_MEMBERS
        )



    @tc(
        "TC-0041",
        "Verify assigning a device to a member profile"
    )
    def test_TC_0041_verify_assigning_device_to_member_profile(
            self,
            driver
    ):
        page = CreateMemberPage(driver)

        page.open_parental_control_page()

        page.click_add_member()

        page.enter_member_details(
            member_name="Pratik",
            dob="01/01/2010"
        )

        page.select_profile_type("Teen")

        page.select_avatar(
            "Male",
            "Teen"
        )

        save_successful = page.save_member()

        assert save_successful

        device_name = (
            page.assign_first_available_device()
        )

        page.complete_member_creation()

        page.logger.info(
            f"TC-0041 Passed. "
            f"Assigned Device: {device_name}"
        )

    @tc(
        "TC-0042",
        "Verify unassigning a device from a member profile"
    )
    def test_TC_0042_verify_unassigning_device_from_member_profile(
            self,
            driver
    ):
        page = CreateMemberPage(driver)

        page.open_parental_control_page()

        page.unassign_first_assigned_device(
            member_name="Pratik"
        )

        page.logger.info(
            "TC-0042 Passed"
        )











#
# just to run flow we need this
#     def test_0041_verify_assigning_device_to_member_profile(
#             self,
#             driver
#     ):
#         page = CreateMemberPage(driver)
#
#         page.open_parental_control_page()
#
#         page.click_add_member()
#
#         page.enter_member_details(
#             member_name="Pratik",
#             dob="01/01/2010"
#         )
#
#         page.select_profile_type("Teen")
#
#         page.select_avatar(
#             "Male",
#             "Teen"
#         )
#
#         save_successful = page.save_member()
#
#         assert save_successful
#
#         device_name = (
#             page.assign_first_available_device()
#         )
#
#         page.complete_member_creation()
#
#         page.logger.info(
#             f"TC-0041 Passed. "
#             f"Assigned Device: {device_name}"
#         )
#
#     def test_verify_assigning_device_to_member_profile(
#             self,
#             driver
#     ):
#         page = CreateMemberPage(driver)
#
#         page.open_parental_control_page()
#
#         page.click_add_member()
#
#         page.enter_member_details(
#             member_name="Aarav",
#             dob="01/01/2010"
#         )
#
#         page.select_profile_type("Teen")
#
#         page.select_avatar(
#             "Male",
#             "Teen"
#         )
#
#         save_successful = page.save_member()
#
#         assert save_successful
#
#         device_name = (
#             page.assign_first_available_device()
#         )
#
#         page.complete_member_creation()
#
#         page.logger.info(
#             f"TC-0041 Passed. "
#             f"Assigned Device: {device_name}"
#         )
#
#
#     def test_verifys_assigning_device_to_member_profile(
#             self,
#             driver
#     ):
#         page = CreateMemberPage(driver)
#
#         page.open_parental_control_page()
#
#         page.click_add_member()
#
#         page.enter_member_details(
#             member_name="Rohit",
#             dob="01/01/2010"
#         )
#
#         page.select_profile_type("Teen")
#
#         page.select_avatar(
#             "Male",
#             "Teen"
#         )
#
#         save_successful = page.save_member()
#
#         assert save_successful
#
#         device_name = (
#             page.assign_first_available_device()
#         )
#
#         page.complete_member_creation()
#
#         page.logger.info(
#             f"TC-0041 Passed. "
#             f"Assigned Device: {device_name}"
#         )