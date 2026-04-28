import structlog
import httpx

from agent.config import Config
from agent.claude_client import ClaudeClient
from agent.k8s_client import K8sClient

log = structlog.get_logger()


class TriageEngine:
    def __init__(self, cfg: Config) -> None:
        self._cfg = cfg
        self._claude = ClaudeClient(cfg)
        self._k8s = K8sClient(cfg)

    def process_alert(self, alert: dict) -> dict:
        labels = alert.get("labels", {})
        annotations = alert.get("annotations", {})

        alert_type = labels.get("alertname", "unknown")
        pod_name = labels.get("pod", "")
        namespace = labels.get("namespace", self._cfg.warden_namespace)
        node = labels.get("node", "")
        source = labels.get("source", "falco")  # "falco" or "opa"

        logs = self._k8s.get_pod_logs(pod_name, namespace) if pod_name else ""

        decision = self._claude.triage_alert(
            alert_type=alert_type,
            pod_name=pod_name,
            namespace=namespace,
            logs=logs,
            details={"labels": labels, "annotations": annotations},
        )

        log.info(
            "alert_processed",
            source=source,
            alert_type=alert_type,
            pod=pod_name,
            node=node,
            severity=decision["severity"],
            auto_patch=decision["auto_patch"],
        )

        if decision["auto_patch"] and decision["severity"] == "low":
            self._apply_patch(alert_type, pod_name, namespace, node, decision)
        else:
            self._request_approval(alert_type, pod_name, namespace, decision)

        return decision

    def _apply_patch(
        self, alert_type: str, pod: str, namespace: str, node: str, decision: dict
    ) -> None:
        log.info("applying_auto_patch", alert_type=alert_type, pod=pod, action=decision["action"])

        if pod:
            # Restart the offending pod; admission policies will block re-entry if still non-compliant.
            self._k8s.delete_pod(pod, namespace)
        else:
            # OPA admission violations are already blocked at the API server — no pod to remediate.
            log.info("opa_admission_blocked", alert_type=alert_type, namespace=namespace)

    def _request_approval(
        self, alert_type: str, pod: str, namespace: str, decision: dict
    ) -> None:
        runbook = (
            f"[WARDEN] Human approval required\n"
            f"Alert:     {alert_type}\n"
            f"Pod:       {pod or '(none)'} / {namespace}\n"
            f"Severity:  {decision['severity']}\n"
            f"Diagnosis: {decision['diagnosis']}\n"
            f"Action:    {decision['action']}\n"
        )
        log.warning("approval_required", alert_type=alert_type, pod=pod, runbook=runbook)

        if not self._cfg.approval_webhook_url:
            return
        try:
            httpx.post(
                self._cfg.approval_webhook_url,
                json={"text": runbook},
                timeout=5,
            )
        except Exception as exc:
            log.error("approval_webhook_failed", error=str(exc))
