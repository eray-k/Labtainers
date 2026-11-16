#!/usr/bin/env python3
"""Aggregator: receives sensor events over MGMT_LAN (UDP JSON) and stores them
in /var/log/aggregator/events.jsonl for cross-host analysis."""
import json
import os
import socket

LOG_DIR = '/var/log/aggregator'
LISTEN = ('0.0.0.0', 5140)

os.makedirs(LOG_DIR, exist_ok=True)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(LISTEN)
with open(os.path.join(LOG_DIR, 'events.jsonl'), 'a', buffering=1) as out:
    while True:
        data, _ = sock.recvfrom(4096)
        try:
            ev = json.loads(data)
        except ValueError:
            continue
        out.write(json.dumps(ev) + '\n')
