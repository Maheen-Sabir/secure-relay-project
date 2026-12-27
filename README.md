# Project 3 – Mini Secure Relay for Remote Device Access (WSS)
<img width="528" height="516" alt="image" src="https://github.com/user-attachments/assets/3b802ddb-fa3e-40a5-ae57-1f90a602fe75" />

A vendor-neutral WebSocket / Secure WebSocket (WSS) relay, simulated medical device (`dev-01`), and technician CLI client (`tech-ali`) built in Python with the `websockets` library. Both endpoints connect **outward** to the relay on `localhost:9000` (modeling a device behind a hospital firewall/NAT), with token authentication, session pairing, bidirectional forwarding, RTT ping tracking, and metadata-only JSONL audit logging.

```text
technician (client.py)  --wss-->  RELAY (relay.py)  <--wss--  device simulator (device.py)
```

## Why a Relay?

Medical devices usually sit behind a firewall or NAT and cannot accept incoming connections. In this design, **both sides connect outward** to `relay.py`, which authenticates them, pairs the technician with the requested device, forwards messages in both directions, and records audit metadata without storing raw patient/telemetry payloads.

## Features

- **TLS (`wss://`) by default** on every connection (`ssl.SSLContext`, TLS 1.2 minimum)
- **Handshake & token authentication** (5-second hello timeout; rejected logins close with `4000` / `4001`)
- **Session pairing:** one active client per target device; offline (`4004`) and busy (`4009`) devices are refused
- **Bidirectional forwarding:** periodic `vitals` readings (`spo2`, `pulse`) flow to the client; commands (`ping`, `get_status`, `set_interval <sec>`) flow to the device
- **Audit logging (`audit.log`, JSON Lines):** records logins, failed logins, sessions, drops, and forwarded byte counts—without logging message contents
- **Latency measurement:** `ping` measures end-to-end RTT (`client -> relay -> device -> relay -> client`)

## Project Structure

```text
secure-relay-project/
├── relay.py        # WSS/WS relay server, auth, pairing, forwarding & audit.log
├── device.py       # Simulated pulse oximeter client (dev-01)
├── client.py       # Interactive technician CLI client (tech-ali)
├── .gitignore      # Excludes private keys, logs, venv, and cache files
└── README.md
```

## Protocol & Commands

### Close Codes

| Code | Reason | Trigger |
| :--- | :--- | :--- |
| `4000` | `bad hello` | Invalid JSON or missing `role` / `id` / `token` within 5 seconds |
| `4001` | `authentication failed` | Unknown ID or mismatched token |
| `4004` | `device offline` | Requested `target` device is not connected |
| `4009` | `device already in use` | Another client is already controlling `target` |

### Commands & Messages

| Source | Type / Command | Purpose |
| :--- | :--- | :--- |
| `device.py` | `vitals` | Sends `spo2` and `pulse` every `interval` seconds (default `3s`) |
| `client.py` | `ping` | Measures end-to-end RTT (`client -> relay -> device -> relay -> client`) |
| `client.py` | `get_status` | Requests device `battery` and current `interval` |
| `client.py` | `set_interval <sec>` | Updates telemetry interval (minimum `1` second) and returns `ack` |
| `client.py` | `quit` | Closes the client WebSocket session |

## Prerequisites

- **Python 3** with `websockets` installed
- **TLS certificate & key** (`cert.pem` and `key.pem`) in the project directory (for example, from Project 1 or generated via OpenSSL)
- **Wireshark** (optional, for comparing `wss://` vs. `--no-tls` `ws://` on `tcp.port == 9000`)

## Getting Started

### 1. Install Dependencies

```bash
pip install websockets
```

### 2. Prepare TLS Certificates

Copy `cert.pem` and `key.pem` from Project 1 (or generate new ones for `localhost` with OpenSSL). Keep `key.pem` and `audit.log` out of GitHub via `.gitignore`.

### 3. Run with TLS (`wss://`)

Terminal 1 (Relay):
```bash
python3 relay.py
```

