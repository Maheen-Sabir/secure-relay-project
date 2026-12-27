# Project 3 – Mini Secure Relay for Remote Device Access (WSS)

A small, vendor-neutral relay that lets a technician reach a (simulated) medical device over Secure WebSockets, with authentication and an audit log.

```
technician (client.py)  --wss-->  RELAY (relay.py)  <--wss--  device simulator (device.py)
```

## Why a relay?
Medical devices usually sit behind a hospital firewall/NAT and cannot accept incoming connections. In this design **both sides connect outward** to the relay, which pairs them and forwards messages in both directions.

## Features
- **TLS (wss://)** on every connection, TLS 1.2 minimum
- **Token authentication** for devices and clients (rejected logins are closed with code 4001)
- **Session pairing:** one client per device; offline (4004) and busy (4009) devices are refused
- **Bidirectional forwarding:** device readings flow to the client; commands flow to the device
- **Audit log** (`audit.log`, JSON Lines): logins, failed logins, sessions, and every forwarded message with direction and size. Message content is **not** logged, so patient data does not end up in log files
- **Latency measurement:** `ping` measures round-trip time client → relay → device → relay → client

## Run
```bash
pip install websockets
# Use the cert.pem and key.pem from Project 1 (or create new ones with the openssl command there)

python relay.py        # terminal 1
python device.py       # terminal 2
python client.py       # terminal 3, then type: ping | get_status | set_interval 5 | quit

python client.py --token wrong   # test a failed login, then check audit.log
```
Add `--no-tls` to all three to compare plain `ws://` traffic in Wireshark.

## Limitations and next steps
- Tokens are hard-coded for the demo; a real system would use per-device secrets, client certificates (mutual TLS) or OAuth
- One relay process, kept in memory; no horizontal scaling
- Possible extensions: mutual TLS for devices, Docker Compose deployment, a reverse proxy (Nginx) for TLS termination, load testing of latency

## Results
<!-- Fill in after testing -->
- Typical ping RTT through the relay:
- Audit log example:
