"""
Enterprise retry architecture for the Jio Home automation suite.

Provides configurable fixed and exponential-backoff retry policies with full
observability telemetry, session-level analytics, and dashboard-ready JSON
summaries.

Opt-in only — existing ``BasePage`` wait methods and ``RetryUtils`` are
unchanged.
"""

from __future__ import annotations

import json
import statistics
import threading
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, TypeVar

from config.config import (
    RETRY_BACKOFF_MULTIPLIER,
    RETRY_DEFAULT_INTERVAL,
    RETRY_DEFAULT_MAX_RETRIES,
    RETRY_EXPONENTIAL_BACKOFF,
    RETRY_MAX_INTERVAL,
)
from utils.logger import EXECUTION_DIR, get_observability

T = TypeVar("T")
_MODULE = "retry_manager"


class BackoffStrategy(Enum):
    """Retry delay strategy."""

    FIXED = "fixed"
    EXPONENTIAL = "exponential"


@dataclass
class RetryPolicy:
    """
    Configurable retry policy.

    Parameters
    ----------
    max_retries:
        Maximum number of *retry* attempts after the first try
        (total attempts = ``max_retries + 1``).
    interval_seconds:
        Base delay between attempts.
    strategy:
        ``FIXED`` or ``EXPONENTIAL`` backoff.
    backoff_multiplier:
        Multiplier applied per attempt for exponential backoff.
    max_interval_seconds:
        Upper cap for exponential backoff delay.
    """

    max_retries: int = RETRY_DEFAULT_MAX_RETRIES
    interval_seconds: float = RETRY_DEFAULT_INTERVAL
    strategy: BackoffStrategy = BackoffStrategy.FIXED
    backoff_multiplier: float = RETRY_BACKOFF_MULTIPLIER
    max_interval_seconds: float = RETRY_MAX_INTERVAL

    def __post_init__(self) -> None:
        if self.max_retries < 0:
            raise ValueError("max_retries must be >= 0")
        if self.interval_seconds < 0:
            raise ValueError("interval_seconds must be >= 0")

    @property
    def max_attempts(self) -> int:
        return self.max_retries + 1

    @classmethod
    def fixed(
        cls,
        *,
        max_retries: int = RETRY_DEFAULT_MAX_RETRIES,
        interval_seconds: float = RETRY_DEFAULT_INTERVAL,
    ) -> "RetryPolicy":
        return cls(
            max_retries=max_retries,
            interval_seconds=interval_seconds,
            strategy=BackoffStrategy.FIXED,
        )

    @classmethod
    def exponential(
        cls,
        *,
        max_retries: int = RETRY_DEFAULT_MAX_RETRIES,
        interval_seconds: float = RETRY_DEFAULT_INTERVAL,
        backoff_multiplier: float = RETRY_BACKOFF_MULTIPLIER,
        max_interval_seconds: float = RETRY_MAX_INTERVAL,
    ) -> "RetryPolicy":
        return cls(
            max_retries=max_retries,
            interval_seconds=interval_seconds,
            strategy=BackoffStrategy.EXPONENTIAL,
            backoff_multiplier=backoff_multiplier,
            max_interval_seconds=max_interval_seconds,
        )

    @classmethod
    def from_config(cls, **overrides: Any) -> "RetryPolicy":
        """Build a policy from centralized config with optional overrides."""

        strategy = (
            BackoffStrategy.EXPONENTIAL
            if RETRY_EXPONENTIAL_BACKOFF
            else BackoffStrategy.FIXED
        )
        defaults = {
            "max_retries": RETRY_DEFAULT_MAX_RETRIES,
            "interval_seconds": RETRY_DEFAULT_INTERVAL,
            "strategy": strategy,
            "backoff_multiplier": RETRY_BACKOFF_MULTIPLIER,
            "max_interval_seconds": RETRY_MAX_INTERVAL,
        }
        defaults.update(overrides)
        return cls(**defaults)

    def delay_before_attempt(self, attempt_index: int) -> float:
        """
        Compute sleep duration before *attempt_index* (1-based, attempt > 1).

        Attempt 1 never sleeps beforehand.
        """

        if attempt_index <= 1:
            return 0.0

        if self.strategy == BackoffStrategy.FIXED:
            return self.interval_seconds

        exponent = attempt_index - 2
        delay = self.interval_seconds * (self.backoff_multiplier ** exponent)
        return min(delay, self.max_interval_seconds)


@dataclass
class RetryResult:
    """Outcome of a retried operation."""

    success: bool
    action: str
    attempts: int
    retry_count: int
    duration_seconds: float
    value: Any = None
    error: str = ""
    policy: RetryPolicy = field(default_factory=lambda: RetryPolicy.fixed())


@dataclass
class _RetryOperationRecord:
    action: str
    success: bool
    attempts: int
    retry_count: int
    duration_seconds: float
    error: str = ""
    timestamp: str = ""


