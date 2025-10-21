#!/usr/bin/env python3

import time

import requests


def main() -> None:
    endpoint = "http://localhost:3100/loki/api/v1/push"
    entries = [[str(time.time_ns()), f"log line {i + 1}"] for i in range(3)]
    #
    payload = {"streams": [{"stream": {"job": "sample", "service_name": "sample"}, "values": entries}]}
    # 
    requests.post(endpoint, json=payload, timeout=3).raise_for_status()

if __name__ == "__main__":
    main()
