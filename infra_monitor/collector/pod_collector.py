from __future__ import annotations

from typing import Any

from infra_monitor.utils.k8s_client import K8sClient


def collect_pod_summary(client: K8sClient) -> list[dict[str, Any]]:
    """Return a compact list of pod records across all namespaces."""
    raw = client.list_pods_all_namespaces()
    summaries: list[dict[str, Any]] = []
    for pod in raw:
        meta = pod.get("metadata") or {}
        status = pod.get("status") or {}
        spec = pod.get("spec") or {}
        summaries.append(
            {
                "namespace": meta.get("namespace"),
                "name": meta.get("name"),
                "phase": status.get("phase"),
                "node_name": spec.get("nodeName"),
                "reason": status.get("reason"),
                "message": status.get("message"),
                "container_statuses": _container_statuses(status.get("containerStatuses") or []),
            }
        )
    return summaries


def _container_statuses(container_statuses: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for cs in container_statuses:
        state = cs.get("state") or {}
        out.append(
            {
                "name": cs.get("name"),
                "ready": cs.get("ready"),
                "restart_count": cs.get("restartCount"),
                "waiting_reason": (state.get("waiting") or {}).get("reason"),
                "terminated_reason": (state.get("terminated") or {}).get("reason"),
            }
        )
    return out
