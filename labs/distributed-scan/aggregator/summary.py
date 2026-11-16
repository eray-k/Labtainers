#!/usr/bin/env python3
"""Per-source view over the events of ALL sensors: which hosts and ports each
source touched and how many attempts hit closed ports.

Usage: ./summary.py [--since SECONDS]
"""
import argparse
import json
import time
from collections import defaultdict

EVENTS = '/var/log/aggregator/events.jsonl'

ap = argparse.ArgumentParser()
ap.add_argument('--since', type=float, default=None,
                help='only events from the last SECONDS')
args = ap.parse_args()
cutoff = time.time() - args.since if args.since else 0

stats = defaultdict(lambda: {'n': 0, 'closed': 0, 'hosts': set(), 'ports': set(),
                             'first': None, 'last': None})
with open(EVENTS) as f:
    for line in f:
        ev = json.loads(line)
        if ev['ts'] < cutoff:
            continue
        s = stats[ev['src']]
        s['n'] += 1
        s['closed'] += not ev['open']
        s['hosts'].add(ev['sensor'])
        s['ports'].add(ev['dport'])
        s['first'] = min(s['first'] or ev['ts'], ev['ts'])
        s['last'] = max(s['last'] or ev['ts'], ev['ts'])

print('%-15s %6s %7s %6s %6s %8s  %s' % ('source', 'events', 'closed', 'hosts',
                                         'ports', 'span(s)', 'sensors'))
for src, s in sorted(stats.items()):
    print('%-15s %6d %7d %6d %6d %8.0f  %s' % (
        src, s['n'], s['closed'], len(s['hosts']), len(s['ports']),
        s['last'] - s['first'], ','.join(sorted(s['hosts']))))
