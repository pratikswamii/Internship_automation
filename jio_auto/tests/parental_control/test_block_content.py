# import pytest
#
# from pages.parental_control.block_content_page import (
#     BlockContentPage
# )
#
#
# @pytest.mark.parental_control
# @pytest.mark.block_content
# class TestBlockContent:
#
#     def test_block_apps_and_websites(
#             self,
#             driver
#     ):
#
#         page = BlockContentPage(
#             driver
#         )
#
#         page.block_content(
#
#             member_name="Jio",
#
#             apps=[
#                 "YouTube",
#                 "Instagram",
#                 "Spotify",
#                 "Netflix",
#                 "Roblox",
#                 "ALTT"
#             ],
#
#             websites=[
#                 "google.com",
#                 "facebook.com"
#             ]
#         )
#
#     def test_block_only_apps(
#             self,
#             driver
#     ):
#
#         page = BlockContentPage(
#             driver
#         )
#
#         page.block_content(
#
#             member_name="Jio",
#
#             apps=[
#                 "YouTube",
#                 "Instagram",
#                 "Spotify"
#             ]
#         )
#
#     def test_block_only_websites(
#             self,
#             driver
#     ):
#
#         page = BlockContentPage(
#             driver
#         )
#
#         page.block_content(
#
#             member_name="Jio",
#
#             websites=[
#                 "google.com",
#                 "facebook.com"
#             ]
#         )