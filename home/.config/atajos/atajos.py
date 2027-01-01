#!/usr/bin/env python3
"""Hoja flotante de atajos. Se genera cada vez desde binds.lua."""

import os, re, signal, subprocess, sys
from ctypes import CDLL

CDLL("libgtk-layer-shell.so.0")
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell as LS

# Super+K otra vez: cerrar la hoja abierta
pidfile = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "atajos.pid")
try:
    pid = int(open(pidfile).read())
    if b"atajos.py" in open(f"/proc/{pid}/cmdline", "rb").read():
        os.kill(pid, signal.SIGTERM)
        sys.exit()
except (OSError, ValueError):
    pass
open(pidfile, "w").write(str(os.getpid()))

NAMES = {
    "SUPER": "Super",
    "CONTROL": "Ctrl",
    "SHIFT": "Shift",
    "ALT": "Alt",
    "Left": "←",
    "Right": "→",
    "Up": "↑",
    "Down": "↓",
    "Return": "Enter",
    "Space": "Espacio",
    "period": ".",
    "Minus": "-",
    "Plus": "+",
    "mouse:272": "Clic izq.",
    "mouse:273": "Clic der.",
    "mouse_up": "Rueda ↑",
    "mouse_down": "Rueda ↓",
    "code:82": "Num -",
    "code:86": "Num +",
    "XF86AudioRaiseVolume": "Vol +",
    "XF86AudioLowerVolume": "Vol -",
    "XF86AudioMute": "Mute",
    "XF86AudioMicMute": "Mic mute",
    "XF86AudioPlay": "Play",
    "XF86AudioPause": "Pausa",
    "XF86AudioNext": "Siguiente",
    "XF86AudioPrev": "Anterior",
}


def pretty(key):
    parts = []
    for p in key.split(" + "):
        m = re.fullmatch(r"code:(1\d)", p)
        parts.append(str((int(m[1]) - 9) % 10) if m else NAMES.get(p, p))
    return " + ".join(parts)


def load():
    here = os.path.dirname(os.path.abspath(__file__))
    r = subprocess.run(
        ["lua", os.path.join(here, "atajos.lua")], capture_output=True, text=True
    )
    if r.returncode:
        return {"Error al leer binds.lua": [("", r.stderr.strip()[-300:])]}
    rows = [
        line.split("\t", 2) for line in r.stdout.splitlines() if line.count("\t") >= 2
    ]
    rows = [r for r in rows if not r[1].startswith("XF86")]
    # juntar los atajos numerados: "Ir a workspace 1, 2, 3" -> "1–3"
    groups = {}
    for section, raw, text in rows:
        key = pretty(raw)
        k, t = re.fullmatch(r"(.*\+ )(\d)", key), re.search(r"workspace (\d)", text)
        gid = (
            (section, k[1], text.replace(t[0], "workspace #"))
            if k and t
            else (section, key, text)
        )
        groups.setdefault(gid, []).append((key, text))
    merged = {}
    for (section, *_), items in groups.items():
        key, text = items[0]
        if len(items) > 1 and re.search(r"\d$", key):
            last = items[-1][0][-1]
            key += "–" + last
            text = re.sub(r"workspace (\d)", lambda m: f"workspace {m[1]}–{last}", text)
        keys = merged.setdefault(section, {}).setdefault(text, [])
        if key not in keys:
            keys.append(key)
    return {s: [(" · ".join(k), t) for t, k in v.items()] for s, v in merged.items()}


css = Gtk.CssProvider()
css.load_from_data(b"""
* { border-radius: 0; }
window { background: transparent; }
#sheet { background: #000000; border: 2px solid #ffffff; padding: 22px; }
label { color: #ffffff; font: 12px "CaskaydiaCove Nerd Font"; }
label.key { font-weight: bold; }
label.head { font-size: 14px; font-weight: bold; border-bottom: 1px solid #ffffff; padding-bottom: 3px; }
""")
Gtk.StyleContext.add_provider_for_screen(
    Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
)


def label(text, style):
    l = Gtk.Label(label=text, xalign=0)
    l.get_style_context().add_class(style)
    return l


data = load()
sheet = Gtk.Box(spacing=34, name="sheet")
columns = [[], [], []]
sizes = [0, 0, 0]
for section, items in sorted(data.items(), key=lambda kv: -len(kv[1])):
    i = sizes.index(min(sizes))
    columns[i].append((section, items))
    sizes[i] += len(items) + 2
for content in columns:
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
    for section, items in content:
        grid = Gtk.Grid(column_spacing=14, row_spacing=3)
        grid.attach(label(section, "head"), 0, 0, 2, 1)
        for row, (key, text) in enumerate(items, 1):
            grid.attach(label(key, "key"), 0, row, 1, 1)
            grid.attach(label(text, "text"), 1, row, 1, 1)
        box.add(grid)
    sheet.add(box)

win = Gtk.Window()
win.set_visual(win.get_screen().get_rgba_visual())
win.set_app_paintable(True)
LS.init_for_window(win)
LS.set_layer(win, LS.Layer.OVERLAY)
LS.set_namespace(win, "atajos")
LS.set_keyboard_mode(win, LS.KeyboardMode.EXCLUSIVE)
win.add(sheet)


def quit(*_):
    Gtk.main_quit()
    return False


win.connect("key-press-event", lambda w, e: e.keyval == Gdk.KEY_Escape and quit())
win.connect("button-press-event", quit)
GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGTERM, quit)
win.show_all()
Gtk.main()
