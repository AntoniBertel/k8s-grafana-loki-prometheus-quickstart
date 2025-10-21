from pulumi_kubernetes.apps.v1 import Deployment
from pulumi_kubernetes.core.v1 import ConfigMap, Service

from src.configs import prometheus_config_yaml


def deploy_prometheus(
    service_name: str,
    namespace_name: str,
):
    prometheus_config_name = f"{service_name}-config"
    prometheus_config = ConfigMap(
        prometheus_config_name,
        metadata={"name": prometheus_config_name, "namespace": namespace_name},
        data={"prometheus.yml": prometheus_config_yaml()},
    )

    prometheus_labels = {"app": service_name}

    # TODO: Switch to a StatefulSet so Prometheus keeps identity/state across restarts
    Deployment(
        f"{service_name}-deployment",
        metadata={
            "name": f"{service_name}-deployment",
            "namespace": namespace_name,
        },
        spec={
            "selector": {"matchLabels": prometheus_labels},
            "replicas": 1,
            "template": {
                "metadata": {"labels": prometheus_labels},
                "spec": {
                    "containers": [
                        {
                            "name": "prometheus",
                            "image": "prom/prometheus:v2.53.1",
                            "args": [
                                "--config.file=/etc/prometheus/prometheus.yml",
                                "--storage.tsdb.retention.time=24h",
                                "--storage.tsdb.path=/prometheus",
                            ],
                            # TODO: Attach a persistent volume and resource requests to avoid data loss and evictions.
                            # TODO: Run under a dedicated service account with scoped RBAC instead of default permissions.
                            "ports": [{"containerPort": 9090}],
                            "volumeMounts": [
                                {
                                    "name": "prometheus-config",
                                    "mountPath": "/etc/prometheus/prometheus.yml",
                                    "subPath": "prometheus.yml",
                                }
                            ],
                        }
                    ],
                    "volumes": [
                        {
                            "name": "prometheus-config",
                            "configMap": {"name": prometheus_config_name},
                        }
                    ],
                },
            },
        },
    )

    prometheus_service = Service(
        service_name,
        metadata={"name": service_name, "namespace": namespace_name},
        spec={
            "selector": prometheus_labels,
            # TODO: Add TLS/authn in front of Prometheus
            "ports": [{"name": "http", "port": 9090, "targetPort": 9090}],
        },
    )

    return {
        "config": prometheus_config,
        "service": prometheus_service,
        "service_name": service_name,
    }
