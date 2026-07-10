"""
Enterprise execution orchestration for the Jio Home mobile automation suite.

Coordinates pre-flight validation, module-ordered pytest execution, recovery
and analytics hooks, and post-run reporting.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import webbrowser
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.error import URLError
from urllib.request import urlopen

from config.config import APP_PACKAGE, APPIUM_SERVER_URL, TEST_MOBILE_NUMBER
from config.module_config import ModuleDefinition
from utils.execution_analytics import generate_execution_summaries
from utils.logger import EXECUTION_DIR, get_observability
from utils.suite_manager import SuiteManager, SuiteValidationError

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORTS_ROOT = PROJECT_ROOT / "reports"
EXECUTIONS_ROOT = REPORTS_ROOT / "executions"
LEGACY_ALLURE_RESULTS = PROJECT_ROOT / "allure-results"
_MODULE = "execution_manager"


@dataclass
class ModuleExecutionResult:
    module_name: str
    test_paths: List[str]
    exit_code: int
    duration_seconds: float
    passed: int = 0
    failed: int = 0
    skipped: int = 0


@dataclass
class SuiteExecutionResult:
    suite_name: str
    exit_code: int
    total_duration_seconds: float
    module_results: List[ModuleExecutionResult] = field(default_factory=list)
    execution_plan_path: str = ""
    suite_analytics_path: str = ""


class ExecutionManager:
    """Enterprise workflow controller for suite execution."""

    def __init__(self, *, module: str = _MODULE) -> None:
        self.module = module
        self._obs = get_observability()
        self._suite_manager = SuiteManager(module=module)
        self._module_results: List[ModuleExecutionResult] = []

    def run_suite(self, suite_name: str, *, skip_preflight: bool = False) -> int:
        print("=" * 72)
        print("JIO HOME — ENTERPRISE SUITE EXECUTION")
        print("=" * 72)

        try:
            plan = self._suite_manager.generate_execution_plan(suite_name)
        except SuiteValidationError as exc:
            self._log("PLAN", f"ERROR — {exc}")
            return 1

        self._configure_execution_environment(plan)

        if not skip_preflight and not self.run_preflight_checks():
            self._log("ABORT", "Pre-flight checks failed")
            return 1

        self.clean_previous_reports()
        start = time.perf_counter()
        exit_code = self.execute_plan(plan)
        total_duration = time.perf_counter() - start

        report_index = self.generate_allure_report()
        suite_result = SuiteExecutionResult(
            suite_name=suite_name,
            exit_code=exit_code,
            total_duration_seconds=round(total_duration, 3),
            module_results=list(self._module_results),
            execution_plan_path=plan.get("execution_plan_path", ""),
        )
        analytics_path = self.generate_suite_analytics(suite_result, plan)
        suite_result.suite_analytics_path = analytics_path

        self.print_execution_summary(suite_result)
        self._log(
            "DONE",
            f"Suite '{suite_name}' completed in {total_duration:.1f}s (exit={exit_code})",
        )
        self.open_report_location(report_index)
        return exit_code

    def run_preflight_checks(self) -> bool:
        checks = [
            self.verify_connected_device(),
            self.verify_appium_server(),
            self.verify_application_installed(),
            self.verify_user_environment(),
        ]
        return all(checks)

    def verify_connected_device(self) -> bool:
        self._log("DEVICE", "Checking connected Android device via adb")
        adb = shutil.which("adb")
        if not adb:
            self._log("DEVICE", "ERROR — adb not found on PATH")
            return False

        try:
            result = subprocess.run(
                [adb, "devices"],
                capture_output=True,
                text=True,
                check=True,
            )
        except subprocess.CalledProcessError as exc:
            self._log("DEVICE", f"ERROR — adb devices failed: {exc.stderr}")
            return False

        authorized = [
            line for line in result.stdout.splitlines()[1:]
            if line.strip().endswith("\tdevice")
        ]
        if not authorized:
            self._log("DEVICE", "ERROR — no authorized device detected")
            return False

        self._log("DEVICE", f"OK — {len(authorized)} device(s) connected")
        return True

    def verify_appium_server(self) -> bool:
        self._log("APPIUM", f"Checking Appium server at {APPIUM_SERVER_URL}")
        status_url = APPIUM_SERVER_URL.rstrip("/") + "/status"
        try:
            with urlopen(status_url, timeout=5) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except URLError as exc:
            self._log("APPIUM", f"ERROR — Appium server unreachable: {exc}")
            return False
        except Exception as exc:
            self._log("APPIUM", f"ERROR — Appium status check failed: {exc}")
            return False

        if not payload.get("value", {}).get("ready", True):
            self._log("APPIUM", "ERROR — Appium server reported not ready")
            return False

        self._log("APPIUM", "OK — Appium server is reachable")
        return True

    def verify_application_installed(self) -> bool:
        self._log("APP", f"Checking application package: {APP_PACKAGE}")
        adb = shutil.which("adb")
        if not adb:
            self._log("APP", "ERROR — adb not found on PATH")
            return False

        try:
            result = subprocess.run(
                [adb, "shell", "pm", "path", APP_PACKAGE],
                capture_output=True,
                text=True,
                check=False,
            )
        except Exception as exc:
            self._log("APP", f"ERROR — package check failed: {exc}")
            return False

        if result.returncode != 0 or "package:" not in result.stdout:
            self._log("APP", f"ERROR — package not installed: {APP_PACKAGE}")
            return False

        self._log("APP", f"OK — {APP_PACKAGE} is installed")
        return True

    def verify_user_environment(self) -> bool:
        self._log("ENV", "Checking user execution environment")
        issues: List[str] = []

        if not TEST_MOBILE_NUMBER:
            issues.append("TEST_MOBILE_NUMBER is not configured")

        if not (PROJECT_ROOT / "tests").exists():
            issues.append("tests directory is missing")

        if not shutil.which(sys.executable):
            issues.append("Python interpreter is unavailable")

        if issues:
            for issue in issues:
                self._log("ENV", f"ERROR — {issue}")
            return False

        self._log("ENV", "OK — execution environment validated")
        return True

    def execute_plan(self, plan: Dict[str, Any]) -> int:
        if plan.get("batch_mode"):
            return self._execute_batch(plan)

        modules = plan.get("module_details", [])
        if not modules:
            self._log("EXECUTE", "No modules resolved — aborting")
            return 1

        if plan.get("parallel_execution"):
            self._log(
                "EXECUTE",
                "Parallel execution requested — running as single ordered batch",
            )

        overall_exit = 0
        for module_payload in modules:
            module = ModuleDefinition(**module_payload)
            result = self._execute_module(module, plan)
            self._module_results.append(result)
            if result.exit_code != 0:
                overall_exit = result.exit_code

        return overall_exit

    def clean_previous_reports(self) -> None:
        self._log("CLEAN", "Cleaning legacy transient report artifacts")
        if LEGACY_ALLURE_RESULTS.exists():
            shutil.rmtree(LEGACY_ALLURE_RESULTS, ignore_errors=True)

        junit_dir = REPORTS_ROOT / "junit"
        if junit_dir.exists():
            for xml_file in junit_dir.glob("*.xml"):
                try:
                    xml_file.unlink()
                except Exception:
                    pass
        self._log("CLEAN", "OK — legacy artifacts cleaned")

    def generate_allure_report(self) -> Optional[Path]:
        self._log("ALLURE", "Generating Allure HTML report")
        if not EXECUTIONS_ROOT.exists():
            return None

        latest_run = max(EXECUTIONS_ROOT.iterdir(), key=lambda p: p.stat().st_mtime)
        results_dir = latest_run / "allure-results"
        report_dir = latest_run / "allure-report"

        if not results_dir.exists() or not any(results_dir.glob("*-result.json")):
            self._log("ALLURE", "No Allure result files found — skipping")
            return None

        allure_cli = shutil.which("allure")
        if not allure_cli:
            self._log("ALLURE", "Allure CLI not found — raw results saved only")
            return None

        try:
            subprocess.run(
                [
                    allure_cli,
                    "generate",
                    str(results_dir),
                    "-o",
                    str(report_dir),
                    "--clean",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
        except subprocess.CalledProcessError as exc:
            self._log("ALLURE", f"Report generation failed: {exc.stderr}")
            return None

        index = report_dir / "index.html"
        return index if index.exists() else None

    def generate_suite_analytics(
        self,
        suite_result: SuiteExecutionResult,
        plan: Dict[str, Any],
    ) -> str:
        summary_dir = EXECUTION_DIR / "summary"
        summary_dir.mkdir(parents=True, exist_ok=True)

        passed = sum(item.passed for item in suite_result.module_results)
        failed = sum(item.failed for item in suite_result.module_results)
        skipped = sum(item.skipped for item in suite_result.module_results)
        framework_paths = generate_execution_summaries(
            passed=passed,
            failed=failed,
            skipped=skipped,
        )

        framework_payload = {}
        framework_file = summary_dir / "framework_analytics.json"
        if framework_file.exists():
            framework_payload = json.loads(framework_file.read_text(encoding="utf-8"))

        suite_analytics = {
            "suite_name": suite_result.suite_name,
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "module_execution_order": [item.module_name for item in suite_result.module_results],
            "module_durations": [
                {
                    "module": item.module_name,
                    "duration_seconds": item.duration_seconds,
                    "exit_code": item.exit_code,
                    "passed": item.passed,
                    "failed": item.failed,
                    "skipped": item.skipped,
                }
                for item in suite_result.module_results
            ],
            "pass_fail_statistics": {
                "total_passed": passed,
                "total_failed": failed,
                "total_skipped": skipped,
                "total_tests": passed + failed + skipped,
                "pass_rate": round((passed / (passed + failed + skipped)) * 100, 2)
                if (passed + failed + skipped)
                else 0.0,
            },
            "recovery_statistics": framework_payload.get("recovery_statistics", {}),
            "retry_statistics": framework_payload.get("retry_statistics", {}),
            "execution_plan_path": suite_result.execution_plan_path,
            "framework_analytics_path": framework_paths.get("framework_analytics", ""),
        }

        path = summary_dir / "suite_analytics.json"
        path.write_text(json.dumps(suite_analytics, indent=2), encoding="utf-8")

        try:
            import allure

            allure.attach(
                json.dumps(suite_analytics, indent=2),
                name="suite_analytics",
                attachment_type=allure.attachment_type.JSON,
            )
        except Exception:
            pass

        self._obs.log_validation(
            f"Suite analytics generated for '{suite_result.suite_name}'",
            module=self.module,
        )
        return str(path.resolve())

    def print_execution_summary(self, suite_result: SuiteExecutionResult) -> None:
        stats = {
            "passed": sum(item.passed for item in suite_result.module_results),
            "failed": sum(item.failed for item in suite_result.module_results),
            "skipped": sum(item.skipped for item in suite_result.module_results),
        }
        total = stats["passed"] + stats["failed"] + stats["skipped"]
        pass_rate = round((stats["passed"] / total) * 100, 2) if total else 0.0

        self._log(
            "SUMMARY",
            (
                f"Suite={suite_result.suite_name} "
                f"Tests={total} Passed={stats['passed']} "
                f"Failed={stats['failed']} Skipped={stats['skipped']} "
                f"PassRate={pass_rate}%"
            ),
        )
        if suite_result.suite_analytics_path:
            self._log("ANALYTICS", f"suite_analytics.json → {suite_result.suite_analytics_path}")

    def open_report_location(self, report_index: Optional[Path]) -> None:
        if report_index and report_index.exists():
            self._log("OPEN", f"Opening Allure report: {report_index.resolve()}")
            webbrowser.open(report_index.resolve().as_uri())
            return

        html_dashboard = EXECUTION_DIR / "logs" / "execution.html"
        if html_dashboard.exists():
            self._log("OPEN", f"Opening HTML dashboard: {html_dashboard.resolve()}")
            webbrowser.open(html_dashboard.resolve().as_uri())

    def _execute_module(
        self,
        module: ModuleDefinition,
        plan: Dict[str, Any],
    ) -> ModuleExecutionResult:
        self._obs.log_step(
            f"Executing module: {module.name}",
            module=self.module,
        )
        self._obs.log_action(
            f"module_execution:{module.name}",
            module=self.module,
            metadata={"paths": module.test_paths},
        )

        if plan.get("recovery_before_test"):
            os.environ["JIO_RECOVERY_BEFORE_TEST"] = "1"

        junit_dir = EXECUTION_DIR / "junit"
        junit_dir.mkdir(parents=True, exist_ok=True)
        junit_file = junit_dir / f"{module.name}.xml"

        command = [
            sys.executable,
            "-m",
            "pytest",
            *module.test_paths,
            "-v",
            f"--junitxml={junit_file}",
        ]
        self._log("PYTEST", f"[{module.name}] {' '.join(command)}")

        start = time.perf_counter()
        exit_code = subprocess.call(command, cwd=str(PROJECT_ROOT))
        duration = round(time.perf_counter() - start, 3)

        passed, failed, skipped = self._parse_junit_counts(junit_file)
        result = ModuleExecutionResult(
            module_name=module.name,
            test_paths=module.test_paths,
            exit_code=exit_code,
            duration_seconds=duration,
            passed=passed,
            failed=failed,
            skipped=skipped,
        )

        if exit_code == 0:
            self._obs.log_pass(
                f"Module '{module.name}' completed ({duration:.3f}s)",
                module=self.module,
            )
        else:
            self._obs.log_fail(
                f"Module '{module.name}' failed (exit={exit_code})",
                module=self.module,
            )
        self._obs.log_performance(
            f"module:{module.name}",
            duration,
            module=self.module,
        )
        return result

    def _execute_batch(self, plan: Dict[str, Any]) -> int:
        paths = plan.get("pytest_paths", ["tests"])
        self._obs.log_step(
            f"Executing suite batch: {plan.get('suite_name')}",
            module=self.module,
        )

        junit_dir = EXECUTION_DIR / "junit"
        junit_dir.mkdir(parents=True, exist_ok=True)
        junit_file = junit_dir / f"{plan.get('suite_name', 'batch')}.xml"

        command = [
            sys.executable,
            "-m",
            "pytest",
            *paths,
            "-v",
            f"--junitxml={junit_file}",
        ]
        self._log("PYTEST", " ".join(command))

        start = time.perf_counter()
        exit_code = subprocess.call(command, cwd=str(PROJECT_ROOT))
        duration = round(time.perf_counter() - start, 3)
        passed, failed, skipped = self._parse_junit_counts(junit_file)

        self._module_results.append(
            ModuleExecutionResult(
                module_name=plan.get("suite_name", "batch"),
                test_paths=paths,
                exit_code=exit_code,
                duration_seconds=duration,
                passed=passed,
                failed=failed,
                skipped=skipped,
            )
        )
        return exit_code

    def _configure_execution_environment(self, plan: Dict[str, Any]) -> None:
        os.environ["JIO_EXECUTION_SUITE"] = plan.get("suite_name", "")
        os.environ["JIO_RECOVERY_BEFORE_SUITE"] = (
            "1" if plan.get("recovery_before_suite") else "0"
        )
        os.environ["JIO_RECOVERY_BEFORE_TEST"] = (
            "1" if plan.get("recovery_before_test") else "0"
        )

    @staticmethod
    def _parse_junit_counts(junit_file: Path) -> tuple[int, int, int]:
        if not junit_file.exists():
            return 0, 0, 0
        try:
            tree = ET.parse(junit_file)
            root = tree.getroot()
            testsuite = root if root.tag == "testsuite" else root.find("testsuite")
            if testsuite is None:
                return 0, 0, 0
            total = int(testsuite.attrib.get("tests", 0))
            failures = int(testsuite.attrib.get("failures", 0)) + int(
                testsuite.attrib.get("errors", 0)
            )
            skipped = int(testsuite.attrib.get("skipped", 0))
            passed = max(total - failures - skipped, 0)
            return passed, failures, skipped
        except Exception:
            return 0, 0, 0

    @staticmethod
    def _log(step: str, message: str) -> None:
        print(f"[{step}] {message}")
