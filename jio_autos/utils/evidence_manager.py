"""
Centralized evidence capture for the Jio Home mobile automation suite.

Stores screenshots and page sources under ``reports/executions/<timestamp>/evidence/``
with deduplication and automatic Allure / HTML dashboard attachment.
"""

from __future__ import annotations

import hashlib
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Set

from utils.logger import EXECUTION_DIR, get_observability

_MODULE = "evidence_manager"
_EVIDENCE_ROOT = EXECUTION_DIR / "evidence"

_VALID_CATEGORIES = frozenset(
    {"failure", "recovery", "warning", "final_state"}
)


class EvidenceManager:
    """Capture and persist test evidence with deduplication."""

    _captured_hashes: Set[str] = set()

    def __init__(self, driver, *, module: str = _MODULE) -> None:
        self.driver = driver
        self.module = module
        self._obs = get_observability()

    def capture_screenshot(
        self,
        label: str,
        *,
        category: str = "failure",
    ) -> str:
        """Capture a categorized screenshot unless an identical capture exists."""

        category = self._normalize_category(category)
        directory = _EVIDENCE_ROOT / category / "screenshots"
        directory.mkdir(parents=True, exist_ok=True)

        safe_label = self._safe_label(label)
        ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = directory / f"{category.upper()}_{safe_label}_{ts}.png"

        dedupe_key = f"{category}:screenshot:{safe_label}"
        if self._is_duplicate(dedupe_key):
            return ""

        try:
            self.driver.save_screenshot(str(path))
            resolved = str(path.resolve())
            self._mark_captured(dedupe_key)
            self._attach_evidence(path.name, resolved, category=category)
            return resolved
        except Exception as exc:
            self._obs.log_warning(
                f"Evidence screenshot skipped: {exc}",
                module=self.module,
            )
            return ""

    def capture_page_source(
        self,
        label: str,
        *,
        category: str = "failure",
    ) -> str:
        """Capture the current page source XML."""

        category = self._normalize_category(category)
        directory = _EVIDENCE_ROOT / category / "page_source"
        directory.mkdir(parents=True, exist_ok=True)

        safe_label = self._safe_label(label)
        ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = directory / f"{category.upper()}_{safe_label}_{ts}.xml"

        dedupe_key = f"{category}:page_source:{safe_label}"
        if self._is_duplicate(dedupe_key):
            return ""

        try:
            source = self.driver.page_source
            path.write_text(source, encoding="utf-8")
            resolved = str(path.resolve())
            self._mark_captured(dedupe_key)
            self._attach_page_source(path.name, resolved)
            return resolved
        except Exception as exc:
            self._obs.log_warning(
                f"Evidence page source skipped: {exc}",
                module=self.module,
            )
            return ""

    def capture_diagnostics(
        self,
        label: str,
        *,
        category: str = "failure",
        include_page_source: bool = True,
        cooldown_seconds: float = 0.5,
    ) -> Dict[str, str]:
        """Capture screenshot and optional page source as a diagnostic bundle."""

        if cooldown_seconds > 0:
            time.sleep(cooldown_seconds)

        screenshot_path = self.capture_screenshot(label, category=category)
        page_source_path = ""
        if include_page_source:
            page_source_path = self.capture_page_source(label, category=category)

        return {
            "screenshot_path": screenshot_path,
            "page_source_path": page_source_path,
        }

    @classmethod
    def reset_duplicates(cls) -> None:
        """Clear deduplication cache (typically per test)."""

        cls._captured_hashes.clear()

    def _attach_evidence(self, file_name: str, file_path: str, *, category: str) -> None:
        self._obs.log_screenshot(
            file_name,
            file_path,
            module=self.module,
            attach_allure=True,
        )
        self._obs.log_validation(
            f"Evidence captured [{category}] — {file_name}",
            module=self.module,
        )

    def _attach_page_source(self, file_name: str, file_path: str) -> None:
        try:
            import allure

            if Path(file_path).exists():
                allure.attach.file(
                    file_path,
                    name=f"page_source_{file_name}",
                    attachment_type=allure.attachment_type.XML,
                )
        except Exception:
            pass

    @classmethod
    def _is_duplicate(cls, dedupe_key: str) -> bool:
        digest = hashlib.md5(dedupe_key.encode("utf-8")).hexdigest()
        return digest in cls._captured_hashes

    @classmethod
    def _mark_captured(cls, dedupe_key: str) -> None:
        digest = hashlib.md5(dedupe_key.encode("utf-8")).hexdigest()
        cls._captured_hashes.add(digest)

    @staticmethod
    def _normalize_category(category: str) -> str:
        normalized = (category or "failure").strip().lower()
        if normalized not in _VALID_CATEGORIES:
            return "failure"
        return normalized

    @staticmethod
    def _safe_label(label: str) -> str:
        safe = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in label)
        return safe[:60] or "evidence"
