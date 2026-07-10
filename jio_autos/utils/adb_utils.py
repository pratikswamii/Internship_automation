import subprocess


class AdbUtils:

    @staticmethod
    def execute(command):

        result = subprocess.run(
            command,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:

            raise RuntimeError(
                f"ADB command failed: "
                f"{' '.join(command)}\n"
                f"{result.stderr}"
            )

        return result.stdout.strip()