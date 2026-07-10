"""
Module metadata registry for the Jio Home mobile automation suite.

Each module maps to one or more pytest paths and carries execution metadata
used by :class:`utils.suite_manager.SuiteManager` for planning and ordering.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(frozen=True)
class ModuleDefinition:
    """Executable test module with enterprise metadata."""

    name: str
    description: str
    test_paths: List[str]
    execution_priority: int
    estimated_duration_minutes: int
    dependencies: List[str] = field(default_factory=list)
    enabled: bool = True
    tags: List[str] = field(default_factory=list)


MODULES: Dict[str, ModuleDefinition] = {
    "login": ModuleDefinition(
        name="login",
        description="Authentication and session entry flows",
        test_paths=["tests/login"],
        execution_priority=10,
        estimated_duration_minutes=8,
        dependencies=[],
        tags=["core", "authentication"],
    ),
    "home_navigation": ModuleDefinition(
        name="home_navigation",
        description="Home dashboard navigation and module discovery",
        test_paths=["tests/home_navigation"],
        execution_priority=20,
        estimated_duration_minutes=12,
        dependencies=["login"],
        tags=["core", "navigation"],
    ),
    "parental_control_create_member": ModuleDefinition(
        name="parental_control_create_member",
        description="Parental control member creation flows",
        test_paths=["tests/parental_control/create_member"],
        execution_priority=31,
        estimated_duration_minutes=15,
        dependencies=["login"],
        tags=["parental_control"],
    ),
    "parental_control_edit_options": ModuleDefinition(
        name="parental_control_edit_options",
        description="Parental control member option editing",
        test_paths=["tests/parental_control/edit_options"],
        execution_priority=32,
        estimated_duration_minutes=12,
        dependencies=["login", "parental_control_create_member"],
        tags=["parental_control"],
    ),
    "parental_control_member_settings": ModuleDefinition(
        name="parental_control_member_settings",
        description="Parental control profile and member settings",
        test_paths=["tests/parental_control/member_settings"],
        execution_priority=33,
        estimated_duration_minutes=14,
        dependencies=["login"],
        tags=["parental_control"],
    ),
    "network": ModuleDefinition(
        name="network",
        description="Application network feature validation",
        test_paths=["tests/network"],
        execution_priority=40,
        estimated_duration_minutes=18,
        dependencies=["login"],
        tags=["network"],
    ),
    "more": ModuleDefinition(
        name="more",
        description="More tab and auxiliary application features",
        test_paths=["tests/more"],
        execution_priority=50,
        estimated_duration_minutes=10,
        dependencies=["login"],
        tags=["more"],
    ),
    "app_settings": ModuleDefinition(
        name="app_settings",
        description="Application settings and launch validation",
        test_paths=["tests/APP"],
        execution_priority=60,
        estimated_duration_minutes=12,
        dependencies=["login"],
        tags=["app", "settings"],
    ),
}


def get_module(name: str) -> ModuleDefinition:
    if name not in MODULES:
        raise KeyError(f"Unknown module: {name}")
    return MODULES[name]


def list_modules(*, enabled_only: bool = True) -> List[ModuleDefinition]:
    modules = list(MODULES.values())
    if enabled_only:
        modules = [module for module in modules if module.enabled]
    return sorted(modules, key=lambda item: item.execution_priority)


def get_module_paths(module_names: List[str]) -> List[str]:
    """Flatten test paths for the given module names in order."""

    paths: List[str] = []
    for name in module_names:
        module = get_module(name)
        for path in module.test_paths:
            if path not in paths:
                paths.append(path)
    return paths
