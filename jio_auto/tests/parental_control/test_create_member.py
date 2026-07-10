import allure

from core.base_test import (
    BaseTest
)

from pages.parental_control.create_member_page import (
    CreateMemberPage
)


@allure.feature(
    "Parental Control"
)
class TestCreateMember(
    BaseTest
):

    # =====================================================
    # CREATE SINGLE MEMBER
    # =====================================================

    def test_create_single_member(
            self
    ):

        page = (
            CreateMemberPage(
                self.driver
            )
        )

        page.return_to_home_page_safely()

        page.open_parental_control_page()

        page.create_member(
            member_name="akash",
            dob="12/08/2015",
            profile_type="kid",
            avatar_type="Female",
            devices=[
                "iPhone"
            ]
        )

    # =====================================================
    # CREATE MULTIPLE MEMBERS
    # =====================================================

    def test_create_multiple_members(
            self
    ):

        page = (
            CreateMemberPage(
                self.driver
            )
        )

        members = [

            {
                "member_name":
                    "sreekars",

                "dob":
                    "12/08/2015",

                "profile_type":
                    "Teen",

                "avatar_type":
                    "Male",

                "devices":
                    ["My Laptop"]
            },

            {
                "member_name":
                    "rohit",

                "dob":
                    "10/02/2012",

                "profile_type":
                    "Kids",

                "avatar_type":
                    "Female",

                "devices":
                    ["edgecore"]
            }
        ]

        page.return_to_home_page_safely()

        page.open_parental_control_page()

        for member in members:

            page.create_member(

                member_name=
                member["member_name"],

                dob=
                member["dob"],

                profile_type=
                member["profile_type"],

                avatar_type=
                member["avatar_type"],

                devices=
                member["devices"]
            )