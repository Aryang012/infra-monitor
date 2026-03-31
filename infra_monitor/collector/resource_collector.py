from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from infra_monitor.collector.node_collector import collect_node_summary
from infra_monitor.collector.pod_collector import collect_pod_summary
from infra_monitor.utils.k8s_client import K8sClient


class ResourceCollector:
    """Aggregates node and pod snapshots into a single payload."""

    def __init__(self, client: K8sClient) -> None:
        self._client = client

    def collect(self) -> dict[str, Any]:
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "nodes": collect_node_summary(self._client),
            "pods": collect_pod_summary(self._client),
        }