Terminal 2 (Device):
```bash
python3 device.py
```

Terminal 3 (Client):
```bash
python3 client.py
```

Interactive commands in `client.py`: `ping`, `get_status`, `set_interval 5`, `quit`.

### 4. Test Auth Failures & Plain `ws://` Comparison

```bash
# Failed authentication (4001)
python3 client.py --token wrong

# Plain WebSocket mode for Wireshark comparison
python3 relay.py --no-tls
python3 device.py --no-tls
python3 client.py --no-tls
```

## Results & Captures

- **Typical `ping` RTT through the relay:** _Add your observed value from the terminal output_
- **Audit log example (`audit.log`):** _Add a sanitized JSONL sample from your run (avoiding real secrets)_

### With TLS (`wss://`)

#### Valid ID & Token
<img width="773" height="590" alt="WSS valid session screenshot 1" src="https://github.com/user-attachments/assets/d681dcfd-cc57-40cf-a569-0e21fc0e997f" />
<img width="1382" height="670" alt="WSS valid session screenshot 2" src="https://github.com/user-attachments/assets/3264c2fa-ad11-462e-835a-56f6b1b88797" />
<img width="687" height="547" alt="WSS valid session screenshot 3" src="https://github.com/user-attachments/assets/35094e0f-ea0c-4773-be6f-e2847e2ab7d5" />

#### Wrong Token
<img width="1472" height="500" alt="WSS wrong token screenshot 1" src="https://github.com/user-attachments/assets/0eb15336-b52e-4963-b700-b0eb8a737c87" />
<img width="857" height="105" alt="WSS wrong token screenshot 2" src="https://github.com/user-attachments/assets/70969940-a249-426b-ab17-dc4a77a89ab9" />
<img width="745" height="437" alt="WSS wrong token screenshot 3" src="https://github.com/user-attachments/assets/0ac8bd1b-108b-4094-b505-8febe08ed817" />

#### Missing Token / Missing ID
<img width="1425" height="332" alt="WSS missing credentials screenshot 1" src="https://github.com/user-attachments/assets/236ce9a8-ebd4-40c8-99d6-fa226ef71167" />
<img width="730" height="267" alt="WSS missing credentials screenshot 2" src="https://github.com/user-attachments/assets/52b451b6-7a42-4d52-b306-b9e6db7abc33" />
<img width="997" height="148" alt="WSS missing credentials screenshot 3" src="https://github.com/user-attachments/assets/df9f04ed-8b9b-4acf-b481-90b6fc2ddae1" />

#### Wireshark Capture (`wss://`)
<img width="1602" height="693" alt="Wireshark WSS capture" src="https://github.com/user-attachments/assets/5900549c-eed6-4367-9200-558b28d98c50" />

### Without TLS (`ws://`, `--no-tls`)

<img width="1488" height="462" alt="WS no-tls screenshot 1" src="https://github.com/user-attachments/assets/9ed67c8b-ed01-4d75-b5e9-563531255782" />
<img width="762" height="235" alt="WS no-tls screenshot 2" src="https://github.com/user-attachments/assets/fc415402-2584-4871-bfef-de97cbe4bba9" />
<img width="843" height="202" alt="WS no-tls screenshot 3" src="https://github.com/user-attachments/assets/ae25ae15-0c3d-40b4-a393-d6fb291dbb44" />

#### Wireshark Capture (`ws://`)
<img width="1526" height="672" alt="Wireshark WS capture" src="https://github.com/user-attachments/assets/f9d828a8-e79f-49c2-8c90-9ee93181a769" />

## Limitations & Next Steps

- Demo tokens and IDs are hardcoded in `relay.py`, `device.py`, and `client.py`; use per-device secrets, mutual TLS, or OAuth in production.
- Sessions and device mappings live in memory in a single relay process (no horizontal scaling).
- Possible extensions: client certificate authentication (mTLS), Docker Compose deployment, reverse-proxy TLS termination (e.g., Nginx), and latency load testing.



