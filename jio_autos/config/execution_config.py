"""
Enterprise suite definitions for the Jio Home mobile automation suite.

Provides :class:`SuiteDefinition` records and backward-compatible mapping for
legacy ``config.suite_config.SUITES`` consumers.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Dict, List

from config.module_config import MODULES, get_module_paths


@dataclass(frozen=True)
class SuiteDefinition:
    """Enterprise suite execution profile."""

    name: str
    description: str
    priority: int
    execution_order: List[str]
    enabled: bool = True
    parallel_execution: bool = False
    recovery_before_suite: bool = False
    recovery_before_test: bool = False
    tags: List[str] = field(default_factory=list)


_ENTERPRISE_SUITES: Dict[str, SuiteDefinition] = {
    "smoke": SuiteDefinition(
        name="smoke",
        description="Critical path smoke validation",
        priority=10,
        execution_order=[
            "login",
            "parental_control_member_settings",
        ],
        tags=["smoke", "ci"],
    ),
    "sanity": SuiteDefinition(
        name="sanity",
        description="Fast sanity validation across core modules",
        priority=20,
        execution_order=[
            "login",
            "home_navigation",
            "network",
        ],
        tags=["sanity", "ci"],
    ),
    "regression": SuiteDefinition(
        name="regression",
        description="Standard regression coverage for Jio Home",
        priority=30,
        execution_order=[
            "login",
            "home_navigation",
            "parental_control_create_member",
            "parental_control_edit_options",
            "parental_control_member_settings",
            "network",
            "more",
            "app_settings",
        ],
        recovery_before_test=False,
        tags=["regression"],
    ),
    "full_regression": SuiteDefinition(
        name="full_regression",
        description="Complete module coverage including all application areas",
        priority=40,
        execution_order=[
            "login",
            "home_navigation",
            "parental_control_create_member",
            "parental_control_edit_options",
            "parental_control_member_settings",
            "network",
            "more",
            "app_settings",
        ],
        recovery_before_suite=True,
        tags=["regression", "full"],
    ),
    "nightly": SuiteDefinition(
        name="nightly",
        description="Nightly full validation with recovery enabled",
        priority=50,
        execution_order=[
            "login",
            "home_navigation",
            "parental_control_create_member",
            "parental_control_edit_options",
            "parental_control_member_settings",
            "network",
            "more",
            "app_settings",
        ],
        recovery_before_suite=True,
        recovery_before_test=True,
        tags=["nightly", "full"],
    ),
    "framework_validation": SuiteDefinition(
        name="framework_validation",
        description="Minimal suite for framework and environment health checks",
        priority=5,
        execution_order=[
            "login",
            "home_navigation",
        ],
        tags=["framework", "health"],
    ),
}

_LEGACY_SUITE_PATHS: Dict[str, List[str]] = {
    "login": ["tests/login"],
    "control": [
        "tests/parental_control/create_member",
        "tests/parental_control/edit_options",
        "tests/parental_control/member_settings",
    ],
    "network": ["tests/network"],
    "more": ["tests/more"],
    "smoke": get_module_paths(["login", "parental_control_member_settings"]),
    "regression": get_module_paths(
        [
            "login",
            "home_navigation",
            "parental_control_create_member",
            "parental_control_edit_options",
            "parental_control_member_settings",
            "network",
            "more",
            "app_settings",
        ]
    ),
    "all": ["tests"],
}


def get_suite(name: str) -> SuiteDefinition:
    if name in _ENTERPRISE_SUITES:
        return _ENTERPRISE_SUITES[name]
    if name in _LEGACY_SUITE_PATHS and name not in _ENTERPRISE_SUITES:
        return _build_legacy_suite_definition(name)
    raise KeyError(f"Unknown suite: {name}")


def list_suites(*, enabled_only: bool = True) -> List[SuiteDefinition]:
    names = sorted(
        set(_ENTERPRISE_SUITES.keys()) | set(_LEGACY_SUITE_PATHS.keys()),
        key=lambda item: get_suite(item).priority,
    )
    suites = [get_suite(name) for name in names]
    if enabled_only:
        suites = [suite for suite in suites if suite.enabled]
    return suites


def list_suite_names() -> List[str]:
    return sorted(set(_ENTERPRISE_SUITES.keys()) | set(_LEGACY_SUITE_PATHS.keys()))


def is_known_suite(name: str) -> bool:
    return name in _ENTERPRISE_SUITES or name in _LEGACY_SUITE_PATHS


def suite_to_dict(suite: SuiteDefinition) -> dict:
    return asdict(suite)


def get_legacy_suites_dict() -> Dict[str, List[str]]:
    """Backward-compatible ``SUITES`` mapping for ``run_tests.py``."""

    return dict(_LEGACY_SUITE_PATHS)


def _build_legacy_suite_definition(name: str) -> SuiteDefinition:
    module_order_map = {
        "login": ["login"],
        "control": [
            "parental_control_create_member",
            "parental_control_edit_options",
            "parental_control_member_settings",
        ],
        "network": ["network"],
        "more": ["more"],
        "all": [
            module.name
            for module in sorted(MODULES.values(), key=lambda item: item.execution_priority)
        ],
    }
    return SuiteDefinition(
        name=name,
        description=f"Legacy suite alias: {name}",
        priority=100,
        execution_order=module_order_map.get(name, []),
        tags=["legacy"],
    )
