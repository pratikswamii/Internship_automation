import time

from config.config import (
    NetworkConfig
)

from utils.adb_utils import (
    AdbUtils
)


class NetworkUtils:

    @staticmethod
    def is_wifi_enabled():

        output = AdbUtils.execute(
            [
                "adb",
                "shell",
                "settings",
                "get",
                "global",
                "wifi_on"
            ]
        )

        return output == "1"

    @classmethod
    def disable_wifi(cls):

        if not cls.is_wifi_enabled():

            print(
                "WiFi already disabled"
            )

            return

        print(
            "Disabling WiFi..."
        )

        AdbUtils.execute(
            [
                "adb",
                "shell",
                "svc",
                "wifi",
                "disable"
            ]
        )

        cls.wait_until_wifi_disabled()

        print(
            "WiFi disabled successfully"
        )

    @classmethod
    def wait_until_wifi_disabled(cls):

        start_time = time.time()

        while (
            time.time() - start_time
            < NetworkConfig.WIFI_STATE_TIMEOUT
        ):

            if not cls.is_wifi_enabled():

                return

            time.sleep(
                NetworkConfig.WIFI_POLL_INTERVAL
            )

        raise AssertionError(
            "WiFi was not disabled "
            "within configured timeout"
        )

    @classmethod
    def enable_wifi(cls):

        if cls.is_wifi_enabled():

            print(
                "WiFi already enabled"
            )

            return

        print(
            "Enabling WiFi..."
        )

        AdbUtils.execute(
            [
                "adb",
                "shell",
                "svc",
                "wifi",
                "enable"
            ]
        )

        cls.wait_until_wifi_enabled()

        print(
            "WiFi enabled successfully"
        )

    @classmethod
    def wait_until_wifi_enabled(cls):

        start_time = time.time()

        while (
            time.time() - start_time
            < NetworkConfig.WIFI_STATE_TIMEOUT
        ):

            if cls.is_wifi_enabled():

                return

            time.sleep(
                NetworkConfig.WIFI_POLL_INTERVAL
            )

        raise AssertionError(
            "WiFi was not enabled "
            "within configured timeout"
        )