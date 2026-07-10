"""
Execution-level analytics aggregation for enterprise reporting dashboards.

Consolidates recovery, retry, and failure statistics into summary JSON files
under ``reports/executions/<timestamp>/summary/``.
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from utils.failure_analyzer import FailureAnalyticsStore
from utils.logger import EXECUTION_DIR, get_performance_tracker
from utils.retry_manager import get_retry_analytics

_SUMMARY_DIR = EXECUTION_DIR / "summary"
_EXECUTION_SUMMARY_FILE = _SUMMARY_DIR / "execution_summary.json"
_FRAMEWORK_ANALYTICS_FILE = _SUMMARY_DIR / "framework_analytics.json"


def _read_json(path: Path) -> Optional[Dict[str, Any]]:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _collect_recovery_statistics() -> Dict[str, Any]:
    recovery_dir = EXECUTION_DIR / "recovery" / "summaries"
    if not recovery_dir.exists():
        return {
            "total_recovery_runs": 0,
            "recovered": 0,
            "failed": 0,
            "recovery_reasons": [],
        }

    reports: List[Dict[str, Any]] = []
    for path in sorted(recovery_dir.glob("recovery_summary_*.json")):
        if path.name.endswith("_latest.json"):
            continue
        payload = _read_json(path)
        if payload:
            reports.append(payload)

    recovered = sum(1 for item in reports if item.get("recovered"))
    failed = sum(1 for item in reports if not item.get("recovered"))
    reason_counter = Counter(
        item.get("reason", "UNKNOWN") for item in reports if item.get("reason")
    )

    return {
        "total_recovery_runs": len(reports),
        "recovered": recovered,
        "failed": failed,
        "recovery_reasons": [
            {"reason": reason, "count": count}
            for reason, count in reason_counter.most_common()
        ],
    }


def _collect_retry_statistics() -> Dict[str, Any]:
    analytics = get_retry_analytics().build_analytics()
    latest = _read_json(EXECUTION_DIR / "retry" / "summaries" / "retry_analytics_summary_latest.json")
    return {
        "total_operations": analytics.get("total_operations", 0),
        "total_retries": analytics.get("total_retries", 0),
        "successful_after_retry": analytics.get("successful_after_retry", 0),
        "failed_operations": analytics.get("failed_operations", 0),
        "average_retry_count": analytics.get("average_retry_count", 0.0),
        "latest_snapshot": latest or {},
    }


def _collect_failure_statistics() -> Dict[str, Any]:
    return FailureAnalyticsStore.build_statistics()


def generate_execution_summaries(
    *,
    passed: int,
    failed: int,
    skipped: int,
) -> Dict[str, str]:
    """
    Generate ``execution_summary.json`` and ``framework_analytics.json``.

    Returns a mapping of summary name to absolute file path.
    """

    _SUMMARY_DIR.mkdir(parents=True, exist_ok=True)
    perf = get_performance_tracker().build_performance_summary()
    total = passed + failed + skipped
    pass_rate = round((passed / total) * 100, 2) if total else 0.0

    execution_summary = {
        "run_id": EXECUTION_DIR.name,
        "total_tests": total,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "pass_rate": pass_rate,
        "execution_duration": perf.get("session_duration_seconds", 0.0),
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    _EXECUTION_SUMMARY_FILE.write_text(
        json.dumps(execution_summary, indent=2),
        encoding="utf-8",
    )

    recovery_stats = _collect_recovery_statistics()
    retry_stats = _collect_retry_statistics()
    failure_stats = _collect_failure_statistics()

    framework_analytics = {
        "run_id": EXECUTION_DIR.name,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "recovery_statistics": recovery_stats,
        "retry_statistics": retry_stats,
        "failure_statistics": failure_stats,
        "top_failure_types": failure_stats.get("top_failure_types", []),
        "recovery_reasons": recovery_stats.get("recovery_reasons", []),
        "average_retry_count": retry_stats.get("average_retry_count", 0.0),
    }
    _FRAMEWORK_ANALYTICS_FILE.write_text(
        json.dumps(framework_analytics, indent=2),
        encoding="utf-8",
    )

    try:
        import allure

        allure.attach(
            json.dumps(framework_analytics, indent=2),
            name="framework_analytics",
            attachment_type=allure.attachment_type.JSON,
        )
        allure.attach(
            json.dumps(execution_summary, indent=2),
            name="execution_summary",
            attachment_type=allure.attachment_type.JSON,
        )
    except Exception:
        pass

    return {
        "execution_summary": str(_EXECUTION_SUMMARY_FILE.resolve()),
        "framework_analytics": str(_FRAMEWORK_ANALYTICS_FILE.resolve()),
    }
