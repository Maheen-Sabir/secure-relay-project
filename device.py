"""
Project 3 - Simulated medical device (pulse oximeter)

It connects OUT to the relay, sends vital signs every few seconds,
and answers commands from the technician: ping, get_status, set_interval <sec>.

Run:   python device.py            (wss)
       python device.py --no-tls
"""
import asyncio
import json
import random
import ssl
import sys

import websockets

RELAY = "localhost:9000"
DEVICE_ID = "dev-01"
TOKEN = "device-secret-01"

interval = 3  # seconds between readings


async def send_vitals(ws):
    while True:
        await asyncio.sleep(interval)
        reading = {"type": "vitals", "device": DEVICE_ID,
                   "spo2": random.randint(95, 99), "pulse": random.randint(65, 85)}
        await ws.send(json.dumps(reading))


async def handle_commands(ws):
    global interval
    async for raw in ws:
        msg = json.loads(raw)
        if msg.get("type") != "command":
            print("relay:", msg)
            continue
        cmd = msg.get("cmd", "")
        print("command received:", cmd)
        if cmd == "ping":
            reply = {"type": "pong", "id": msg.get("id")}
        elif cmd == "get_status":
            reply = {"type": "status", "device": DEVICE_ID, "battery": 87, "interval": interval}
        elif cmd.startswith("set_interval"):
            try:
                interval = max(1, int(cmd.split()[1]))
                reply = {"type": "ack", "cmd": cmd, "interval": interval}
            except (IndexError, ValueError):
                reply = {"type": "error", "error": "usage: set_interval <seconds>"}
        else:
            reply = {"type": "error", "error": f"unknown command: {cmd}"}
        await ws.send(json.dumps(reply))


async def main():
    use_tls = "--no-tls" not in sys.argv
    ssl_context = ssl.create_default_context(cafile="cert.pem") if use_tls else None
    url = f"{'wss' if use_tls else 'ws'}://{RELAY}"
    async with websockets.connect(url, ssl=ssl_context) as ws:
        await ws.send(json.dumps({"role": "device", "id": DEVICE_ID, "token": TOKEN}))
        print(f"{DEVICE_ID} connected to relay at {url}")
        await asyncio.gather(send_vitals(ws), handle_commands(ws))


if __name__ == "__main__":
    asyncio.run(main())
