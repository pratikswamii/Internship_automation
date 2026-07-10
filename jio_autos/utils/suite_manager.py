"""
Enterprise suite management for the Jio Home mobile automation suite.

Loads suite definitions, validates module dependencies, resolves execution
order, and generates execution plans.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from config.execution_config import (
    SuiteDefinition,
    get_suite,
    is_known_suite,
    list_suite_names,
    list_suites,
    suite_to_dict,
)
from config.module_config import MODULES, ModuleDefinition, get_module
from utils.logger import EXECUTION_DIR, get_observability

_MODULE = "suite_manager"


class SuiteValidationError(Exception):
    """Raised when a suite definition fails validation."""


class SuiteManager:
    """Load, validate, and plan enterprise suite execution."""

    def __init__(self, *, module: str = _MODULE) -> None:
        self.module = module
        self._obs = get_observability()

    def load_suite_definitions(self) -> List[SuiteDefinition]:
        suites = list_suites(enabled_only=True)
        self._obs.log_step(
            f"Loaded {len(suites)} suite definition(s)",
            module=self.module,
        )
        return suites

    def validate_suite(self, suite_name: str) -> SuiteDefinition:
        if not is_known_suite(suite_name):
            raise SuiteValidationError(f"Unknown suite: {suite_name}")

        suite = get_suite(suite_name)
        if not suite.enabled:
            raise SuiteValidationError(f"Suite is disabled: {suite_name}")

        resolved = []
        for module_name in suite.execution_order:
            if module_name not in MODULES:
                raise SuiteValidationError(
                    f"Suite '{suite_name}' references unknown module: {module_name}"
                )
            module = get_module(module_name)
            if not module.enabled:
                raise SuiteValidationError(
                    f"Suite '{suite_name}' references disabled module: {module_name}"
                )
            resolved.append(module)

        self._validate_dependencies(suite_name, resolved)
        self._obs.log_pass(
            f"Suite '{suite_name}' validated ({len(resolved)} module(s))",
            module=self.module,
        )
        return suite

    def resolve_modules(self, suite_name: str) -> List[ModuleDefinition]:
        suite = self.validate_suite(suite_name)
        modules = [get_module(name) for name in suite.execution_order]
        return sorted(modules, key=lambda item: item.execution_priority)

    def generate_execution_plan(self, suite_name: str) -> Dict[str, Any]:
        suite = self.validate_suite(suite_name)
        modules = self.resolve_modules(suite_name)

        estimated_minutes = sum(module.estimated_duration_minutes for module in modules)
        batch_mode = suite.name == "all"
        pytest_paths = ["tests"] if batch_mode else self._flatten_paths(modules)

        plan = {
            "suite_name": suite.name,
            "description": suite.description,
            "priority": suite.priority,
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "execution_order": [module.name for module in modules],
            "module_details": [asdict(module) for module in modules],
            "pytest_paths": pytest_paths,
            "batch_mode": batch_mode,
            "estimated_duration_minutes": estimated_minutes,
            "parallel_execution": suite.parallel_execution,
            "recovery_before_suite": suite.recovery_before_suite,
            "recovery_before_test": suite.recovery_before_test,
            "tags": suite.tags,
            "suite_definition": suite_to_dict(suite),
        }

        path = self._persist_execution_plan(plan)
        plan["execution_plan_path"] = path

        self._obs.log_validation(
            (
                f"Execution plan generated for '{suite_name}' — "
                f"{len(modules)} module(s), ~{estimated_minutes} min"
            ),
            module=self.module,
        )
        return plan

    @staticmethod
    def list_available_suites() -> List[str]:
        return list_suite_names()

    def _validate_dependencies(
        self,
        suite_name: str,
        modules: List[ModuleDefinition],
    ) -> None:
        scheduled = {module.name for module in modules}
        for module in modules:
            missing = [dep for dep in module.dependencies if dep not in scheduled]
            if missing:
                raise SuiteValidationError(
                    f"Suite '{suite_name}' module '{module.name}' "
                    f"has unsatisfied dependencies: {missing}"
                )

    @staticmethod
    def _flatten_paths(modules: List[ModuleDefinition]) -> List[str]:
        paths: List[str] = []
        for module in modules:
            for path in module.test_paths:
                if path not in paths:
                    paths.append(path)
        return paths

    def _persist_execution_plan(self, plan: Dict[str, Any]) -> str:
        plan_dir = EXECUTION_DIR
        plan_dir.mkdir(parents=True, exist_ok=True)
        path = plan_dir / "execution_plan.json"
        path.write_text(json.dumps(plan, indent=2), encoding="utf-8")
        return str(path.resolve())
