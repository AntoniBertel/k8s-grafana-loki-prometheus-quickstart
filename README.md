# k8s-grafana-loki-prometheus-quickstart

Deploy a complete Grafana observability stack—Grafana, Loki, and Prometheus—onto a single-node Minikube cluster using Pulumi and Python. The project bootstraps the cluster, provisions all workloads, and includes helper scripts for local exploration and testing.

## What You Get
- Automated Minikube bootstrap with configurable CPU, memory, and profile settings.
- Pulumi stack that wires Grafana, Loki, and Prometheus with sensible defaults for local development.
- Python helper to push sample logs into Loki for validation.
- Handy commands to expose the Grafana UI and the Kubernetes dashboard.

## Prerequisites
- Minikube with the Podman driver (defaults match the provided script).
- `kubectl` pointing to the Minikube context.
- Pulumi CLI.
- [`uv`](https://github.com/astral-sh/uv) for Python dependency management.

## Quickstart

### 1. Start the cluster
```bash
./scripts/start-minikube.sh
```
Override defaults with environment variables such as `MINIKUBE_PROFILE`, `MINIKUBE_CPUS`, and `MINIKUBE_MEMORY`.

### 2. Initialize Pulumi
```bash
uv sync
pulumi login --local
pulumi stack init grafana
pulumi config set kubernetes:context grafana --non-interactive
```
If Pulumi is using the wrong Python interpreter, point it at the virtual environment:
```bash
pulumi config set --path pulumi:pythonCommand '"./.venv/bin/python"'
```

### 3. Deploy the stack
```bash
pulumi stack select grafana
uv run pulumi up --yes
```

### 4. Tear everything down
```bash
pulumi destroy --yes
pulumi stack rm grafana --yes || true
./scripts/stop-minikube.sh
```

## Helper Commands
- Expose Grafana locally:
  ```bash
  minikube service grafana-service -n grafana-grafana --profile grafana --url
  ```
- Open the Kubernetes dashboard:
  ```bash
  minikube dashboard --profile grafana
  ```
- Push sample logs into Loki:
  ```bash
  kubectl port-forward -n grafana-grafana service/grafana-loki 3100:3100 &
  uv run python push_loki_logs.py
  ```