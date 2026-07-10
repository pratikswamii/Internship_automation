import subprocess


class AdbUtils:

    @staticmethod
    def get_device_id():

        result = subprocess.run(
            ["adb", "devices"],
            capture_output=True,
            text=True
        )

        devices = [
            line.split()[0]
            for line in result.stdout.splitlines()
            if "\tdevice" in line
        ]

        if not devices:
            raise RuntimeError(
                "No Android device connected"
            )

        return devices[0]