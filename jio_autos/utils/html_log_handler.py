"""
HTML Log Dashboard generator for enterprise execution observability.

Produces a self-contained, filterable execution.html log viewer with
color-coded semantic categories, search, and duration columns.
"""

from __future__ import annotations

import html
import json
import logging
import threading
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


CATEGORY_CSS: Dict[str, str] = {
    "TEST_START": "#f8f9fa",
    "TEST_END": "#f8f9fa",
    "STEP": "#e0f7fa",
    "ACTION": "#e3f2fd",
    "PASS": "#e8f5e9",
    "FAIL": "#ffebee",
    "WARNING": "#fff8e1",
    "WAIT": "#fff3e0",
    "DEVICE": "#f3e5f5",
    "NAVIGATION": "#e0f2f1",
    "VALIDATION": "#e8f5e9",
    "SCREENSHOT": "#ede7f6",
    "RETRY": "#ffe0b2",
    "PERFORMANCE": "#e1f5fe",
    "EXCEPTION": "#ffcdd2",
    "APP": "#fce4ec",
    "API_REQUEST": "#e8eaf6",
    "API_RESPONSE": "#e8eaf6",
    "INFO": "#ffffff",
    "ERROR": "#ffebee",
    "WARNING_LOG": "#fff8e1",
}


@dataclass
class LogEntry:
    timestamp: str
    category: str
    module: str
    message: str
    duration: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        if data["metadata"] is None:
            data.pop("metadata")
        if data["duration"] is None:
            data.pop("duration")
        return data