class RetryAnalyticsStore:
    """Thread-safe session accumulator for retry analytics."""

    _instance: Optional["RetryAnalyticsStore"] = None
    _lock = threading.Lock()

    def __new__(cls) -> "RetryAnalyticsStore":
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self._initialized = True
        self._operations: List[_RetryOperationRecord] = []
        self._data_lock = threading.Lock()
        self._summary_dir = EXECUTION_DIR / "retry" / "summaries"

    def record(self, result: RetryResult) -> None:
        with self._data_lock:
            self._operations.append(
                _RetryOperationRecord(
                    action=result.action,
                    success=result.success,
                    attempts=result.attempts,
                    retry_count=result.retry_count,
                    duration_seconds=round(result.duration_seconds, 3),
                    error=result.error,
                    timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                )
            )

    def build_analytics(self) -> Dict[str, Any]:
        with self._data_lock:
            operations = list(self._operations)

        total_operations = len(operations)
        total_retries = sum(op.retry_count for op in operations)
        successful_after_retry = sum(
            1 for op in operations if op.success and op.retry_count > 0
        )
        failed_operations = sum(1 for op in operations if not op.success)
        retry_counts = [op.retry_count for op in operations]
        average_retry_count = (
            round(statistics.mean(retry_counts), 3) if retry_counts else 0.0
        )

        return {
            "total_operations": total_operations,
            "total_retries": total_retries,
            "successful_after_retry": successful_after_retry,
            "failed_operations": failed_operations,
            "average_retry_count": average_retry_count,
        }

    def persist_summary(self) -> str:
        analytics = self.build_analytics()
        with self._data_lock:
            operations = [asdict(op) for op in self._operations]

        ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        payload = {
            "session_id": EXECUTION_DIR.name,
            "timestamp": ts,
            "analytics": analytics,
            "operations": operations,
        }

        self._summary_dir.mkdir(parents=True, exist_ok=True)
        path = self._summary_dir / f"retry_analytics_summary_{ts}.json"
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

        latest = self._summary_dir / "retry_analytics_summary_latest.json"
        latest.write_text(json.dumps(payload, indent=2), encoding="utf-8")

        return str(path.resolve())


def get_retry_analytics() -> RetryAnalyticsStore:
    return RetryAnalyticsStore()


def retry_action(
    action: Callable[[], T],
    *,
    policy: Optional[RetryPolicy] = None,
    action_name: str = "retry_action",
    module: str = _MODULE,
    metadata: Optional[Dict[str, Any]] = None,
    reraise: bool = False,
) -> RetryResult:
    """
    Execute *action* with retries on exception.

    Returns a :class:`RetryResult`. Re-raises the last exception when
    *reraise* is ``True`` and all attempts are exhausted.
    """

    resolved_policy = policy or RetryPolicy.from_config()
    return _execute_with_retries(
        action=action,
        policy=resolved_policy,
        action_name=action_name,
        module=module,
        metadata=metadata,
        reraise=reraise,
    )


def retry_until_success(
    condition: Callable[[], T],
    *,
    policy: Optional[RetryPolicy] = None,
    action_name: str = "retry_until_success",
    module: str = _MODULE,
    metadata: Optional[Dict[str, Any]] = None,
    reraise: bool = False,
    treat_falsy_as_failure: bool = False,
) -> RetryResult:
    """
    Retry until *condition* completes without exception.

    When *treat_falsy_as_failure* is ``True``, a falsy return value is treated
    as a retryable failure (compatible with boolean guard patterns).
    """

    resolved_policy = policy or RetryPolicy.from_config()

    def _wrapped() -> T:
        value = condition()
        if treat_falsy_as_failure and not value:
            raise ValueError("Condition returned falsy value")
        return value

    return _execute_with_retries(
        action=_wrapped,
        policy=resolved_policy,
        action_name=action_name,
        module=module,
        metadata=metadata,
        reraise=reraise,
    )


