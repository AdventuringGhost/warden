import os
from dataclasses import dataclass

import structlog
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from dotenv import load_dotenv

load_dotenv()

log = structlog.get_logger()


@dataclass
class Config:
    key_vault_url: str
    anthropic_api_key: str
    kubeconfig: str
    warden_namespace: str
    webhook_port: int
    auto_patch_max_severity: str
    approval_webhook_url: str


def load_config() -> Config:
    key_vault_url = os.environ["AZURE_KEY_VAULT_URL"]
    kubeconfig = os.environ.get("KUBECONFIG", "")

    anthropic_api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not anthropic_api_key:
        log.info("fetching_secret", vault=key_vault_url, secret="anthropic-api-key")
        credential = DefaultAzureCredential()
        kv = SecretClient(vault_url=key_vault_url, credential=credential)
        anthropic_api_key = kv.get_secret("anthropic-api-key").value

    return Config(
        key_vault_url=key_vault_url,
        anthropic_api_key=anthropic_api_key,
        kubeconfig=kubeconfig,
        warden_namespace=os.environ.get("WARDEN_NAMESPACE", "warden-system"),
        webhook_port=int(os.environ.get("WARDEN_WEBHOOK_PORT", "8080")),
        auto_patch_max_severity=os.environ.get("WARDEN_AUTO_PATCH_MAX_SEVERITY", "low"),
        approval_webhook_url=os.environ.get("WARDEN_APPROVAL_WEBHOOK_URL", ""),
    )
