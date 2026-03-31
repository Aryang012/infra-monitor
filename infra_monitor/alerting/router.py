from __future__ import annotations

from typing import Any, Protocol

from infra_monitor.analyzer.health_engine import SEVERITY_CRITICAL, SEVERITY_WARNING
from infra_monitor.utils.logger import get_logger

_log = get_logger(__name__)


class AlertHandler(Protocol):
    def send(self, report: dict[str, Any]) -> None: ...

    @property
    def enabled(self) -> bool: ...


class AlertRouter:
    """Dispatches reports to configured handlers when thresholds are met."""

    def __init__(self, handlers: list[AlertHandler] | None = None) -> None:
        self._handlers = [h for h in (handlers or []) if getattr(h, "enabled", True)]

    def route(self, report: dict[str, Any]) -> None:
        status = report.get("status")
        findings = report.get("findings") or []
        if status == "healthy" or not findings:
            _log.info("Cluster snapshot healthy; skipping alert dispatch")
            return
        if status not in (SEVERITY_WARNING, SEVERITY_CRITICAL):
            _log.info("Status %s does not trigger alerts; skipping dispatch", status)
            return

        for handler in self._handlers:
            try:
                handler.send(report)
            except Exception:
                _log.exception("Handler %s failed", type(handler).__name__)
