#!/usr/bin/env bash
set -euo pipefail

PROFILE="${MINIKUBE_PROFILE:-grafana}"
CPUS="${MINIKUBE_CPUS:-4}"
MEMORY="${MINIKUBE_MEMORY:-15000}"
APISERVER_NAMES="${MINIKUBE_APISERVER_NAMES:-localhost,host.containers.internal}"
APISERVER_IPS="${MINIKUBE_APISERVER_IPS:-127.0.0.1}"

minikube start \
  --profile "${PROFILE}" \
  # provides OCI runtime (CRI) Minikube needs
  --driver=podman \
  --cpus="${CPUS}" \
  --memory="${MEMORY}" \
  --apiserver-names="${APISERVER_NAMES}" \
  --apiserver-ips="${APISERVER_IPS}" \
  --embed-certs \
  --delete-on-failure

minikube update-context --profile "${PROFILE}"
kubectl config use-context "${PROFILE}" >/dev/null 2>&1 || true

minikube addons enable dashboard --profile "${PROFILE}" >/dev/null
minikube addons enable metrics-server --profile "${PROFILE}" >/dev/null
