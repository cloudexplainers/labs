"""A pretend house with eight smart devices.

The devices announce themselves over MQTT, the way Zigbee2MQTT and many real gadgets do, so Home Assistant cannot tell them from
real ones. This program is only the house: what the light does when you walk in is up to Home Assistant.
"""
import json
import os
import queue
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import paho.mqtt.client as mqtt

HERE = Path(__file__).resolve().parent
BROKER = os.environ.get("BROKER", "broker")
MOTION_CLEAR = float(os.environ.get("MOTION_CLEAR", "10"))      # seconds without movement before the sensor says "clear"
SPOTS = {"bed": ("bedroom", 310), "bathroom": ("bathroom", 905), "sofa": ("living", 470), "kitchen": ("kitchen", 850)}
WALK = 210.0                                                     # drawing units a second
# one wash, squeezed into 80 seconds: (until second, watts, what the machine is doing)
WASH = [(6, 9, "filling"), (26, 2050, "heating"), (38, 180, "washing"), (50, 2, "soaking"), (62, 160, "rinsing"), (80, 430, "spinning")]

lock = threading.RLock()
S = {
    "night": True, "ha": False, "door": False, "temp": 20.5, "hum": 46,
    "lights": {r: {"on": False, "b": 255, "k": 2700} for r in ("bedroom", "bathroom", "living", "kitchen")},
    "person": {"at": "bed", "from": "bed", "left": 0.0, "wave": 0.0, "sit": False},
    "motion": False, "wash": None, "watts": 1, "doing": "off",
}
S["lights"]["bedroom"]["b"] = 120
moved_at = 0.0
clients: list[queue.Queue] = []
log_t0 = {"motion": 0.0}

BASE = "house"
NAMES = {"bedroom": "Bedroom", "bathroom": "Bathroom", "living": "Living Room", "kitchen": "Kitchen"}


def dev(id_, name, model, area):
    return {"dev": {"ids": [id_], "name": name, "mf": "Practice House", "mdl": model, "sa": area}, "o": {"name": "practice-house"},
            "avty_t": f"{BASE}/online"}


def discovery():
    """One announcement per device: who I am, what I can do, where my messages are."""
    for r, area in NAMES.items():
        id_ = f"{r}_light"
        name = "Bedroom lamp" if r == "bedroom" else f"{area.capitalize()} light"
        yield id_, {**dev(id_, name, "Smart bulb", area), "cmps": {"light": {
            "p": "light", "name": None, "uniq_id": id_, "def_ent_id": f"light.{id_}" if r != "bedroom" else "light.bedroom_lamp",
            "schema": "json", "brightness": True, "sup_clrm": ["color_temp"], "clr_temp_k": True, "min_k": 2200, "max_k": 6500,
            "stat_t": f"{BASE}/{id_}", "cmd_t": f"{BASE}/{id_}/set"}}}
    yield "bathroom_motion", {**dev("bathroom_motion", "Bathroom motion sensor", "Motion sensor", "Bathroom"), "stat_t": f"{BASE}/bathroom_motion", "cmps": {
        "motion": {"p": "binary_sensor", "dev_cla": "motion", "uniq_id": "bathroom_motion", "val_tpl": "{{ value_json.motion }}", "def_ent_id": "binary_sensor.bathroom_motion"},
        "lux": {"p": "sensor", "dev_cla": "illuminance", "name": "Brightness", "unit_of_meas": "lx", "stat_cla": "measurement", "uniq_id": "bathroom_lux", "val_tpl": "{{ value_json.lux }}", "def_ent_id": "sensor.bathroom_brightness"},
        "bat": {"p": "sensor", "dev_cla": "battery", "unit_of_meas": "%", "uniq_id": "bathroom_motion_battery", "ent_cat": "diagnostic", "val_tpl": "{{ value_json.battery }}", "def_ent_id": "sensor.bathroom_motion_battery"}}}
    yield "front_door", {**dev("front_door", "Front door sensor", "Contact sensor", "Living Room"), "stat_t": f"{BASE}/front_door", "cmps": {
        "door": {"p": "binary_sensor", "dev_cla": "door", "uniq_id": "front_door", "def_ent_id": "binary_sensor.front_door"}}}
    yield "washing_machine", {**dev("washing_machine", "Washing machine plug", "Smart plug with power meter", "Kitchen"), "stat_t": f"{BASE}/washing_machine", "cmps": {
        "power": {"p": "sensor", "dev_cla": "power", "unit_of_meas": "W", "stat_cla": "measurement", "uniq_id": "washing_machine_power", "def_ent_id": "sensor.washing_machine_power"}}}
    yield "living_temperature", {**dev("living_temperature", "Living room thermometer", "Temperature sensor", "Living Room"), "stat_t": f"{BASE}/living_temperature", "cmps": {
        "t": {"p": "sensor", "dev_cla": "temperature", "unit_of_meas": "°C", "stat_cla": "measurement", "uniq_id": "living_temperature", "val_tpl": "{{ value_json.t }}", "def_ent_id": "sensor.living_room_temperature"},
        "h": {"p": "sensor", "dev_cla": "humidity", "unit_of_meas": "%", "stat_cla": "measurement", "uniq_id": "living_humidity", "val_tpl": "{{ value_json.h }}", "def_ent_id": "sensor.living_room_humidity"}}}


