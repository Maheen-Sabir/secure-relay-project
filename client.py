Project 3 - Technician client

Connects to the relay, asks for device dev-01, shows its readings,
and lets you type commands:
    ping             -> measures round-trip time client -> relay -> device -> relay -> client
    get_status
    set_interval 5
    quit

Run:   python client.py            (wss)
       python client.py --no-tls
       python client.py --token wrong     (to test a failed login)
"""
import asyncio
import json
import ssl
import sys
import time

import websockets

RELAY = "localhost:9000"
CLIENT_ID = "tech-ali"
TOKEN = "client-secret-ali"
TARGET = "dev-01"

pings = {}  # ping id -> send time


async def receive_loop(ws):
    async for raw in ws:
        msg = json.loads(raw)
        if msg.get("type") == "pong":
            t0 = pings.pop(msg.get("id"), None)
            if t0:
                print(f"\n  <- pong  RTT = {(time.perf_counter() - t0) * 1000:.2f} ms")
        else:
            print(f"\n  <- {msg}")


async def send_loop(ws):
    n = 0
    while True:
        text = (await asyncio.to_thread(input, "> ")).strip()
        if text == "quit":
            await ws.close()
            return
        if not text:
            continue
        n += 1
        if text == "ping":
            pings[n] = time.perf_counter()
        await ws.send(json.dumps({"type": "command", "cmd": text, "id": n}))


async def main():
    use_tls = "--no-tls" not in sys.argv
    token = None if "--no-token" in sys.argv else sys.argv[sys.argv.index("--token") + 1] if "--token" in sys.argv else TOKEN
    client_id = sys.argv[sys.argv.index("--id") + 1] if "--id" in sys.argv else CLIENT_ID
    ssl_context = ssl.create_default_context(cafile="cert.pem") if use_tls else None
    url = f"{'wss' if use_tls else 'ws'}://{RELAY}"
    async with websockets.connect(url, ssl=ssl_context) as ws:
        await ws.send(json.dumps({"role": "client", "id": client_id, "token": token, "target": TARGET}))
        receiver = asyncio.create_task(receive_loop(ws))
        try:
            await send_loop(ws)
        except websockets.ConnectionClosed as e:
            print(f"connection closed by relay: code={e.rcvd.code if e.rcvd else '?'} "
                  f"reason={e.rcvd.reason if e.rcvd else ''}")
        receiver.cancel()
        if ws.close_code and ws.close_code >= 4000:
            print(f"relay refused: code={ws.close_code} reason={ws.close_reason}")


if __name__ == "__main__":
    asyncio.run(main())
