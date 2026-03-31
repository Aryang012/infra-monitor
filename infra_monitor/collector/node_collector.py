from __future__ import annotations

from typing import Any

from infra_monitor.utils.k8s_client import K8sClient


def collect_node_summary(client: K8sClient) -> list[dict[str, Any]]:
    """Return a compact list of node records for health analysis."""
    raw = client.list_nodes()
    summaries: list[dict[str, Any]] = []
    for node in raw:
        meta = node.get("metadata") or {}
        status = node.get("status") or {}
        conditions = status.get("conditions") or []
        summaries.append(
            {
                "name": meta.get("name"),
                "labels": meta.get("labels") or {},
                "ready": _condition_status(conditions, "Ready"),
                "conditions": [
                    {
                        "type": c.get("type"),
                        "status": c.get("status"),
                        "reason": c.get("reason"),
                        "message": c.get("message"),
                    }
                    for c in conditions
                ],
                "capacity": status.get("capacity") or {},
                "allocatable": status.get("allocatable") or {},
            }
        )
    return summaries


def _condition_status(conditions: list[dict[str, Any]], cond_type: str) -> str | None:
    for c in conditions:
        if c.get("type") == cond_type:
            return c.get("status")
    return None
