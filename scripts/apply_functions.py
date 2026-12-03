#!/usr/bin/env python3
"""Apply a function file to a Home Assistant conversation agent.

Uses the Home Assistant REST and WebSocket API; no extra packages needed
(only 'requests'). Never prints a token.

    export HA_URL="http://homeassistant.local:8123"
    export HA_TOKEN="..."
    python3 scripts/apply_functions.py --agent "Living Room" --file functions/admin.yaml

The script looks up the subentry by title, opens the edit flow, replaces only the
"functions" field and leaves every other setting untouched.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import socket
import struct
import sys
from urllib.parse import urlparse

import requests


def _ws_connect(url, token, timeout=15.0):
    """Minimal WebSocket client (RFC 6455) for the HA API, without extra libraries."""
    u = urlparse(url)
    host = u.hostname or "localhost"
    port = u.port or (443 if u.scheme == "https" else 80)
    sock = socket.create_connection((host, port), timeout=timeout)
    key = base64.b64encode(os.urandom(16)).decode()
    req = (
        "GET /api/websocket HTTP/1.1\r\nHost: %s:%s\r\nUpgrade: websocket\r\n"
        "Connection: Upgrade\r\nSec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n"
    ) % (host, port, key)
    sock.sendall(req.encode())
    buf = b""
    while b'\r\n\r\n' not in buf:
        buf += sock.recv(4096)
    head, _, rest = buf.partition(b'\r\n\r\n')
    if b"101" not in head.split(b"\r\n")[0]:
        raise RuntimeError("WebSocket handshake rejected")
    ws = _WS(sock, rest)
    if "auth_required" not in ws.recv():
        raise RuntimeError("Onverwacht eerste bericht")
    ws.send(json.dumps({"type": "auth", "access_token": token}))
    if "auth_ok" not in ws.recv():
        raise RuntimeError("Authentication rejected")
    return ws


class _WS:
    def __init__(self, sock, buf=b''):
        self.sock = sock
        self.buf = buf

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass

    def _exact(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise RuntimeError("Connection closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def recv(self):
        out = b""
        while True:
            b1, b2 = self._exact(2)
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack(">H", self._exact(2))[0]
            elif length == 127:
                length = struct.unpack(">Q", self._exact(8))[0]
            out += self._exact(length)
            if b1 & 0x80:
                return out.decode("utf-8", "replace")

    def send(self, text):
        payload = text.encode()
        header = bytearray([0x81])
        n = len(payload)
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header += struct.pack(">H", n)
        else:
            header.append(0x80 | 127)
            header += struct.pack(">Q", n)
        mask = os.urandom(4)
        header += mask
        self.sock.sendall(bytes(header) + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))


def _ws_command(ws, msg_id, payload):
    payload = dict(payload, id=msg_id)
    ws.send(json.dumps(payload))
    while True:
        raw = ws.recv()
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if msg.get("id") == msg_id and msg.get("type") == "result":
            if not msg.get("success"):
                raise RuntimeError(str(msg.get("error")))
            return msg.get("result") or {}


def find_subentry(ha_url, token, agent):
    sock = _ws_connect(ha_url, token)
    try:
        entries = _ws_command(sock, 1, {'type': 'config_entries/get'})
        if isinstance(entries, dict):
            entries = entries.get('entries', [])
        for entry in entries:
            if entry.get('domain') != 'extended_openai_conversation':
                continue
            subs = _ws_command(sock, 2, {'type': 'config_entries/subentries/list', 'entry_id': entry['entry_id']})
            for sub in subs or []:
                if (sub.get('title') or '').strip().lower() == agent.strip().lower():
                    return entry['entry_id'], sub['subentry_id']
        raise SystemExit('No subentry found with title %r' % agent)
    finally:
        sock.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--agent', required=True, help='conversation agent title as shown in Home Assistant')
    ap.add_argument('--file', required=True, help='path to the function file (YAML)')
    ap.add_argument('--dry-run', action='store_true', help='only show, do not save')
    args = ap.parse_args()

    ha_url = os.environ.get('HA_URL', '').rstrip('/')
    token = os.environ.get('HA_TOKEN', '')
    if not ha_url or not token:
        print('HA_URL and HA_TOKEN must be set', file=sys.stderr)
        return 2

    functions = open(args.file, encoding='utf-8').read()
    entry_id, subentry_id = find_subentry(ha_url, token, args.agent)
    print('agent %r -> subentry %s' % (args.agent, subentry_id))

    headers = {'Authorization': 'Bearer ' + token}
    base = ha_url + '/api/config/config_entries/subentries'
    start = requests.post(base + '/flow', headers=headers, json={'handler': [entry_id, 'conversation'], 'subentry_id': subentry_id}, timeout=30)
    if start.status_code != 200:
        print('could not start flow: %s %s' % (start.status_code, start.text[:200]), file=sys.stderr)
        return 1
    flow = start.json()
    flow_id = flow['flow_id']

    current = {}
    for field in flow.get('data_schema') or []:
        current[field['name']] = (field.get('description') or {}).get('suggested_value')
    current['functions'] = functions

    if args.dry_run:
        print('dry-run: fields that would be sent:', ', '.join(sorted(current)))
        return 0

    done = requests.post(base + '/flow/' + flow_id, headers=headers, json=current, timeout=60)
    if done.status_code != 200:
        print('could not save: %s %s' % (done.status_code, done.text[:200]), file=sys.stderr)
        return 1
    body = done.json()
    print('applied:', body.get('reason') or body.get('type'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
