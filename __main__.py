import pulumi
from pulumi_kubernetes.core.v1 import Namespace

from src.grafana import deploy_grafana
from src.loki import deploy_loki
from src.prometheus import deploy_prometheus

stack = pulumi.get_stack()
# TODO: Move the name prefix into Pulumi config to make multiple environments easier.
name_prefix = "grafana"
namespace_name = f"{name_prefix}-{stack}"

namespace_labels = {
    "app.kubernetes.io/name": name_prefix,
    "app.kubernetes.io/managed-by": "pulumi",
}

# multi-cluster
# multi-cloud
# grafana => prometheus

# we'll cluster; install stuff; cluster is ready/addons are installed => grafa
# Terraform CDK

def create_namespace(name_prefix: str, namespace_name: str, labels: dict[str, str]) -> Namespace:
    return Namespace(
        f"{name_prefix}-ns",
        metadata={"name": namespace_name, "labels": labels},
    )

namespace = create_namespace(name_prefix, namespace_name, namespace_labels)

prometheus_service_name = f"{name_prefix}-prometheus"
loki_service_name = f"{name_prefix}-loki"

grafana = deploy_grafana(
    name_prefix=name_prefix,
    namespace_name=namespace_name,
    prometheus_service_name=prometheus_service_name,
    loki_service_name=loki_service_name,
)

prometheus = deploy_prometheus(
    service_name=prometheus_service_name,
    namespace_name=namespace_name,
)

loki = deploy_loki(
    service_name=loki_service_name,
    namespace_name=namespace_name,
)

pulumi.export("namespace", namespace_name)
pulumi.export("grafana_service", grafana["service_name"])
pulumi.export("grafana_node_port", grafana["node_port"])
pulumi.export("prometheus_service", prometheus["service_name"])
pulumi.export("loki_service", loki["service_name"])
