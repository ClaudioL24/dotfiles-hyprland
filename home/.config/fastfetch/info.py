import json, os, subprocess, sys, time

def run(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()

def mon(output, tag):
    for m in json.loads(run("hyprctl", "monitors", "-j")):
        if m["name"] == output:
            print(f"{m['width']}x{m['height']} @ {round(m['refreshRate'])} Hz ({tag})")

def edad():
    born = int(run("stat", "-c", "%W", "/"))
    d, r = divmod(int(time.time()) - born, 86400)
    h, r = divmod(r, 3600)
    print(f"{d} d {h} h {r // 60} min")

def wm():
    d = json.loads(run("hyprctl", "version", "-j") or "{}")
    v = d.get("version") or d.get("tag", "").lstrip("v")
    print(f"\033[5D\033[38;2;232;232;232m\uf009\033[38;2;170;170;170m       Hyprland {v} (Wayland)")

def sesion():
    d, r = divmod(int(float(open("/proc/uptime").read().split()[0])), 86400)
    h, r = divmod(r, 3600)
    print(f"{d} d {h} h {r // 60} min")

globals()[sys.argv[1]](*sys.argv[2:])