def say(text):
    print(time.strftime("%H:%M:%S") + f".{int(time.time() * 1000) % 1000:03d}  {text}", flush=True)


def pub(topic, value):
    m.publish(f"{BASE}/{topic}", value if isinstance(value, str) else json.dumps(value), qos=1, retain=True)


def pub_light(r):
    li = S["lights"][r]
    pub(f"{r}_light", {"state": "ON" if li["on"] else "OFF", "brightness": li["b"], "color_mode": "color_temp", "color_temp": li["k"]})


def lux():
    li = S["lights"]["bathroom"]
    return (320 if not S["night"] else 3) + (round(90 * li["b"] / 255) if li["on"] else 0)


def pub_motion():
    pub("bathroom_motion", {"motion": "ON" if S["motion"] else "OFF", "lux": lux(), "battery": 94})


def pub_all():
    for id_, cfg in discovery():
        m.publish(f"homeassistant/device/{id_}/config", json.dumps(cfg), qos=1, retain=True)
    pub("online", "online")
    for r in NAMES:
        pub_light(r)
    pub_motion()
    pub("front_door", "ON" if S["door"] else "OFF")
    pub("washing_machine", str(S["watts"]))
    pub("living_temperature", {"t": S["temp"], "h": S["hum"]})


def on_connect(c, *_):
    c.subscribe([(f"{BASE}/+/set", 1), ("homeassistant/status", 1)])
    with lock:
        pub_all()
    say("house: 8 devices announced")


def on_message(c, _, msg):
    with lock:
        if msg.topic == "homeassistant/status":
            S["ha"] = msg.payload == b"online"
            say(f"Home Assistant is {msg.payload.decode()}")
            if S["ha"]:
                pub_all()
        else:
            r = msg.topic.split("/")[1].removesuffix("_light")
            order = json.loads(msg.payload)
            li = S["lights"][r]
            was = li["on"]
            li["on"] = order.get("state", "ON") == "ON"
            li["b"] = order.get("brightness", li["b"])
            li["k"] = order.get("color_temp", li["k"])
            pub_light(r)
            if r == "bathroom":
                pub_motion()
            extra = f", {round((time.time() - log_t0['motion']) * 1000)} ms after the motion" if r == "bathroom" and li["on"] and not was and time.time() - log_t0["motion"] < 5 else ""
            say(f"order from Home Assistant: {r} light {'on' if li['on'] else 'off'} at {round(li['b'] / 2.55)}%{extra}")
    push()


def push():
    data = json.dumps(S)
    for q in list(clients):
        q.put(data)


