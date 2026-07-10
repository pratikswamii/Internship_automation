import subprocess

from config.config import (
    FrameworkConfig
)


class AppSettingsUtils:

    @staticmethod
    def open_app_info():

        subprocess.run(
            [
                "adb",
                "shell",
                "am",
                "start",
                "-a",
                "android.settings.APPLICATION_DETAILS_SETTINGS",
                "-d",
                f"package:{FrameworkConfig.APP_PACKAGE}"
            ],
            check=True
        )