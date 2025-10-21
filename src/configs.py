from __future__ import annotations

import json
from pathlib import Path

import yaml


_CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


def grafana_ini() -> str:
    return (_CONFIG_DIR / "grafana.ini").read_text().strip()


def grafana_datasource_yaml(prometheus_url: str, loki_url: str) -> str:
    config = {
        "apiVersion": 1,
        "deleteDatasources": [{"name": "Prometheus"}, {"name": "Loki"}],
        "datasources": [
            {
                "name": "Prometheus",
                "type": "prometheus",
                "access": "proxy",
                "url": prometheus_url,
                "isDefault": True,
            },
            {
                "name": "Loki",
                "type": "loki",
                "access": "proxy",
                "url": loki_url,
            },
        ],
    }

    return yaml.safe_dump(config, sort_keys=False).strip()


def grafana_dashboard_provider_yaml() -> str:
    config = {
        "apiVersion": 1,
        "providers": [
            {
                "name": "default",
                "orgId": 1,
                "folder": "Pulumi",
                "type": "file",
                "disableDeletion": False,
                "allowUiUpdates": False,
                "options": {"path": "/var/lib/grafana/dashboards"},
            }
        ],
    }

    return yaml.safe_dump(config, sort_keys=False).strip()

# config map
# pulumi => grafana provider
# autocompletion

def grafana_dashboard_json() -> str:
    dashboard = {
        "id": None,
        "uid": "sample-prometheus-dashboard",
        "title": "Sample Prometheus Dashboard",
        "tags": ["sample", "prometheus"],
        "timezone": "browser",
        "schemaVersion": 39,
        "version": 1,
        "refresh": "30s",
        "time": {"from": "now-15m", "to": "now"},
        "timepicker": {},
        "panels": [
            {
                "datasource": "Prometheus",
                "fieldConfig": {
                    "defaults": {
                        "color": {"mode": "palette-classic"},
                        "custom": {},
                        "mappings": [],
                        "thresholds": {
                            "mode": "absolute",
                            "steps": [
                                {"color": "green", "value": None},
                                {"color": "red", "value": 1},
                            ],
                        },
                    },
                    "overrides": [],
                },
                "gridPos": {"h": 9, "w": 24, "x": 0, "y": 0},
                "id": 1,
                "options": {
                    "legend": {"calcs": [], "displayMode": "list", "placement": "bottom"},
                    "tooltip": {"mode": "single"},
                },
                "targets": [
                    {
                        "expr": "up",
                        "legendFormat": "{{job}}",
                        "refId": "A",
                    }
                ],
                "title": "UP Status",
                "type": "timeseries",
            }
        ],
        "templating": {"list": []},
        "annotations": {
            "list": [
                {
                    "builtIn": 1,
                    "datasource": "-- Grafana --",
                    "enable": True,
                    "hide": True,
                    "iconColor": "rgba(0, 211, 255, 1)",
                    "name": "Annotations & Alerts",
                    "type": "dashboard",
                }
            ]
        },
        "links": [],
    }

    return json.dumps(dashboard, indent=2, sort_keys=False)


def prometheus_config_yaml() -> str:
    config = {
        "global": {"scrape_interval": "15s"},
        "scrape_configs": [
            {
                "job_name": "prometheus",
                "static_configs": [{"targets": ["localhost:9090"]}],
            }
        ],
    }

    return yaml.safe_dump(config, sort_keys=False).strip()


def loki_config_yaml() -> str:
    config = {
        "auth_enabled": False,
        "server": {
            "http_listen_port": 3100,
            "log_level": "info",
        },
        "common": {
            "path_prefix": "/tmp/loki",
            "replication_factor": 1,
            "storage": {
                "filesystem": {
                    "chunks_directory": "/tmp/loki/chunks",
                    "rules_directory": "/tmp/loki/rules",
                }
            },
            "ring": {"kvstore": {"store": "inmemory"}},
        },
        "schema_config": {
            "configs": [
                {
                    "from": "2020-10-15",
                    "store": "boltdb-shipper",
                    "object_store": "filesystem",
                    "schema": "v13",
                    "index": {"prefix": "index_", "period": "24h"},
                }
            ]
        },
        "storage_config": {
            "boltdb_shipper": {
                "active_index_directory": "/tmp/loki/index",
                "cache_location": "/tmp/loki/cache",
            },
            "filesystem": {"directory": "/tmp/loki/chunks"},
        },
        "limits_config": {
            "allow_structured_metadata": False,
            "reject_old_samples": True,
            "reject_old_samples_max_age": "168h",
        },
        "table_manager": {
            "retention_deletes_enabled": False,
            "retention_period": "0s",
        },
    }

    return yaml.safe_dump(config, sort_keys=False).strip()
