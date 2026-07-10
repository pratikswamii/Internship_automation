#!/usr/bin/env python3
"""
Enterprise single-command execution workflow for the Jio Home automation suite.

Usage
-----
    python run_suite.py regression
    python run_suite.py smoke
    python run_suite.py nightly --skip-preflight
    python run_suite.py tests/login -v          # legacy pytest forwarding
    python run_suite.py --list-suites
"""

from __future__ import annotations

import argparse
import sys

from config.execution_config import is_known_suite, list_suite_names
from utils.execution_manager import ExecutionManager


def _print_suite_catalog() -> None:
    print("Available enterprise suites:")
    for name in list_suite_names():
        marker = "*" if is_known_suite(name) else " "
        print(f"  {marker} {name}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Enterprise execution workflow for Jio Home mobile automation",
    )
    parser.add_argument(
        "target",
        nargs="*",
        help="Suite name (e.g. regression) or pytest arguments",
    )
    parser.add_argument(
        "--skip-preflight",
        action="store_true",
        help="Skip device/Appium/application/environment verification",
    )
    parser.add_argument(
        "--list-suites",
        action="store_true",
        help="List available suite names and exit",
    )
    args = parser.parse_args()

    if args.list_suites:
        _print_suite_catalog()
        sys.exit(0)

    if len(args.target) == 1 and is_known_suite(args.target[0]):
        manager = ExecutionManager()
        sys.exit(manager.run_suite(args.target[0], skip_preflight=args.skip_preflight))

    # Legacy mode — forward arguments directly to pytest via ExecutionManager preflight
    pytest_args = args.target or ["tests", "-v"]
    manager = ExecutionManager()

    print("=" * 72)
    print("JIO HOME — PYTEST EXECUTION (LEGACY MODE)")
    print("=" * 72)

    if not args.skip_preflight and not manager.run_preflight_checks():
        print("[ABORT] Pre-flight checks failed")
        sys.exit(1)

    manager.clean_previous_reports()
    import subprocess
    from pathlib import Path

    project_root = Path(__file__).resolve().parent
    command = [sys.executable, "-m", "pytest", *pytest_args]
    print(f"[PYTEST] {' '.join(command)}")
    exit_code = subprocess.call(command, cwd=str(project_root))

    report_index = manager.generate_allure_report()
    manager.open_report_location(report_index)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
