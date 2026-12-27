"""
Project 3 - Mini secure relay (WSS)

    technician (client)  --wss-->  RELAY  <--wss--  medical device (simulator)

Both sides connect OUT to the relay (the device never accepts incoming connections,
just like a real device behind a hospital firewall/NAT). The relay checks a token,
pairs the client with the device it asks for, forwards messages in both directions,
and writes every event to an audit log (audit.log, one JSON object per line).

Run:   python relay.py            (wss, needs cert.pem + key.pem)
       python relay.py --no-tls   (plain ws, only for Wireshark comparison)
"""
import asyncio
import json
import ssl
import sys
from datetime import datetime, timezone

import websockets

HOST = "localhost"
PORT = 9000
AUDIT_FILE = "audit.log"

# Demo tokens. In a real system these would be per-user/per-device secrets
# stored safely (or replaced by client certificates / OAuth), never in code.
DEVICE_TOKENS = {"dev-01": "device-secret-01"}
CLIENT_TOKENS = {"tech-ali": "client-secret-ali"}

devices = {}  # device_id -> websocket of the connected device
clients = {}  # device_id -> websocket of the client currently controlling it


def audit(event, **fields):
    """Append one audit record. We log metadata (who, what, when, size), not the
    message content, because medical data should not end up in log files."""
    record = {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "event": event, **fields}
    with open(AUDIT_FILE, "a") as f:
        f.write(json.dumps(record) + "\n")
    print(record)


async def forward(src, dst_lookup, src_name, direction):
    """Forward every message from src to whoever dst_lookup() returns."""
    async for message in src:
        dst = dst_lookup()
        if dst is None:
            await src.send(json.dumps({"type": "error", "error": "peer not connected"}))
            audit("drop", who=src_name, direction=direction, bytes=len(message))
            continue
        await dst.send(message)
        audit("forward", who=src_name, direction=direction, bytes=len(message))


async def handler(ws):
    ip = ws.remote_address[0]
    # 1. The first message must be a "hello" with role, id and token (5 s limit)
    try:
        hello = json.loads(await asyncio.wait_for(ws.recv(), timeout=5))
        role, ident, token = hello["role"], hello["id"], hello["token"]
    except Exception:
        audit("bad_hello", ip=ip)
        await ws.close(code=4000, reason="bad hello")
        return

    # 2. Authentication
    table = DEVICE_TOKENS if role == "device" else CLIENT_TOKENS if role == "client" else {}
    if ident not in table or table[ident] != token:
        audit("auth_failed", role=role, id=ident, ip=ip)
        await ws.close(code=4001, reason="authentication failed")
        return
    audit("auth_ok", role=role, id=ident, ip=ip)

    # 3. Pair and forward
    if role == "device":
        devices[ident] = ws
        await ws.send(json.dumps({"type": "welcome", "msg": "registered at relay"}))
        try:
            await forward(ws, lambda: clients.get(ident), ident, "device->client")
        except websockets.ConnectionClosed:
            pass
        finally:
            devices.pop(ident, None)
            audit("disconnect", role=role, id=ident)

    else:  # client
        target = hello.get("target")
        if target not in devices:
            audit("target_offline", id=ident, target=target)
            await ws.close(code=4004, reason="device offline")
            return
        if target in clients:
            audit("target_busy", id=ident, target=target)
            await ws.close(code=4009, reason="device already in use")
            return
        clients[target] = ws
        audit("session_start", client=ident, device=target)
        await ws.send(json.dumps({"type": "welcome", "msg": f"connected to {target}"}))
        try:
            await forward(ws, lambda: devices.get(target), ident, "client->device")
        except websockets.ConnectionClosed:
            pass
        finally:
            clients.pop(target, None)
            audit("session_end", client=ident, device=target)


async def main():
    ssl_context = None
    if "--no-tls" not in sys.argv:
        ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ssl_context.minimum_version = ssl.TLSVersion.TLSv1_2
        ssl_context.load_cert_chain("cert.pem", "key.pem")
    scheme = "wss" if ssl_context else "ws"
    async with websockets.serve(handler, HOST, PORT, ssl=ssl_context):
        print(f"Relay running on {scheme}://{HOST}:{PORT}")
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
