"""
Backward-compatible suite path mapping.

Legacy consumers (e.g. ``run_tests.py``) import ``SUITES`` from this module.
Enterprise execution uses :mod:`config.execution_config` and
:class:`utils.suite_manager.SuiteManager`.
"""

from config.execution_config import get_legacy_suites_dict

SUITES = get_legacy_suites_dict()
