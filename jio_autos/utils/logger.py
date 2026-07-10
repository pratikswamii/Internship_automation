"""
Enterprise observability framework for the Jio Autos automation suite.

Provides structured, color-coded console output, per-execution file logs,
an HTML log dashboard, performance analytics hooks, and full backward
compatibility with the original ``get_logger``, ``step``, ``success``,
``warning_step``, and ``failure`` helpers.
"""

from __future__ import annotations

import json
import logging
import sys
import traceback
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterator, Optional

from utils.html_log_handler import HTMLLogDashboard, HTMLLogHandler
from utils.performance_tracker import get_performance_tracker

# ---------------------------------------------------------------------------
# Execution-scoped paths
# ---------------------------------------------------------------------------
EXECUTION_TIMESTAMP = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

REPORTS_ROOT = Path("reports")
EXECUTION_DIR = REPORTS_ROOT / "executions" / EXECUTION_TIMESTAMP
LOG_DIR = EXECUTION_DIR / "logs"
LOG_FILE = LOG_DIR / "execution.log"
HTML_LOG_FILE = LOG_DIR / "execution.html"
EXECUTION_SUMMARY_FILE = EXECUTION_DIR / "execution_summary.json"

_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
_PLAIN_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"

_CONFIGURED = False
_OBSERVABILITY: Optional["EnterpriseObservability"] = None

_nested_suppress: ContextVar[int] = ContextVar("nested_suppress", default=0)


# ---------------------------------------------------------------------------
# Semantic log categories
# ---------------------------------------------------------------------------
class LogCategory:
    TEST_START = "TEST_START"
    TEST_END = "TEST_END"
    STEP = "STEP"
    ACTION = "ACTION"
    PASS = "PASS"
    FAIL = "FAIL"
    WARNING = "WARNING"
    WAIT = "WAIT"
    DEVICE = "DEVICE"
    NAVIGATION = "NAVIGATION"
    VALIDATION = "VALIDATION"
    SCREENSHOT = "SCREENSHOT"
    RETRY = "RETRY"
    PERFORMANCE = "PERFORMANCE"
    EXCEPTION = "EXCEPTION"
    APP = "APP"
    API_REQUEST = "API_REQUEST"
    API_RESPONSE = "API_RESPONSE"


CATEGORY_ICONS: Dict[str, str] = {
    LogCategory.TEST_START: "🧪",
    LogCategory.TEST_END: "🏁",
    LogCategory.STEP: "📋",
    LogCategory.ACTION: "✍️",
    LogCategory.PASS: "✅",
    LogCategory.FAIL: "❌",
    LogCategory.WARNING: "⚠️",
    LogCategory.WAIT: "⏳",
    LogCategory.DEVICE: "📱",
    LogCategory.NAVIGATION: "🧭",
    LogCategory.VALIDATION: "📊",
    LogCategory.SCREENSHOT: "📸",
    LogCategory.RETRY: "🔁",
    LogCategory.PERFORMANCE: "⚡",
    LogCategory.EXCEPTION: "💥",
    LogCategory.APP: "🚀",
    LogCategory.API_REQUEST: "📤",
    LogCategory.API_RESPONSE: "📥",
}


