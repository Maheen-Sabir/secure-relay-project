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
 # with tls certificate:
- # with correct id and correct token :
- <img width="773" height="590" alt="image" src="https://github.com/user-attachments/assets/d681dcfd-cc57-40cf-a569-0e21fc0e997f" />
- <img width="1382" height="670" alt="image" src="https://github.com/user-attachments/assets/3264c2fa-ad11-462e-835a-56f6b1b88797" />
- <img width="687" height="547" alt="image" src="https://github.com/user-attachments/assets/35094e0f-ea0c-4773-be6f-e2847e2ab7d5" />
-  # with wrong token
-  <img width="1472" height="500" alt="image" src="https://github.com/user-attachments/assets/0eb15336-b52e-4963-b700-b0eb8a737c87" />
-  <img width="857" height="105" alt="image" src="https://github.com/user-attachments/assets/70969940-a249-426b-ab17-dc4a77a89ab9" />
-  <img width="745" height="437" alt="image" src="https://github.com/user-attachments/assets/0ac8bd1b-108b-4094-b505-8febe08ed817" />
-  # with no token , no Id
-  <img width="1425" height="332" alt="image" src="https://github.com/user-attachments/assets/236ce9a8-ebd4-40c8-99d6-fa226ef71167" />
-  <img width="730" height="267" alt="image" src="https://github.com/user-attachments/assets/52b451b6-7a42-4d52-b306-b9e6db7abc33" />
-  <img width="997" height="148" alt="image" src="https://github.com/user-attachments/assets/df9f04ed-8b9b-4acf-b481-90b6fc2ddae1" />
wireshark tracking:
 <img width="1602" height="693" alt="image" src="https://github.com/user-attachments/assets/5900549c-eed6-4367-9200-558b28d98c50" />

# without tls certificate:
 <img width="1488" height="462" alt="image" src="https://github.com/user-attachments/assets/9ed67c8b-ed01-4d75-b5e9-563531255782" />
 <img width="762" height="235" alt="image" src="https://github.com/user-attachments/assets/fc415402-2584-4871-bfef-de97cbe4bba9" />
 <img width="843" height="202" alt="image" src="https://github.com/user-attachments/assets/ae25ae15-0c3d-40b4-a393-d6fb291dbb44" />
 wireshark tracking:
  <img width="1526" height="672" alt="image" src="https://github.com/user-attachments/assets/f9d828a8-e79f-49c2-8c90-9ee93181a769" />






