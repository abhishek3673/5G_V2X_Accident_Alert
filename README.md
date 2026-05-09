# 5G-Enabled V2X Accident Alert System

Real-time vehicle accident detection and alerting system using a simulated 5G network, autonomous driving simulation, and a live web portal.

---

## Architecture

```
MACHINE A (Windows)                  MACHINE B (Windows + WSL2)
├── CARLA 0.9.16 (car simulation)    ├── Free5GC (5G Core Network)
├── crash_publisher.py               ├── UERANSIM (gNB + UE simulation)
└── force_crash.py                   ├── Mosquitto (MQTT Broker)
                                     └── Flask Portal (live alerts)

Both machines connected over LAN
```

---

## Tools Used

| Tool | Role |
|---|---|
| CARLA 0.9.16 | Autonomous driving simulator |
| Free5GC | Open-source 3GPP 5G SA core network |
| UERANSIM | Simulated 5G gNB (tower) and UE (car modem) |
| Mosquitto | MQTT broker for V2X messaging |
| Flask + SocketIO | Real-time web alert portal |
| Docker | Containerised Free5GC deployment |
| ROS2 Jazzy | V2X middleware bridge |
| Python | Crash detection and message publishing |
| WSL2 | Linux environment on Windows |

---

## Flow

```
CARLA car crashes
      ↓
Collision sensor fires → Python captures speed, GPS, timestamp
      ↓
MQTT publish → "accident/alert" topic
      ↓
Mosquitto broker routes message
      ↓
Flask portal receives → calculates latency → updates browser live
```

---

## Project Structure

```
5G-V2X-Accident-Alert/
├── carla/
│   ├── crash_publisher.py     ← crash detection + MQTT publisher
│   └── force_crash.py         ← manual crash trigger for testing
├── portal/
│   └── app.py                 ← Flask real-time alert portal
├── requirements.txt
└── README.md
```

---

## Setup — Machine B (WSL2)

### 1. Free5GC
```bash
git clone https://github.com/free5gc/free5gc-compose.git
cd free5gc-compose
# edit config/upfcfg.yaml: set forwarder to gtpudp
docker compose up -d
```

### 2. Mosquitto
```bash
sudo apt install mosquitto mosquitto-clients
# edit /etc/mosquitto/mosquitto.conf:
# listener 1883 0.0.0.0
# allow_anonymous true
sudo systemctl start mosquitto
```

### 3. Portal
```bash
pip install flask flask-socketio paho-mqtt --break-system-packages
cd portal
python3 app.py
```

---

## Setup — Machine A (Windows)

```cmd
pip install carla==0.9.16 paho-mqtt
```

Edit `crash_publisher.py`:
```python
MACHINE_B_IP = "192.168.x.x"  # ← Machine B WiFi IP
```

---

## Run Order

| Step | Machine | Command |
|---|---|---|
| 1 | B WSL2 | `docker compose up -d` |
| 2 | B WSL2 | `sudo systemctl start mosquitto` |
| 3 | B WSL2 | `python3 portal/app.py` |
| 4 | A | Launch `CarlaUE4.exe` → wait 60s |
| 5 | A | `python crash_publisher.py` |
| 6 | A | `python force_crash.py` (to trigger crash) |

Portal: `http://MACHINE_B_IP:5050`

---

## Results

- End-to-end latency measured: ~1.3s over WiFi LAN
- 95+ alerts successfully received in testing
- Full 3GPP 5G control plane operational (AMF, SMF, NRF, UERANSIM)

---

## Future Scope

- Replace UERANSIM UE with Raspberry Pi + real 5G modem
- Add ML-based crash severity classification
- Integrate with emergency services API for auto-dispatch
- Deploy portal on AWS for scalability
- Extend to V2V communication between multiple vehicles

---

## Resume

> Simulated a full 3GPP 5G core network using Free5GC and UERANSIM to enable real-time V2X communication between CARLA autonomous vehicles and a live accident alert portal. Built Python collision detection engine publishing crash events over MQTT via simulated 5G with measured end-to-end latency. Created real-time Flask web portal with reliability statistics across a two-machine distributed architecture.
