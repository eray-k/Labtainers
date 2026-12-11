#!/usr/bin/env python3
"""Mitigation: follows the aggregator's alert log and asks the router to
block each alerted source, once per source.

Usage: ./mitigate.py           follow /var/log/aggregator/alerts.jsonl
       ./mitigate.py --reset   empty the router's block list
"""
import argparse
import json
import os
import socket
import sys
import time

ALERTS = '/var/log/aggregator/alerts.jsonl'
ROUTER = ('172.20.0.1', 5141)


def request(line):
    with socket.create_connection(ROUTER, timeout=5) as s:
        s.sendall((line + '\n').encode())
        return s.makefile().readline().strip() or 'ERR no reply'


def follow(path):
    """Yield complete lines of path, from the start, then as they are appended."""
    while not os.path.exists(path):
        time.sleep(1)
    with open(path) as f:
        part = ''
        while True:
            chunk = f.readline()
            if not chunk:
                if os.path.getsize(path) < f.tell():
                    f.seek(0)  # log was truncated, start over
                    part = ''
                time.sleep(0.5)
                continue
            part += chunk
            if part.endswith('\n'):
                yield part
                part = ''


def say(msg):
    print('%s %s' % (time.strftime('%H:%M:%S'), msg), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--reset', action='store_true', help='unblock all sources')
    args = ap.parse_args()

    if args.reset:
        reply = request('RESET')
        say('RESET -> %s' % reply)
        sys.exit(reply != 'OK')

    blocked = set()
    say('following %s' % ALERTS)
    for line in follow(ALERTS):
        try:
            src = json.loads(line)['src']
        except (ValueError, KeyError, TypeError):
            continue
        if src in blocked:
            continue
        try:
            reply = request('BLOCK %s' % src)
        except OSError as e:
            reply = 'ERR router unreachable: %s' % e
        say('BLOCK %s -> %s' % (src, reply))
        if reply == 'OK':
            blocked.add(src)


if __name__ == '__main__':
    main()
