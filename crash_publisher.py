import carla
import paho.mqtt.client as mqtt
import json, time, datetime

MACHINE_B_IP = "192.168.x.x"

mqttc = mqtt.Client()
mqttc.connect(MACHINE_B_IP, 1883)
mqttc.loop_start()
print(f"[INFO] MQTT connected to {MACHINE_B_IP}:1883")

client = carla.Client("localhost", 2000)
client.set_timeout(10.0)
world = client.get_world()

bp_lib = world.get_blueprint_library()
car_bp = bp_lib.find("vehicle.tesla.model3")
spawn_pt = world.get_map().get_spawn_points()[0]
vehicle = world.spawn_actor(car_bp, spawn_pt)
vehicle.set_autopilot(True)
print("[INFO] Car spawned, autopilot ON")

last_speed = 0.0
crash_sent = False

col_bp = bp_lib.find("sensor.other.collision")
col_sensor = world.spawn_actor(col_bp, carla.Transform(), attach_to=vehicle)

def on_collision(event):
    global crash_sent, last_speed
    if crash_sent:
        return
    crash_sent = True
    t = vehicle.get_transform()
    send_ts = time.time()
    payload = {
        "vehicle_id": "CAR_001",
        "x": round(t.location.x, 2),
        "y": round(t.location.y, 2),
        "speed": round(last_speed, 1),
        "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "timestamp": send_ts,
        "latency_ms": 0
    }
    mqttc.publish("accident/alert", json.dumps(payload), qos=0)
    print(f"[CRASH] Sent → speed={payload['speed']}km/h loc=({payload['x']},{payload['y']})")
    time.sleep(3)
    crash_sent = False

col_sensor.listen(on_collision)
print("[INFO] Monitoring crashes... Ctrl+C to stop")

try:
    while True:
        v = vehicle.get_velocity()
        last_speed = 3.6 * (v.x**2 + v.y**2 + v.z**2)**0.5
        time.sleep(0.05)
finally:
    col_sensor.destroy()
    vehicle.destroy()
    mqttc.loop_stop()