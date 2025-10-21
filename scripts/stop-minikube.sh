#!/usr/bin/env bash
set -euo pipefail

PROFILE="${MINIKUBE_PROFILE:-grafana}"

minikube delete --profile "${PROFILE}"
kubectl config delete-context "${PROFILE}" >/dev/null 2>&1 || true
kubectl config delete-cluster "${PROFILE}" >/dev/null 2>&1 || true
