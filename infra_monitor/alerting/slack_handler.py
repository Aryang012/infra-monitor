from __future__ import annotations

import json
from typing import Any, Optional
from urllib.request import Request, urlopen

from infra_monitor.utils.logger import get_logger

_log = get_logger(__name__)


class SlackHandler:
    """Sends health reports to Slack via an incoming webhook."""

    def __init__(self, webhook_url: Optional[str] = None, timeout_s: float = 15.0) -> None:
        self._webhook_url = webhook_url
        self._timeout_s = timeout_s

    @property
    def enabled(self) -> bool:
        return bool(self._webhook_url)

    def send(self, report: dict[str, Any]) -> None:
        if not self._webhook_url:
            _log.debug("Slack webhook not configured; skip")
            return

        findings = report.get("findings") or []
        lines = [f"*infra-monitor* — status `{report.get('status')}`"]
        lines.append(f"nodes: {report.get('counts', {}).get('nodes')} | pods: {report.get('counts', {}).get('pods')} | findings: {len(findings)}")
        for f in findings[:20]:
            lines.append(f"• [{f.get('severity')}] {f.get('summary')}")
        if len(findings) > 20:
            lines.append(f"… and {len(findings) - 20} more")

        payload = {"text": "\n".join(lines)}
        body = json.dumps(payload).encode("utf-8")
        req = Request(
            self._webhook_url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(req, timeout=self._timeout_s) as resp:
                if resp.status >= 400:
                    _log.warning("Slack webhook returned HTTP %s", resp.status)
        except Exception as exc:
            _log.error("Slack post failed: %s", exc)
            raise
