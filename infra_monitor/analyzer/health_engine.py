from __future__ import annotations

from typing import Any

SEVERITY_INFO = "info"
SEVERITY_WARNING = "warning"
SEVERITY_CRITICAL = "critical"


class HealthEngine:
    """Derives human-readable findings from a resource snapshot."""

    def analyze(self, snapshot: dict[str, Any]) -> dict[str, Any]:
        findings: list[dict[str, Any]] = []

        for node in snapshot.get("nodes") or []:
            name = node.get("name") or "unknown"
            ready = node.get("ready")
            if ready != "True":
                findings.append(
                    {
                        "severity": SEVERITY_CRITICAL,
                        "category": "node",
                        "summary": f"Node {name} is not Ready ({ready})",
                        "detail": {"node": name, "conditions": node.get("conditions")},
                    }
                )

        pods = snapshot.get("pods") or []
        bad_phases = {"Failed", "Unknown"}
        for pod in pods:
            phase = pod.get("phase")
            ns = pod.get("namespace")
            pname = pod.get("name")
            if phase in bad_phases:
                findings.append(
                    {
                        "severity": SEVERITY_CRITICAL,
                        "category": "pod",
                        "summary": f"Pod {ns}/{pname} is {phase}",
                        "detail": {
                            "namespace": ns,
                            "pod": pname,
                            "reason": pod.get("reason"),
                            "message": pod.get("message"),
                        },
                    }
                )
            elif phase == "Pending":
                findings.append(
                    {
                        "severity": SEVERITY_WARNING,
                        "category": "pod",
                        "summary": f"Pod {ns}/{pname} is Pending",
                        "detail": {"namespace": ns, "pod": pname},
                    }
                )
            for cs in pod.get("container_statuses") or []:
                waiting = cs.get("waiting_reason")
                if waiting and waiting != "PodInitializing":
                    findings.append(
                        {
                            "severity": SEVERITY_WARNING,
                            "category": "container",
                            "summary": f"Container {cs.get('name')} waiting: {waiting}",
                            "detail": {"namespace": ns, "pod": pname, "container": cs.get("name")},
                        }
                    )

        worst = SEVERITY_INFO
        order = {SEVERITY_INFO: 0, SEVERITY_WARNING: 1, SEVERITY_CRITICAL: 2}
        for f in findings:
            if order.get(f["severity"], 0) > order[worst]:
                worst = f["severity"]

        return {
            "status": "healthy" if not findings else worst,
            "counts": {
                "nodes": len(snapshot.get("nodes") or []),
                "pods": len(pods),
                "findings": len(findings),
            },
            "findings": findings,
        }
