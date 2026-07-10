import argparse
import subprocess
import sys
import time
import webbrowser
import xml.etree.ElementTree as ET
from pathlib import Path

from config.suite_config import SUITES


# ==========================================================
# REPORT CONFIG
# ==========================================================

REPORT_DIR = Path("reports/junit")
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================================
# RUN SINGLE SUITE
# ==========================================================

def run_single_suite(suite_name, suite_path):

    print("\n" + "=" * 70)
    print(f"RUNNING SUITE : {suite_name}")
    print("=" * 70)

    xml_file = REPORT_DIR / f"{suite_name}.xml"

    command = [
        "pytest",
        suite_path,
        "-v",
        f"--junitxml={xml_file}"
    ]

    return subprocess.call(command)


# ==========================================================
# PARSE JUNIT XML RESULTS
# ==========================================================

def parse_xml_results():

    total = 0
    failed = 0
    skipped = 0

    for xml_file in REPORT_DIR.glob("*.xml"):

        try:

            tree = ET.parse(xml_file)
            root = tree.getroot()

            testsuite = root.find("testsuite")

            if testsuite is None:
                testsuite = root

            total += int(
                testsuite.attrib.get("tests", 0)
            )

            failed += int(
                testsuite.attrib.get("failures", 0)
            )

            failed += int(
                testsuite.attrib.get("errors", 0)
            )

            skipped += int(
                testsuite.attrib.get("skipped", 0)
            )

        except Exception as e:

            print(
                f"Unable to parse {xml_file}: {e}"
            )

    passed = total - failed - skipped

    return total, passed, failed, skipped


# ==========================================================
# OPEN LATEST ALLURE REPORT
# ==========================================================

def open_latest_allure_report():

    try:

        reports_root = Path(
            "reports/executions"
        )

        latest_run = max(
            reports_root.iterdir(),
            key=lambda p: p.stat().st_mtime
        )

        allure_index = (
            latest_run
            / "allure-report"
            / "index.html"
        )

        if allure_index.exists():

            print(
                f"\nOpening Allure Report:\n{allure_index}"
            )

            webbrowser.open(
                allure_index.resolve().as_uri()
            )

    except Exception as e:

        print(
            f"\nUnable to open Allure Report: {e}"
        )


# ==========================================================
# REGRESSION FLOW
# Login -> Control -> Network -> More
# ==========================================================

def run_regression_flow():

    start_time = time.time()

    # Clean old xml

    for xml_file in REPORT_DIR.glob("*.xml"):

        try:
            xml_file.unlink()

        except Exception:
            pass

    command = [
        "pytest",

        "tests/login",
        "tests/parental_control",
        "tests/network",
        "tests/more",

        "-v",
        "--junitxml=reports/junit/regression.xml"
    ]

    result = subprocess.call(
        command
    )

    total, passed, failed, skipped = (
        parse_xml_results()
    )

    duration = int(
        time.time() - start_time
    )

    minutes = duration // 60
    seconds = duration % 60

    print("\n")
    print("=" * 70)
    print("REGRESSION EXECUTION COMPLETE")
    print("=" * 70)

    print(f"\nTotal Tests : {total}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")
    print(f"Skipped     : {skipped}")
    print(f"Duration    : {minutes:02d}:{seconds:02d}")

    print("=" * 70)

    open_latest_allure_report()

    return result


# ==========================================================
# NORMAL SUITE EXECUTION
# ==========================================================

def run_normal_suite(
        suite_name
):

    paths = SUITES[
        suite_name
    ]

    command = [
        "pytest",
        *paths,
        "-v"
    ]

    return subprocess.call(
        command
    )


# ==========================================================
# MAIN
# ==========================================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--suite",
        choices=list(
            SUITES.keys()
        )
    )

    args = parser.parse_args()

    if args.suite == "regression":

        exit_code = (
            run_regression_flow()
        )

    else:

        exit_code = (
            run_normal_suite(
                args.suite
            )
        )

    sys.exit(exit_code)


# ==========================================================
# ENTRY POINT
# ==========================================================

if __name__ == "__main__":

    main()