def where():
    """Which room the person is in right now, and whether they are walking."""
    p = S["person"]
    r0, x0 = SPOTS[p["from"]]
    r1, x1 = SPOTS[p["at"]]
    if not p["left"]:
        return r1, False
    gone = time.time() - p["left"]
    if {r0, r1} <= {"bedroom", "bathroom"} or {r0, r1} <= {"living", "kitchen"}:
        x = x0 + (WALK * gone if x1 > x0 else -WALK * gone)
        door = 707 if "bedroom" in (r0, r1) else 657
        if gone * WALK >= abs(x1 - x0):
            return r1, False
        return (r1 if (x > door) == (x1 > door) else r0), True
    return (r1, gone < 1.6)


def tick():
    global moved_at
    last_w = 0.0
    while True:
        time.sleep(0.05)
        now, changed = time.time(), False
        with lock:
            room, moving = where()
            if room == "bathroom" and (moving or now - S["person"]["wave"] < 1.6):
                moved_at = now
            motion = now - moved_at < MOTION_CLEAR
            if motion != S["motion"]:
                S["motion"], changed = motion, True
                if motion:
                    log_t0["motion"] = now
                pub_motion()
                say("bathroom sensor: " + ("motion" if motion else "clear"))
            if S["wash"] and now - last_w >= 1:
                last_w, gone = now, now - S["wash"]
                step = next((s for s in WASH if gone < s[0]), None)
                watts, doing = (step[1], step[2]) if step else (1, "off")
                if step and watts > 5:
                    watts += int(gone * 7) % 9 - 4
                if doing != S["doing"]:
                    say(f"washing machine: {doing if step else 'finished'}, {watts} W")
                S["watts"], S["doing"], changed = watts, doing, True
                if not step:
                    S["wash"] = None
                pub("washing_machine", str(watts))
        if changed:
            push()


def do(what):
    with lock:
        p = S["person"]
        if what in SPOTS and what != p["at"]:
            p.update({"from": p["at"], "at": what, "left": time.time(), "sit": False})
        elif what == "sit":
            p["sit"] = True
        elif what == "wave":
            p["wave"] = time.time()
        elif what in ("night", "day"):
            S["night"] = what == "night"
            pub_motion()
        elif what == "door":
            S["door"] = not S["door"]
            pub("front_door", "ON" if S["door"] else "OFF")
        elif what == "wash":
            S["wash"] = time.time()
        elif what == "reset":                       # start again: straight back to bed, lights off, bulbs at full brightness
            p.update({"from": "bed", "at": "bed", "left": 0.0, "sit": False, "wave": 0.0})
            for r, li in S["lights"].items():
                li.update({"on": False, "b": 255, "k": 2700})
                pub_light(r)
            pub_motion()
    push()


class Web(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        if self.path == "/events":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            q = queue.Queue()
            q.put(json.dumps(S))
            clients.append(q)
            try:
                while True:
                    try:
                        self.wfile.write(f"data: {q.get(timeout=10)}\n\n".encode())
                    except queue.Empty:
                        self.wfile.write(b": still here\n\n")
                    self.wfile.flush()
            except OSError:
                clients.remove(q)
            return
        name = {"/": "index.html", "/house.js": "house.js"}.get(self.path.split("?")[0])
        self.send_response(200 if name else 404)
        self.send_header("Content-Type", "text/javascript" if name == "house.js" else "text/html; charset=utf-8")
        self.end_headers()
        if name:
            self.wfile.write((HERE / name).read_bytes())

    def do_POST(self):
        do(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode())
        self.send_response(204)
        self.end_headers()


m = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="practice-house")
m.will_set(f"{BASE}/online", "offline", qos=1, retain=True)
m.on_connect, m.on_message = on_connect, on_message
m.connect_async(BROKER)
m.loop_start()
threading.Thread(target=tick, daemon=True).start()
say("practice house: http://localhost:8080")
ThreadingHTTPServer(("", 8080), Web).serve_forever()
