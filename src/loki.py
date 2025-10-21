from pulumi_kubernetes.apps.v1 import Deployment
from pulumi_kubernetes.core.v1 import ConfigMap, Service

from src.configs import loki_config_yaml


def deploy_loki(
    service_name: str,
    namespace_name: str,
):
    loki_config_name = f"{service_name}-config"
    loki_config = ConfigMap(
        loki_config_name,
        metadata={"name": loki_config_name, "namespace": namespace_name},
        data={"loki-config.yaml": loki_config_yaml()},
    )

    loki_labels = {"app": service_name}

    # TODO: Convert to a StatefulSet and wire persistent storage for Loki's index/chunks
    Deployment(
        f"{service_name}-deployment",
        metadata={
            "name": f"{service_name}-deployment",
            "namespace": namespace_name,
        },
        spec={
            "selector": {"matchLabels": loki_labels},
            "replicas": 1,
            "template": {
                "metadata": {"labels": loki_labels},
                "spec": {
                    "containers": [
                        {
                            "name": "loki",
                            "image": "grafana/loki:3.1.0",
                            "args": ["-config.file=/etc/loki/loki-config.yaml"],
                            # TODO: Add persistence and auth; current setup is a single-instance, ephemeral Loki.
                            # TODO: Define resource requests/limits and tighten the pod security context.
                            "ports": [{"containerPort": 3100}],
                            "volumeMounts": [
                                {
                                    "name": "loki-config",
                                    "mountPath": "/etc/loki/loki-config.yaml",
                                    "subPath": "loki-config.yaml",
                                }
                            ],
                        }
                    ],
                    "volumes": [
                        {
                            "name": "loki-config",
                            "configMap": {"name": loki_config_name},
                        }
                    ],
                },
            },
        },
    )

    loki_service = Service(
        service_name,
        metadata={"name": service_name, "namespace": namespace_name},
        spec={
            "selector": loki_labels,
            # TODO: Lock down Loki's API with network policy
            "ports": [{"name": "http", "port": 3100, "targetPort": 3100}],
        },
    )

    return {
        "config": loki_config,
        "service": loki_service,
        "service_name": service_name,
    }
