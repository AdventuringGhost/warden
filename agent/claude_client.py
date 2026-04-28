import json

import anthropic
import structlog

from agent.config import Config

log = structlog.get_logger()

MODEL = "claude-sonnet-4-6"

_SYSTEM = """You are Warden, a Kubernetes security triage agent.
Classify alerts as low or high severity and propose a concrete remediation action.

Severity rules:
- low: missing labels, resource limit violations, non-critical image policy violations
- high: shell exec in container, privilege escalation, crypto mining, lateral movement

Set auto_patch=true only for low-severity issues with a safe, reversible remediation."""

_TRIAGE_TOOL = {
    "name": "triage_result",
    "description": "Return a structured triage decision for a Kubernetes security alert.",
    "input_schema": {
        "type": "object",
        "properties": {
            "severity": {"type": "string", "enum": ["low", "high"]},
            "diagnosis": {"type": "string", "description": "One-sentence root-cause diagnosis."},
            "action": {"type": "string", "description": "Concrete remediation action to take."},
            "auto_patch": {"type": "boolean"},
        },
        "required": ["severity", "diagnosis", "action", "auto_patch"],
    },
}


class ClaudeClient:
    def __init__(self, cfg: Config) -> None:
        self._client = anthropic.Anthropic(api_key=cfg.anthropic_api_key)

    def triage_alert(
        self,
        alert_type: str,
        pod_name: str,
        namespace: str,
        logs: str,
        details: dict,
    ) -> dict:
        user_msg = (
            f"Alert type: {alert_type}\n"
            f"Pod: {pod_name or '(none)'} — namespace: {namespace}\n"
            f"Details:\n{json.dumps(details, indent=2)}\n"
            f"Recent logs:\n{logs or '(none)'}"
        )
        log.info("triaging_alert", alert_type=alert_type, pod=pod_name, namespace=namespace)

        response = self._client.messages.create(
            model=MODEL,
            max_tokens=512,
            system=_SYSTEM,
            tools=[_TRIAGE_TOOL],
            tool_choice={"type": "tool", "name": "triage_result"},
            messages=[{"role": "user", "content": user_msg}],
        )

        tool_block = next(b for b in response.content if b.type == "tool_use")
        result: dict = tool_block.input
        log.info(
            "triage_complete",
            severity=result["severity"],
            auto_patch=result["auto_patch"],
            diagnosis=result["diagnosis"],
        )
        return result
