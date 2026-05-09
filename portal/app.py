from flask import Flask, render_template_string
from flask_socketio import SocketIO
import paho.mqtt.client as mqtt
import json, threading, time

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")
alerts = []

# reliability stats
stats = {"total": 0, "total_latency": 0.0}

HTML = """
<!DOCTYPE html>
<html>
<head>
  <title>🚨 Accident Alert Portal</title>
  <script src="https://cdn.socket.io/4.6.0/socket.io.min.js"></script>
  <style>
    body { font-family: monospace; background: #0a0a0a; color: #00ff00; padding: 20px; }
    h1 { color: #ff4444; }
    .alert-box { border: 1px solid #ff4444; padding: 15px;
                 margin: 10px 0; border-radius: 5px; background: #1a0000; }
    .stats-box { border: 1px solid #00ff00; padding: 10px;
                 margin: 10px 0; border-radius: 5px; }
    .ok { color: #aaa; font-size: 12px; }
  </style>
</head>
<body>
  <h1>🚨 5G Accident Alert Portal</h1>
  <div class="stats-box">
    <b>📊 Reliability Stats</b><br>
    Total Alerts: <span id="total">0</span> |
    Avg Latency: <span id="avg_lat">—</span> ms
  </div>
  <p class="ok">Listening for V2X crash events via simulated 5G...</p>
  <div id="alerts">
    {% for a in alerts %}
    <div class="alert-box">
      <b>🚗 Vehicle:</b> {{ a.vehicle_id }}<br>
      <b>📍 Location:</b> X={{ a.x }}, Y={{ a.y }}<br>
      <b>💥 Speed Before Impact:</b> {{ a.speed }} km/h<br>
      <b>⏱ Time:</b> {{ a.time }}<br>
      <b>📡 5G Latency:</b> {{ a.latency_ms }} ms
    </div>
    {% endfor %}
  </div>
  <script>
    var socket = io();
    var total = 0, totalLat = 0;
    socket.on('new_alert', function(data) {
      // update stats
      total++;
      totalLat += data.latency_ms;
      document.getElementById('total').innerText = total;
      document.getElementById('avg_lat').innerText = (totalLat/total).toFixed(2);
      // add alert box
      var div = document.createElement('div');
      div.className = 'alert-box';
      div.innerHTML =
        '<b>🚗 Vehicle:</b> ' + data.vehicle_id +
        '<br><b>📍 Location:</b> X=' + data.x + ', Y=' + data.y +
        '<br><b>💥 Speed Before Impact:</b> ' + data.speed + ' km/h' +
        '<br><b>⏱ Time:</b> ' + data.time +
        '<br><b>📡 5G Latency:</b> ' + data.latency_ms + ' ms';
      document.getElementById('alerts').prepend(div);
    });
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML, alerts=alerts)

def on_mqtt_message(client, userdata, msg):
    recv_ts = time.time()                                          # ← real receive time
    data = json.loads(msg.payload)
    data["latency_ms"] = round((recv_ts - data["timestamp"]) * 1000, 2)  # ← real latency
    alerts.insert(0, data)
    stats["total"] += 1
    stats["total_latency"] += data["latency_ms"]
    avg = round(stats["total_latency"] / stats["total"], 2)
    print(f"[ALERT] Latency={data['latency_ms']}ms | Avg={avg}ms | Total={stats['total']}")
    socketio.emit("new_alert", data)

def mqtt_thread():
    c = mqtt.Client()
    c.on_message = on_mqtt_message
    c.connect("localhost", 1883)
    c.subscribe("accident/alert")
    c.loop_forever()

threading.Thread(target=mqtt_thread, daemon=True).start()

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5050, debug=False)
