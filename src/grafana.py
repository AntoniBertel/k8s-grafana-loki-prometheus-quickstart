from pulumi_kubernetes.apps.v1 import Deployment
from pulumi_kubernetes.core.v1 import ConfigMap, Service

from src.configs import (
    grafana_dashboard_json,
    grafana_dashboard_provider_yaml,
    grafana_datasource_yaml,
    grafana_ini,
)

def deploy_grafana(
    name_prefix: str,
    namespace_name: str,
    prometheus_service_name: str,
    loki_service_name: str,
):
    grafana_config_name = f"{name_prefix}-config"
    grafana_config = ConfigMap(
        grafana_config_name,
        metadata={"name": grafana_config_name, "namespace": namespace_name},
        data={"grafana.ini": grafana_ini()},
    )

    # TODO - make sure it's not going break in prod
    datasource_yaml = grafana_datasource_yaml(
        prometheus_url=f"http://{prometheus_service_name}.{namespace_name}.svc.cluster.local:9090",
        loki_url=f"http://{loki_service_name}.{namespace_name}.svc.cluster.local:3100",
    )

    grafana_datasources_name = f"{name_prefix}-datasources"
    grafana_datasources = ConfigMap(
        grafana_datasources_name,
        metadata={
            "name": grafana_datasources_name,
            "namespace": namespace_name,
            "labels": {"grafana_datasource": "1"},
        },
        data={"datasource.yaml": datasource_yaml},
    )

    # For production-scale dashboards consider using Grafana's HTTP API (e.g. Pulumi's
    # Grafana provider) instead of static ConfigMaps.
    grafana_dashboard_provider_name = f"{name_prefix}-dashboard-provider"
    grafana_dashboard_provider = ConfigMap(
        grafana_dashboard_provider_name,
        metadata={
            "name": grafana_dashboard_provider_name,
            "namespace": namespace_name,
        },
        data={"dashboard-provider.yaml": grafana_dashboard_provider_yaml()},
    )

    grafana_dashboards_name = f"{name_prefix}-dashboards"
    grafana_dashboards = ConfigMap(
        grafana_dashboards_name,
        metadata={"name": grafana_dashboards_name, "namespace": namespace_name},
        data={"sample-dashboard.json": grafana_dashboard_json()},
    )
    # TODO: Migrate dashboard provisioning to Grafana's API or external storage instead of ConfigMaps.

    grafana_labels = {
        "app": name_prefix,
        "app.kubernetes.io/name": name_prefix,
    }
    # AWS CDK => code [Cloud Formation templates]
    # Terraform CDK => TF code
    # Pulumi => dynamic graph calcualtion => dynamic refferences => dependsOn => language objects
    # Kapitan => yaml files
    # k8s cluster autoscaler => smth depends_on => resource ID/resoruce name [terraform would wait => ]
    # {placeholder_for_id} in TF code => [diff check] Promise<Resource> => await ...

    # TODO: Assign a dedicated service account and tighten the pod security context.
    Deployment(
        f"{name_prefix}-deployment",
        metadata={"name": f"{name_prefix}-deployment", "namespace": namespace_name},
        spec={
            "selector": {"matchLabels": grafana_labels},
            "replicas": 1,
            "template": {
                "metadata": {"labels": grafana_labels},
                "spec": {
                    "containers": [
                        {
                            "name": name_prefix,
                            "image": "grafana/grafana:10.4.1",
                            "ports": [{"containerPort": 3000}],
                            "env": [
                                # TODO: Source admin credentials from a k8s Secret instead of literals.
                                # mounting volumes => /path/secret1 => fs.readFileSync("path")
                                # k8s TPM => cloud-native secret manager
                                # secrets.secretManager.keyRing("key_ring_name").fetch("name") => gRCP => value [IAM permissions] => [JWT token/oauth2] => fetch secret from cloud secrets
                                # initContainer/sidecar => 
                                {"name": "GF_SECURITY_ADMIN_USER", "value": "admin"},
                                {"name": "GF_SECURITY_ADMIN_PASSWORD", "value": "admin"},
                            ],
                            "resources": {
                                "requests": {"cpu": "100m", "memory": "512Mi"},
                                "limits": {"cpu": "500m", "memory": "1Gi"},
                            },
                            "securityContext": {
                                "allowPrivilegeEscalation": False,
                                "capabilities": {"drop": ["ALL"]},
                                "readOnlyRootFilesystem": False,
                            },
                            "volumeMounts": [
                                {
                                    "name": "grafana-config",
                                    "mountPath": "/etc/grafana/grafana.ini",
                                    "subPath": "grafana.ini",
                                },
                                {
                                    "name": "grafana-datasources",
                                    "mountPath": "/etc/grafana/provisioning/datasources/datasource.yaml",
                                    "subPath": "datasource.yaml",
                                },
                                {
                                    "name": "grafana-dashboard-provider",
                                    "mountPath": "/etc/grafana/provisioning/dashboards/provider.yaml",
                                    "subPath": "dashboard-provider.yaml",
                                },
                                {
                                    "name": "grafana-dashboards",
                                    "mountPath": "/var/lib/grafana/dashboards/sample-dashboard.json",
                                    "subPath": "sample-dashboard.json",
                                },
                            ],
                            "readinessProbe": {
                                "httpGet": {"path": "/api/health", "port": 3000},
                                "initialDelaySeconds": 10,
                                "periodSeconds": 10,
                            },
                            "livenessProbe": {
                                "httpGet": {"path": "/api/health", "port": 3000},
                                "initialDelaySeconds": 30,
                                "periodSeconds": 30,
                            },
                        }
                    ],
                    "volumes": [
                        {
                            "name": "grafana-config",
                            "configMap": {"name": grafana_config_name},
                        },
                        {
                            "name": "grafana-datasources",
                            "configMap": {"name": grafana_datasources_name},
                        },
                        {
                            "name": "grafana-dashboard-provider",
                            "configMap": {
                                "name": grafana_dashboard_provider_name,
                            },
                        },
                        {
                            "name": "grafana-dashboards",
                            "configMap": {"name": grafana_dashboards_name},
                        },
                    ],
                    "securityContext": {
                        "runAsNonRoot": True,
                        "runAsUser": 472,
                        "runAsGroup": 472,
                        "fsGroup": 472,
                        "seccompProfile": {"type": "RuntimeDefault"},
                    },
                },
            },
        },
    )

    node_port = 32000
    # TODO: Replace NodePort with an Ingress or LoadBalancer
    grafana_service_name = f"{name_prefix}-service"
    grafana_service = Service(
        grafana_service_name,
        metadata={"name": grafana_service_name, "namespace": namespace_name},
        spec={
            "type": "NodePort",
            "selector": grafana_labels,
            # TODO: Terminate TLS and enforce auth
            "ports": [
                {"name": "http", "port": 3000, "targetPort": 3000, "nodePort": node_port}
            ],
        },
    )

    return {
        "config": grafana_config,
        "datasources": grafana_datasources,
        "dashboard_provider": grafana_dashboard_provider,
        "dashboards": grafana_dashboards,
        "deployment_name": f"{name_prefix}-deployment",
        "service": grafana_service,
        "service_name": grafana_service_name,
        "node_port": node_port,
    }