class HTMLLogDashboard:
    """Collects structured log entries and renders execution.html."""

    def __init__(self, output_path: Path) -> None:
        self.output_path = output_path
        self._entries: List[LogEntry] = []
        self._lock = threading.Lock()

    def add_entry(
        self,
        category: str,
        message: str,
        module: str = "",
        duration: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None,
        timestamp: Optional[str] = None,
    ) -> None:
        entry = LogEntry(
            timestamp=timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            category=category,
            module=module,
            message=message,
            duration=duration,
            metadata=metadata,
        )
        with self._lock:
            self._entries.append(entry)

    def get_entries(self) -> List[LogEntry]:
        with self._lock:
            return list(self._entries)

    def finalize(self, summary: Optional[Dict[str, Any]] = None) -> Path:
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        entries = self.get_entries()
        html_content = self._render(entries, summary or {})
        self.output_path.write_text(html_content, encoding="utf-8")
        return self.output_path

    def _render(self, entries: List[LogEntry], summary: Dict[str, Any]) -> str:
        rows = []
        for entry in entries:
            bg = CATEGORY_CSS.get(entry.category, "#ffffff")
            duration_cell = (
                f"{entry.duration:.3f}s" if entry.duration is not None else ""
            )
            meta_note = ""
            if entry.metadata:
                meta_note = (
                    "<br><small class='meta'>"
                    + html.escape(json.dumps(entry.metadata, ensure_ascii=False))
                    + "</small>"
                )
            rows.append(
                "<tr class='log-row' "
                f"data-category='{html.escape(entry.category)}'>"
                f"<td>{html.escape(entry.timestamp)}</td>"
                f"<td><span class='badge cat-{html.escape(entry.category)}'>"
                f"{html.escape(entry.category)}</span></td>"
                f"<td>{html.escape(entry.module)}</td>"
                f"<td>{html.escape(entry.message)}{meta_note}</td>"
                f"<td>{html.escape(duration_cell)}</td>"
                "</tr>"
            )

        rows_html = "\n".join(rows) if rows else (
            "<tr><td colspan='5' class='empty'>No log entries recorded.</td></tr>"
        )

        summary_html = ""
        if summary:
            summary_items = "".join(
                f"<div class='summary-item'><strong>{html.escape(str(k))}</strong>"
                f"<span>{html.escape(str(v))}</span></div>"
                for k, v in summary.items()
            )
            summary_html = f"<section class='summary-panel'>{summary_items}</section>"

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Jio Autos — Execution Log Dashboard</title>
<style>
  :root {{
    --pass: #2e7d32; --fail: #c62828; --action: #1565c0;
    --step: #00838f; --warning: #f9a825; --wait: #ef6c00;
    --device: #6a1b9a; --perf: #0277bd;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    margin: 0; background: #f4f6f8; color: #1a1a2e;
  }}
  header {{
    background: linear-gradient(135deg, #0d47a1, #1565c0);
    color: #fff; padding: 1.25rem 2rem;
  }}
  header h1 {{ margin: 0 0 .25rem; font-size: 1.4rem; }}
  header p {{ margin: 0; opacity: .85; font-size: .9rem; }}
  .toolbar {{
    display: flex; flex-wrap: wrap; gap: .75rem; align-items: center;
    padding: 1rem 2rem; background: #fff;
    border-bottom: 1px solid #dde3ea; position: sticky; top: 0; z-index: 10;
  }}
  .toolbar input[type="search"] {{
    flex: 1; min-width: 200px; padding: .5rem .75rem;
    border: 1px solid #c5cdd8; border-radius: 6px; font-size: .9rem;
  }}
  .filter-group {{ display: flex; flex-wrap: wrap; gap: .4rem; }}
  .filter-group label {{
    display: inline-flex; align-items: center; gap: .3rem;
    padding: .3rem .6rem; border-radius: 4px; font-size: .8rem;
    cursor: pointer; border: 1px solid #dde3ea; background: #fafbfc;
  }}
  .filter-group input:checked + span {{ font-weight: 600; }}
  .summary-panel {{
    display: flex; flex-wrap: wrap; gap: 1rem;
    padding: 1rem 2rem; background: #fff; border-bottom: 1px solid #dde3ea;
  }}
  .summary-item {{
    background: #f0f4f8; border-radius: 8px; padding: .6rem 1rem;
    min-width: 120px;
  }}
  .summary-item strong {{ display: block; font-size: .75rem; color: #546e7a; }}
  .summary-item span {{ font-size: 1.1rem; font-weight: 700; }}
  .table-wrap {{ padding: 1rem 2rem 2rem; overflow-x: auto; }}
  table {{
    width: 100%; border-collapse: collapse; background: #fff;
    border-radius: 8px; overflow: hidden;
    box-shadow: 0 1px 4px rgba(0,0,0,.08);
  }}
  th {{
    background: #263238; color: #fff; text-align: left;
    padding: .65rem .75rem; font-size: .8rem; text-transform: uppercase;
  }}
  td {{ padding: .55rem .75rem; font-size: .85rem; border-bottom: 1px solid #eef1f5; vertical-align: top; }}
  tr.log-row:hover {{ filter: brightness(.97); }}
  .badge {{
    display: inline-block; padding: .15rem .45rem; border-radius: 4px;
    font-size: .72rem; font-weight: 700; letter-spacing: .03em;
  }}
  .cat-PASS {{ background: #c8e6c9; color: var(--pass); }}
  .cat-FAIL {{ background: #ffcdd2; color: var(--fail); }}
  .cat-ACTION {{ background: #bbdefb; color: var(--action); }}
  .cat-STEP {{ background: #b2ebf2; color: var(--step); }}
  .cat-WARNING {{ background: #fff9c4; color: var(--warning); }}
  .cat-WAIT {{ background: #ffe0b2; color: var(--wait); }}
  .cat-DEVICE {{ background: #e1bee7; color: var(--device); }}
  .cat-PERFORMANCE {{ background: #b3e5fc; color: var(--perf); }}
  .cat-SCREENSHOT {{ background: #d1c4e9; color: #4527a0; }}
  .cat-TEST_START, .cat-TEST_END {{ background: #eceff1; color: #37474f; }}
  .cat-NAVIGATION {{ background: #b2dfdb; color: #00695c; }}
  .cat-VALIDATION {{ background: #c8e6c9; color: var(--pass); }}
  .cat-RETRY {{ background: #ffcc80; color: #e65100; }}
  .cat-EXCEPTION {{ background: #ef9a9a; color: var(--fail); }}
  .cat-APP {{ background: #f8bbd0; color: #880e4f; }}
  .meta {{ color: #78909c; }}
  .empty {{ text-align: center; color: #90a4ae; padding: 2rem; }}
  tr.hidden {{ display: none; }}
  footer {{
    text-align: center; padding: 1rem; color: #90a4ae; font-size: .8rem;
  }}
</style>
</head>
<body>
<header>
  <h1>Jio Autos — Execution Log Dashboard</h1>
  <p>Enterprise observability · Structured execution trace</p>
</header>
{summary_html}
<div class="toolbar">
  <input type="search" id="searchBox" placeholder="Search logs…" aria-label="Search logs">
  <div class="filter-group" id="filters">
    <label><input type="checkbox" data-cat="PASS" checked><span>PASS</span></label>
    <label><input type="checkbox" data-cat="FAIL" checked><span>FAIL</span></label>
    <label><input type="checkbox" data-cat="ACTION" checked><span>ACTION</span></label>
    <label><input type="checkbox" data-cat="STEP" checked><span>STEP</span></label>
    <label><input type="checkbox" data-cat="DEVICE" checked><span>DEVICE</span></label>
    <label><input type="checkbox" data-cat="PERFORMANCE" checked><span>PERFORMANCE</span></label>
    <label><input type="checkbox" data-cat="WARNING" checked><span>WARNING</span></label>
    <label><input type="checkbox" data-cat="WAIT" checked><span>WAIT</span></label>
    <label><input type="checkbox" data-cat="NAVIGATION" checked><span>NAVIGATION</span></label>
    <label><input type="checkbox" data-cat="SCREENSHOT" checked><span>SCREENSHOT</span></label>
    <label><input type="checkbox" data-cat="TEST_START" checked><span>TEST_START</span></label>
    <label><input type="checkbox" data-cat="TEST_END" checked><span>TEST_END</span></label>
    <label><input type="checkbox" data-cat="VALIDATION" checked><span>VALIDATION</span></label>
    <label><input type="checkbox" data-cat="RETRY" checked><span>RETRY</span></label>
    <label><input type="checkbox" data-cat="EXCEPTION" checked><span>EXCEPTION</span></label>
    <label><input type="checkbox" data-cat="APP" checked><span>APP</span></label>
  </div>
</div>
<div class="table-wrap">
<table>
  <thead>
    <tr>
      <th>Timestamp</th>
      <th>Category</th>
      <th>Module</th>
      <th>Message</th>
      <th>Duration</th>
    </tr>
  </thead>
  <tbody id="logBody">
    {rows_html}
  </tbody>
</table>
</div>
<footer>Generated by Jio Autos Enterprise Observability Framework</footer>
<script>
(function() {{
  const searchBox = document.getElementById('searchBox');
  const rows = document.querySelectorAll('#logBody .log-row');
  const checkboxes = document.querySelectorAll('#filters input[type=checkbox]');

  function activeCategories() {{
    const cats = new Set();
    checkboxes.forEach(cb => {{ if (cb.checked) cats.add(cb.dataset.cat); }});
    return cats;
  }}

  function applyFilters() {{
    const query = (searchBox.value || '').toLowerCase();
    const cats = activeCategories();
    rows.forEach(row => {{
      const cat = row.dataset.category;
      const text = row.textContent.toLowerCase();
      const catMatch = cats.has(cat);
      const searchMatch = !query || text.includes(query);
      row.classList.toggle('hidden', !(catMatch && searchMatch));
    }});
  }}

  searchBox.addEventListener('input', applyFilters);
  checkboxes.forEach(cb => cb.addEventListener('change', applyFilters));
}})();
</script>
</body>
</html>"""


class HTMLLogHandler(logging.Handler):
    """Logging handler that forwards structured records to the HTML dashboard."""

    def __init__(self, dashboard: HTMLLogDashboard) -> None:
        super().__init__()
        self.dashboard = dashboard

    def emit(self, record: logging.LogRecord) -> None:
        try:
            category = getattr(record, "log_category", None)
            if not category:
                if record.levelno >= logging.ERROR:
                    category = "FAIL"
                elif record.levelno >= logging.WARNING:
                    category = "WARNING"
                else:
                    category = "INFO"
            duration = getattr(record, "duration", None)
            metadata = getattr(record, "metadata", None)
            self.dashboard.add_entry(
                category=category,
                message=record.getMessage(),
                module=record.name,
                duration=duration,
                metadata=metadata,
                timestamp=datetime.fromtimestamp(record.created).strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
            )
        except Exception:
            self.handleError(record)
