"""
Performance analytics engine for the Jio Autos automation suite.

Tracks per-action durations, test execution times, retry attempts, and
flags slow operations. Thread-safe for parallel-ready future use.
"""

from __future__ import annotations

import statistics
import threading
import time
from collections import defaultdict
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional


SLOW_OPERATION_THRESHOLD_SECONDS = 5.0
SLOW_WAIT_THRESHOLD_SECONDS = 3.0


@dataclass
class RetryRecord:
    action: str
    attempt: int
    failure_cause: str
    recovery_result: str
    timestamp: str


@dataclass
class TestDurationRecord:
    nodeid: str
    duration_seconds: float
    outcome: str


class PerformanceTracker:
    """Singleton performance monitor for the current execution."""

    _instance: Optional["PerformanceTracker"] = None
    _lock = threading.Lock()

    def __new__(cls) -> "PerformanceTracker":
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self._initialized = True
        self._action_durations: Dict[str, List[float]] = defaultdict(list)
        self._retry_records: List[RetryRecord] = []
        self._test_records: List[TestDurationRecord] = []
        self._session_start: float = time.perf_counter()
        self._data_lock = threading.Lock()

    def reset(self) -> None:
        with self._data_lock:
            self._action_durations.clear()
            self._retry_records.clear()
            self._test_records.clear()
            self._session_start = time.perf_counter()

    def record_action(
        self,
        action: str,
        duration_seconds: float,
        *,
        threshold: Optional[float] = None,
    ) -> Dict[str, Any]:
        with self._data_lock:
            self._action_durations[action].append(duration_seconds)

        avg = self.get_average(action)
        effective_threshold = (
            threshold
            if threshold is not None
            else (
                SLOW_WAIT_THRESHOLD_SECONDS
                if action.upper().startswith("WAIT")
                else SLOW_OPERATION_THRESHOLD_SECONDS
            )
        )
        is_slow = duration_seconds >= effective_threshold

        return {
            "action": action,
            "duration": round(duration_seconds, 3),
            "average_duration": round(avg, 3) if avg is not None else None,
            "is_slow": is_slow,
            "threshold": effective_threshold,
        }

    def get_average(self, action: str) -> Optional[float]:
        with self._data_lock:
            values = self._action_durations.get(action, [])
        if not values:
            return None
        return statistics.mean(values)

    def record_retry(
        self,
        action: str,
        attempt: int,
        failure_cause: str,
        recovery_result: str,
    ) -> None:
        from datetime import datetime

        with self._data_lock:
            self._retry_records.append(
                RetryRecord(
                    action=action,
                    attempt=attempt,
                    failure_cause=failure_cause,
                    recovery_result=recovery_result,
                    timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                )
            )

    def record_test(
        self,
        nodeid: str,
        duration_seconds: float,
        outcome: str,
    ) -> None:
        with self._data_lock:
            self._test_records.append(
                TestDurationRecord(
                    nodeid=nodeid,
                    duration_seconds=duration_seconds,
                    outcome=outcome,
                )
            )

    def get_session_duration(self) -> float:
        return time.perf_counter() - self._session_start

    def build_performance_summary(self) -> Dict[str, Any]:
        with self._data_lock:
            action_stats: Dict[str, Dict[str, Any]] = {}
            for action, durations in self._action_durations.items():
                if not durations:
                    continue
                action_stats[action] = {
                    "count": len(durations),
                    "total_seconds": round(sum(durations), 3),
                    "average_seconds": round(statistics.mean(durations), 3),
                    "min_seconds": round(min(durations), 3),
                    "max_seconds": round(max(durations), 3),
                }

            retries = [asdict(r) for r in self._retry_records]
            tests = [asdict(t) for t in self._test_records]

        slowest_test = None
        fastest_test = None
        if tests:
            slowest = max(tests, key=lambda t: t["duration_seconds"])
            fastest = min(tests, key=lambda t: t["duration_seconds"])
            slowest_test = {
                "name": slowest["nodeid"],
                "duration_seconds": round(slowest["duration_seconds"], 3),
            }
            fastest_test = {
                "name": fastest["nodeid"],
                "duration_seconds": round(fastest["duration_seconds"], 3),
            }

        avg_test_duration = None
        if tests:
            avg_test_duration = round(
                statistics.mean(t["duration_seconds"] for t in tests),
                3,
            )

        return {
            "session_duration_seconds": round(self.get_session_duration(), 3),
            "action_stats": action_stats,
            "retries": retries,
            "test_durations": tests,
            "average_test_duration_seconds": avg_test_duration,
            "slowest_test": slowest_test,
            "fastest_test": fastest_test,
        }


def get_performance_tracker() -> PerformanceTracker:
    return PerformanceTracker()