# ---------------------------------------------------------------------------
# ANSI colour palette
# ---------------------------------------------------------------------------
class _Ansi:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    BRIGHT_WHITE = "\033[97m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_RED = "\033[91m"
    YELLOW = "\033[93m"
    CYAN = "\033[96m"
    BLUE = "\033[94m"
    LIGHT_YELLOW = "\033[38;5;229m"
    MAGENTA = "\033[95m"
    LIGHT_MAGENTA = "\033[38;5;213m"
    LIGHT_CYAN = "\033[96m"
    GREEN = "\033[32m"
    PURPLE = "\033[38;5;141m"
    LIGHT_BLUE = "\033[38;5;117m"
    ORANGE = "\033[38;5;208m"


CATEGORY_COLORS: Dict[str, str] = {
    LogCategory.TEST_START: _Ansi.BRIGHT_WHITE,
    LogCategory.TEST_END: _Ansi.BRIGHT_WHITE,
    LogCategory.PASS: _Ansi.BRIGHT_GREEN,
    LogCategory.FAIL: _Ansi.BRIGHT_RED,
    LogCategory.WARNING: _Ansi.YELLOW,
    LogCategory.STEP: _Ansi.CYAN,
    LogCategory.ACTION: _Ansi.BLUE,
    LogCategory.WAIT: _Ansi.LIGHT_YELLOW,
    LogCategory.DEVICE: _Ansi.MAGENTA,
    LogCategory.APP: _Ansi.LIGHT_MAGENTA,
    LogCategory.NAVIGATION: _Ansi.LIGHT_CYAN,
    LogCategory.VALIDATION: _Ansi.GREEN,
    LogCategory.SCREENSHOT: _Ansi.PURPLE,
    LogCategory.PERFORMANCE: _Ansi.LIGHT_BLUE,
    LogCategory.RETRY: _Ansi.ORANGE,
    LogCategory.EXCEPTION: _Ansi.BRIGHT_RED,
    LogCategory.API_REQUEST: _Ansi.BLUE,
    LogCategory.API_RESPONSE: _Ansi.BLUE,
}


def _enable_windows_ansi() -> None:
    if sys.platform != "win32":
        return
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        pass


def _colorize(text: str, color: str, *, bold: bool = False) -> str:
    if not sys.stdout.isatty():
        return text
    prefix = f"{_Ansi.BOLD}{color}" if bold else color
    return f"{prefix}{text}{_Ansi.RESET}"


def _box_header(title: str, color: str = _Ansi.BRIGHT_WHITE) -> str:
    inner = f" {title} "
    width = 54
    pad = width - len(inner)
    left = pad // 2
    right = pad - left
    line = "═" * width
    return (
        f"\n{color}╔{line}╗{ _Ansi.RESET}\n"
        f"{color}║{' ' * left}{_Ansi.BOLD}{inner}{_Ansi.RESET}{color}{' ' * right}║{ _Ansi.RESET}\n"
        f"{color}╚{line}╝{ _Ansi.RESET}"
    )


# ---------------------------------------------------------------------------
# Structured logging record helpers
# ---------------------------------------------------------------------------
class _CategoryLogRecord(logging.LogRecord):
    pass


def _emit_log(
    level: int,
    category: str,
    message: str,
    module: str = "framework",
    duration: Optional[float] = None,
    metadata: Optional[Dict[str, Any]] = None,
) -> None:
    logger = logging.getLogger(module)
    extra = {
        "log_category": category,
        "duration": duration,
        "metadata": metadata,
    }
    logger.log(level, message, extra=extra)


# ---------------------------------------------------------------------------
# Enterprise observability singleton
# ---------------------------------------------------------------------------
class EnterpriseObservability:
    """Central observability engine — formatting, categories, analytics."""

    def __init__(self, dashboard: HTMLLogDashboard) -> None:
        self.dashboard = dashboard
        self._perf = get_performance_tracker()
        self._current_test: Optional[str] = None

    @property
    def current_test(self) -> Optional[str]:
        return self._current_test

    def set_current_test(self, nodeid: str) -> None:
        self._current_test = nodeid

    def _should_emit(self) -> bool:
        return _nested_suppress.get() == 0

    @contextmanager
    def suppress_nested(self) -> Iterator[None]:
        token = _nested_suppress.set(_nested_suppress.get() + 1)
        try:
            yield
        finally:
            _nested_suppress.reset(token)

    def _format_block(
        self,
        category: str,
        title: str,
        body: str,
        *,
        duration: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None,
        module: str = "framework",
        level: int = logging.INFO,
    ) -> None:
        if not self._should_emit():
            return

        icon = CATEGORY_ICONS.get(category, "")
        plain_lines = [f"{icon} {category}", title]
        if body:
            plain_lines.append(body)
        if duration is not None:
            plain_lines.append(f"Duration: {duration:.3f}s")
        if metadata:
            for key, value in metadata.items():
                label = str(key).replace("_", " ").title()
                plain_lines.append(f"{label:<16}: {value}")

        plain_message = "\n".join(plain_lines)
        _emit_log(
            level,
            category,
            plain_message,
            module=module,
            duration=duration,
            metadata=metadata,
        )

    # ----- Public category methods -----

    def log_test_start(self, tc_id: str, title: str, module: str = "framework") -> None:
        self._format_block(
            LogCategory.TEST_START,
            f"{tc_id}\n{title}",
            "",
            module=module,
        )

    def log_test_end(self, tc_id: str, outcome: str, module: str = "framework") -> None:
        self._format_block(
            LogCategory.TEST_END,
            f"{tc_id} {outcome}",
            "",
            module=module,
        )

    def log_step(self, message: str, module: str = "framework") -> None:
        self._format_block(LogCategory.STEP, message, "", module=module)

    def log_action(
        self,
        message: str,
        *,
        module: str = "framework",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        self._format_block(LogCategory.ACTION, message, "", module=module, metadata=metadata)

    def log_pass(self, message: str, module: str = "framework") -> None:
        self._format_block(LogCategory.PASS, message, "", module=module)

    def log_fail(
        self,
        message: str,
        *,
        module: str = "framework",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        self._format_block(
            LogCategory.FAIL,
            message,
            "",
            module=module,
            metadata=metadata,
            level=logging.ERROR,
        )

    def log_warning(self, message: str, module: str = "framework") -> None:
        self._format_block(
            LogCategory.WARNING,
            message,
            "",
            module=module,
            level=logging.WARNING,
        )

    def log_wait(
        self,
        message: str,
        *,
        module: str = "framework",
        metadata: Optional[Dict[str, Any]] = None,
        duration: Optional[float] = None,
    ) -> None:
        self._format_block(
            LogCategory.WAIT,
            message,
            "",
            module=module,
            metadata=metadata,
            duration=duration,
        )

    def log_device(self, info: Dict[str, Any], module: str = "framework") -> None:
        body = "\n".join(
            f"{k.replace('_', ' ').title():<16}: {v}"
            for k, v in info.items()
            if k != "collected_at"
        )
        self._format_block(
            LogCategory.DEVICE,
            "Device Metadata",
            body,
            module=module,
            metadata=info,
        )

    def log_navigation(self, message: str, module: str = "framework") -> None:
        self._format_block(LogCategory.NAVIGATION, message, "", module=module)

    def log_validation(self, message: str, module: str = "framework") -> None:
        self._format_block(LogCategory.VALIDATION, message, "", module=module)

    def log_app(self, message: str, module: str = "framework") -> None:
        self._format_block(LogCategory.APP, message, "", module=module)

    def log_screenshot(
        self,
        file_name: str,
        file_path: str,
        *,
        module: str = "framework",
        attach_allure: bool = True,
    ) -> None:
        metadata = {
            "file_name": file_name,
            "file_path": file_path,
            "timestamp": datetime.now().strftime(_DATE_FORMAT),
        }
        self._format_block(
            LogCategory.SCREENSHOT,
            file_name,
            f"Path: {file_path}",
            module=module,
            metadata=metadata,
        )
        if attach_allure:
            try:
                import allure

                path = Path(file_path)
                if path.exists():
                    allure.attach.file(
                        str(path),
                        name=f"screenshot_{file_name}",
                        attachment_type=allure.attachment_type.PNG,
                    )
            except Exception:
                pass

    def log_retry(
        self,
        action: str,
        attempt: int,
        failure_cause: str,
        recovery_result: str,
        module: str = "framework",
    ) -> None:
        self._perf.record_retry(action, attempt, failure_cause, recovery_result)
        self._format_block(
            LogCategory.RETRY,
            f"Retry {attempt} — {action}",
            f"Cause: {failure_cause}\nResult: {recovery_result}",
            module=module,
            metadata={
                "attempt": attempt,
                "failure_cause": failure_cause,
                "recovery_result": recovery_result,
            },
        )

    def log_performance(
        self,
        action: str,
        duration: float,
        *,
        module: str = "framework",
    ) -> None:
        stats = self._perf.record_action(action, duration)
        body = f"Action: {action}\nDuration: {duration:.3f}s"
        if stats.get("average_duration") is not None:
            body += f"\nAverage Duration: {stats['average_duration']:.3f}s"
        if stats.get("is_slow"):
            body += "\nWARNING: Slow operation detected"
            self.log_warning(
                f"Slow operation: {action} took {duration:.3f}s "
                f"(threshold {stats['threshold']}s)",
                module=module,
            )
        self._format_block(
            LogCategory.PERFORMANCE,
            action,
            body,
            module=module,
            duration=duration,
            metadata=stats,
        )

    def log_exception(
        self,
        message: str,
        exc: BaseException,
        *,
        module: str = "framework",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        stack = traceback.format_exc()
        body = (
            f"Exception Type   : {type(exc).__name__}\n"
            f"Exception Message: {exc}\n"
            f"Stack Trace:\n{stack}"
        )
        merged = dict(metadata or {})
        merged["exception_type"] = type(exc).__name__
        merged["exception_message"] = str(exc)
        self._format_block(
            LogCategory.EXCEPTION,
            message,
            body,
            module=module,
            metadata=merged,
            level=logging.ERROR,
        )

    def log_failure_diagnostics(
        self,
        *,
        test_name: str,
        exception_type: str,
        exception_message: str,
        failed_locator: str = "",
        current_activity: str = "",
        current_package: str = "",
        screenshot_path: str = "",
        stack_trace: str = "",
        module: str = "framework",
    ) -> None:
        body = (
            f"Test Name          : {test_name}\n"
            f"Exception Type     : {exception_type}\n"
            f"Exception Message  : {exception_message}\n"
            f"Failed Locator     : {failed_locator or 'N/A'}\n"
            f"Current Activity   : {current_activity or 'N/A'}\n"
            f"Current Package    : {current_package or 'N/A'}\n"
            f"Screenshot Path    : {screenshot_path or 'N/A'}\n"
            f"Stack Trace:\n{stack_trace or 'N/A'}"
        )
        self._format_block(
            LogCategory.FAIL,
            "FAILURE DIAGNOSTICS",
            body,
            module=module,
            level=logging.ERROR,
            metadata={
                "test_name": test_name,
                "exception_type": exception_type,
                "exception_message": exception_message,
                "screenshot_path": screenshot_path,
            },
        )
        try:
            import allure

            allure.attach(
                body,
                name="failure_diagnostics",
                attachment_type=allure.attachment_type.TEXT,
            )
            if screenshot_path and Path(screenshot_path).exists():
                allure.attach.file(
                    screenshot_path,
                    name="failure_screenshot",
                    attachment_type=allure.attachment_type.PNG,
                )
        except Exception:
            pass

    def finalize_execution_summary(
        self,
        *,
        passed: int,
        failed: int,
        skipped: int,
    ) -> Dict[str, Any]:
        perf = self._perf.build_performance_summary()
        total = passed + failed + skipped
        pass_rate = round((passed / total) * 100, 2) if total else 0.0

        summary = {
            "run_id": EXECUTION_TIMESTAMP,
            "total_tests": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "pass_rate_percent": pass_rate,
            "execution_duration_seconds": perf["session_duration_seconds"],
            "average_test_duration_seconds": perf["average_test_duration_seconds"],
            "slowest_test": perf["slowest_test"],
            "fastest_test": perf["fastest_test"],
            "performance": perf["action_stats"],
            "retries": perf["retries"],
            "generated_at": datetime.now().strftime(_DATE_FORMAT),
        }

        EXECUTION_DIR.mkdir(parents=True, exist_ok=True)
        with open(EXECUTION_SUMMARY_FILE, "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=2, ensure_ascii=False)

        dashboard_summary = {
            "Run ID": EXECUTION_TIMESTAMP,
            "Total Tests": total,
            "Passed": passed,
            "Failed": failed,
            "Skipped": skipped,
            "Pass Rate": f"{pass_rate}%",
            "Duration": f"{perf['session_duration_seconds']}s",
        }
        self.dashboard.finalize(summary=dashboard_summary)

        block = (
            "\n" + "=" * 53 + "\n"
            "EXECUTION SUMMARY\n"
            + "=" * 53 + "\n"
            f"Total Tests              : {total}\n"
            f"Passed                   : {passed}\n"
            f"Failed                   : {failed}\n"
            f"Skipped                  : {skipped}\n"
            f"Pass Rate                : {pass_rate}%\n"
            f"Execution Duration       : {perf['session_duration_seconds']}s\n"
        )
        if perf["average_test_duration_seconds"] is not None:
            block += f"Average Test Duration    : {perf['average_test_duration_seconds']}s\n"
        if perf["slowest_test"]:
            block += (
                f"Slowest Test             : "
                f"{perf['slowest_test']['name']} "
                f"({perf['slowest_test']['duration_seconds']}s)\n"
            )
        if perf["fastest_test"]:
            block += (
                f"Fastest Test             : "
                f"{perf['fastest_test']['name']} "
                f"({perf['fastest_test']['duration_seconds']}s)\n"
            )
        block += "=" * 53

        _emit_log(logging.INFO, LogCategory.PERFORMANCE, block, module="framework")

        try:
            import allure

            allure.attach(
                json.dumps(summary, indent=2),
                name="execution_summary",
                attachment_type=allure.attachment_type.JSON,
            )
            if HTML_LOG_FILE.exists():
                allure.attach.file(
                    str(HTML_LOG_FILE),
                    name="execution_log_dashboard",
                    attachment_type=allure.attachment_type.HTML,
                )
            if EXECUTION_SUMMARY_FILE.exists():
                allure.attach.file(
                    str(EXECUTION_SUMMARY_FILE),
                    name="execution_summary_json",
                    attachment_type=allure.attachment_type.JSON,
                )
        except Exception:
            pass

        return summary


# ---------------------------------------------------------------------------
# Logging handlers / formatters
# ---------------------------------------------------------------------------
class _ColoredConsoleFormatter(logging.Formatter):
    LEVEL_COLORS = {
        logging.DEBUG: _Ansi.LIGHT_BLUE,
        logging.INFO: "",
        logging.WARNING: _Ansi.YELLOW,
        logging.ERROR: _Ansi.BRIGHT_RED,
        logging.CRITICAL: _Ansi.BRIGHT_RED,
    }

    def format(self, record: logging.LogRecord) -> str:
        category = getattr(record, "log_category", None)
        if category and category in CATEGORY_COLORS:
            color = CATEGORY_COLORS[category]
            header = ""
            if category in (LogCategory.TEST_START, LogCategory.TEST_END):
                header = _box_header(category, color=color)
            msg = record.getMessage()
            if header:
                return f"{header}\n{_colorize(msg, color, bold=True)}"
            return _colorize(msg, color, bold=(category in (LogCategory.PASS, LogCategory.FAIL)))

        msg = super().format(record)
        color = self.LEVEL_COLORS.get(record.levelno, "")
        if color and sys.stdout.isatty():
            return f"{color}{msg}{_Ansi.RESET}"
        return msg


class _StructuredFileFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        category = getattr(record, "log_category", "INFO")
        duration = getattr(record, "duration", None)
        base = (
            f"{self.formatTime(record, self.datefmt)} | "
            f"{record.levelname:<8} | "
            f"[{category}] | "
            f"{record.name} | "
        )
        if duration is not None:
            base += f"[{duration:.3f}s] | "
        return base + record.getMessage()


# ---------------------------------------------------------------------------
# Public API — configuration
# ---------------------------------------------------------------------------
def _ensure_dirs() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def get_observability() -> EnterpriseObservability:
    global _OBSERVABILITY
    if _OBSERVABILITY is None:
        dashboard = HTMLLogDashboard(HTML_LOG_FILE)
        _OBSERVABILITY = EnterpriseObservability(dashboard)
    return _OBSERVABILITY


def _install_log_record_factory() -> None:
    """Ensure custom ``extra`` fields survive on LogRecord instances."""
    original = logging.getLogRecordFactory()

    def factory(*args, **kwargs):
        record = original(*args, **kwargs)
        extra = kwargs.get("extra") or {}
        for key in ("log_category", "duration", "metadata"):
            if key in extra:
                setattr(record, key, extra[key])
        return record

    logging.setLogRecordFactory(factory)


def configure_logging(level: int = logging.INFO) -> Path:
    """Configure console, file, and HTML log handlers once per execution."""
    global _CONFIGURED

    _enable_windows_ansi()
    _ensure_dirs()
    _install_log_record_factory()
    get_observability()

    root = logging.getLogger()
    if _CONFIGURED:
        return LOG_FILE

    root.setLevel(level)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(
        _ColoredConsoleFormatter(_PLAIN_FORMAT, datefmt=_DATE_FORMAT)
    )

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(level)
    file_handler.setFormatter(
        _StructuredFileFormatter(_PLAIN_FORMAT, datefmt=_DATE_FORMAT)
    )

    html_handler = HTMLLogHandler(get_observability().dashboard)
    html_handler.setLevel(level)

    root.handlers = [
        h for h in root.handlers
        if not isinstance(h, (logging.FileHandler, logging.StreamHandler, HTMLLogHandler))
    ]
    root.addHandler(console_handler)
    root.addHandler(file_handler)
    root.addHandler(html_handler)

    _CONFIGURED = True
    return LOG_FILE


def get_logger(name: str) -> logging.Logger:
    """Return a named logger (backward compatible)."""
    configure_logging()
    child = logging.getLogger(name)
    child.setLevel(logging.INFO)
    child.propagate = True
    return child


# ---------------------------------------------------------------------------
# Backward-compatible framework log helpers
# ---------------------------------------------------------------------------
def step(logger: logging.Logger, message: str) -> None:
    module = logger.name if logger else "framework"
    get_observability().log_step(message, module=module)


def success(logger: logging.Logger, message: str) -> None:
    module = logger.name if logger else "framework"
    get_observability().log_pass(message, module=module)


def warning_step(logger: logging.Logger, message: str) -> None:
    module = logger.name if logger else "framework"
    get_observability().log_warning(message, module=module)


def failure(logger: logging.Logger, message: str) -> None:
    module = logger.name if logger else "framework"
    get_observability().log_fail(message, module=module)
