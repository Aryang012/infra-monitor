from __future__ import annotations

from typing import Any

from kubernetes import client, config
from kubernetes.client import ApiClient, ApiException

from infra_monitor.utils.logger import get_logger

_log = get_logger(__name__)


class K8sClient:
    """Thin wrapper around the official Kubernetes Python client."""

    def __init__(self) -> None:
        try:
            config.load_incluster_config()
            _log.debug("Using in-cluster kubeconfig")
        except config.ConfigException:
            config.load_kube_config()
            _log.debug("Using local kubeconfig")

        self._api = ApiClient()
        self._core_v1 = client.CoreV1Api(api_client=self._api)

    def list_nodes(self) -> list[dict[str, Any]]:
        try:
            resp = self._core_v1.list_node()
        except ApiException as exc:
            _log.error("list_node failed: %s", exc)
            raise
        return [self._obj_to_dict(item) for item in resp.items]

    def list_pods_all_namespaces(self) -> list[dict[str, Any]]:
        try:
            resp = self._core_v1.list_pod_for_all_namespaces()
        except ApiException as exc:
            _log.error("list_pod_for_all_namespaces failed: %s", exc)
            raise
        return [self._obj_to_dict(item) for item in resp.items]

    def _obj_to_dict(self, obj: Any) -> dict[str, Any]:
        try:
            return self._api.sanitize_for_serialization(obj)
        except Exception:
            if hasattr(obj, "to_dict"):
                return obj.to_dict()  # type: ignore[no-any-return]
            return {"raw": repr(obj)}
