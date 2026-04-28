import structlog
from kubernetes import client, config as k8s_config
from kubernetes.client import ApiException

from agent.config import Config

log = structlog.get_logger()


class K8sClient:
    def __init__(self, cfg: Config) -> None:
        if cfg.kubeconfig:
            k8s_config.load_kube_config(config_file=cfg.kubeconfig)
        else:
            k8s_config.load_incluster_config()
        self._core = client.CoreV1Api()
        self._apps = client.AppsV1Api()

    def get_pod_logs(self, pod: str, namespace: str, tail_lines: int = 100) -> str:
        try:
            return self._core.read_namespaced_pod_log(
                name=pod, namespace=namespace, tail_lines=tail_lines
            )
        except ApiException as exc:
            log.warning("get_pod_logs_failed", pod=pod, namespace=namespace, status=exc.status)
            return ""

    def delete_pod(self, pod: str, namespace: str) -> None:
        log.info("deleting_pod", pod=pod, namespace=namespace)
        try:
            self._core.delete_namespaced_pod(name=pod, namespace=namespace)
        except ApiException as exc:
            log.error("delete_pod_failed", pod=pod, namespace=namespace, status=exc.status)
            raise

    def patch_deployment_env(
        self, deployment: str, namespace: str, env_vars: dict[str, str]
    ) -> None:
        log.info("patching_deployment_env", deployment=deployment, namespace=namespace)
        env_list = [{"name": k, "value": v} for k, v in env_vars.items()]
        body = {
            "spec": {
                "template": {
                    "spec": {
                        "containers": [{"name": deployment, "env": env_list}]
                    }
                }
            }
        }
        try:
            self._apps.patch_namespaced_deployment(
                name=deployment, namespace=namespace, body=body
            )
        except ApiException as exc:
            log.error("patch_deployment_failed", deployment=deployment, status=exc.status)
            raise

    def cordon_node(self, node: str) -> None:
        log.info("cordoning_node", node=node)
        try:
            self._core.patch_node(name=node, body={"spec": {"unschedulable": True}})
        except ApiException as exc:
            log.error("cordon_node_failed", node=node, status=exc.status)
            raise