def _execute_with_retries(
    *,
    action: Callable[[], T],
    policy: RetryPolicy,
    action_name: str,
    module: str,
    metadata: Optional[Dict[str, Any]],
    reraise: bool,
) -> RetryResult:
    obs = get_observability()
    analytics = get_retry_analytics()
    start = time.perf_counter()
    last_error = ""
    last_exception: Optional[BaseException] = None
    value: Any = None

    obs.log_step(
        f"Retry sequence started — {action_name}",
        module=module,
    )
    obs.log_action(
        action_name,
        module=module,
        metadata={
            **(metadata or {}),
            "max_retries": policy.max_retries,
            "max_attempts": policy.max_attempts,
            "strategy": policy.strategy.value,
            "interval_seconds": policy.interval_seconds,
        },
    )

    for attempt in range(1, policy.max_attempts + 1):
        if attempt > 1:
            delay = policy.delay_before_attempt(attempt)
            if delay > 0:
                time.sleep(delay)

        try:
            value = action()

            duration = time.perf_counter() - start
            retry_count = attempt - 1

            obs.log_pass(
                f"{action_name} succeeded on attempt {attempt}/{policy.max_attempts}",
                module=module,
            )
            obs.log_performance(action_name, duration, module=module)

            result = RetryResult(
                success=True,
                action=action_name,
                attempts=attempt,
                retry_count=retry_count,
                duration_seconds=round(duration, 3),
                value=value,
                policy=policy,
            )
            analytics.record(result)
            summary_path = analytics.persist_summary()
            obs.log_validation(
                _format_operation_summary(result, summary_path),
                module=module,
            )
            return result

        except Exception as exc:
            last_exception = exc
            last_error = str(exc)
            recovery = (
                "retry"
                if attempt < policy.max_attempts
                else "exhausted"
            )

            obs.log_retry(
                action=action_name,
                attempt=attempt,
                failure_cause=last_error,
                recovery_result=recovery,
                module=module,
            )

            if attempt >= policy.max_attempts:
                duration = time.perf_counter() - start
                obs.log_fail(
                    f"{action_name} failed after {attempt} attempt(s)",
                    module=module,
                    metadata={"error": last_error},
                )
                obs.log_performance(action_name, duration, module=module)

                result = RetryResult(
                    success=False,
                    action=action_name,
                    attempts=attempt,
                    retry_count=attempt - 1,
                    duration_seconds=round(duration, 3),
                    error=last_error,
                    policy=policy,
                )
                analytics.record(result)
                summary_path = analytics.persist_summary()
                obs.log_validation(
                    _format_operation_summary(result, summary_path),
                    module=module,
                )

                if reraise and last_exception is not None:
                    raise last_exception
                return result

    duration = time.perf_counter() - start
    result = RetryResult(
        success=False,
        action=action_name,
        attempts=policy.max_attempts,
        retry_count=policy.max_retries,
        duration_seconds=round(duration, 3),
        error=last_error or "unknown",
        policy=policy,
    )
    analytics.record(result)
    analytics.persist_summary()
    if reraise and last_exception is not None:
        raise last_exception
    return result


def _format_operation_summary(result: RetryResult, summary_path: str) -> str:
    analytics = get_retry_analytics().build_analytics()
    lines = [
        "=== Retry Operation Summary ===",
        f"Action: {result.action}",
        f"Success: {result.success}",
        f"Attempts: {result.attempts}",
        f"Retry Count: {result.retry_count}",
        f"Duration: {result.duration_seconds:.3f}s",
        f"Strategy: {result.policy.strategy.value}",
        f"Summary: {summary_path}",
        "",
        "=== Session Retry Analytics ===",
        f"Total Operations: {analytics['total_operations']}",
        f"Total Retries: {analytics['total_retries']}",
        f"Successful After Retry: {analytics['successful_after_retry']}",
        f"Failed Operations: {analytics['failed_operations']}",
        f"Average Retry Count: {analytics['average_retry_count']}",
    ]
    if result.error:
        lines.insert(6, f"Error: {result.error}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Wait integration helpers (standalone — used by BasePage opt-in wrappers)
# ---------------------------------------------------------------------------

def retry_wait_for_element(
    page,
    locator,
    timeout: int = 20,
    *,
    policy: Optional[RetryPolicy] = None,
    module: str = _MODULE,
) -> Any:
    """Opt-in retry wrapper around ``BasePage.wait_for_element``."""

    label = page._locator_label(locator)
    result = retry_action(
        lambda: page.wait_for_element(locator, timeout=timeout, _internal=True),
        policy=policy,
        action_name="retry_wait_for_element",
        module=module,
        metadata={"locator": label, "timeout": f"{timeout}s"},
        reraise=True,
    )
    return result.value


def retry_wait_for_clickable(
    page,
    locator,
    timeout: int = 20,
    *,
    policy: Optional[RetryPolicy] = None,
    module: str = _MODULE,
) -> Any:
    """Opt-in retry wrapper around ``BasePage.wait_for_clickable``."""

    label = page._locator_label(locator)
    result = retry_action(
        lambda: page.wait_for_clickable(locator, timeout=timeout, _internal=True),
        policy=policy,
        action_name="retry_wait_for_clickable",
        module=module,
        metadata={"locator": label, "timeout": f"{timeout}s"},
        reraise=True,
    )
    return result.value


def retry_wait_for_visible(
    page,
    locator,
    timeout: int = 20,
    *,
    policy: Optional[RetryPolicy] = None,
    module: str = _MODULE,
) -> Any:
    """Opt-in retry wrapper around visibility wait (internal wait path)."""

    label = page._locator_label(locator)
    result = retry_action(
        lambda: page.wait_for_element(locator, timeout=timeout, _internal=True),
        policy=policy,
        action_name="retry_wait_for_visible",
        module=module,
        metadata={"locator": label, "timeout": f"{timeout}s"},
        reraise=True,
    )
    return result.value
