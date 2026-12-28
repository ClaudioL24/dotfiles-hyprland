import json, os, subprocess, sys, time, urllib.request
from icons import volume_icon, weather_icon

def out(text, tip=""):
    print(json.dumps({"text": text, "tooltip": tip}), flush=True)

def run(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout.strip()

def volume():
    s = run("wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@")
    try:
        v = round(float(s.split()[1]) * 100)
    except (IndexError, ValueError):
        v = 0
    out(volume_icon(0 if "MUTED" in s else v), f"Volumen: {v}%")

def watch_volume():
    volume()
    p = subprocess.Popen(["pactl", "subscribe"], stdout=subprocess.PIPE,
                         text=True, env={**os.environ, "LC_ALL": "C"})
    for line in p.stdout:
        if "sink" in line or "server" in line:
            volume()

def weather():
    while True:
        try:
            with urllib.request.urlopen("https://wttr.in/?format=j1", timeout=15) as r:
                c = json.load(r)["current_condition"][0]
            code, temp = c["weatherCode"], c["temp_C"]
            night = not 6 <= time.localtime().tm_hour < 18
            out(f"{weather_icon(code, night)}\u2009\n\u00a0{temp}°", c["weatherDesc"][0]["value"])
            time.sleep(900)
        except Exception:
            out("--", "Sin datos del clima")
            time.sleep(30)

{"volume": watch_volume, "weather": weather}[sys.argv[1]]()
