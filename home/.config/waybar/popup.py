import calendar, datetime, glob, os, signal, subprocess, sys, time
from ctypes import CDLL
CDLL("libgtk-layer-shell.so.0")
import gi
gi.require_version("Gtk", "3.0"); gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell as LS
from icons import volume_icon, weather_icon

kind = sys.argv[1]
pf = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "bar-popup")
try:
    pid, old = open(pf).read().split()
    if b"popup.py" in open(f"/proc/{pid}/cmdline", "rb").read():
        os.kill(int(pid), signal.SIGTERM)
        if old == kind: sys.exit()
except (OSError, ValueError):
    pass
open(pf, "w").write(f"{os.getpid()} {kind}")

def quit(*_):
    Gtk.main_quit()
    return False

def run(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout.strip()

def label(text="", name=None, x=0):
    l = Gtk.Label(label=text, xalign=x)
    if name: l.set_name(name)
    return l

def button(text, action):
    b = Gtk.Button(label=text)
    b.connect("clicked", action)
    return b

def layer_window(level):
    w = Gtk.Window()
    LS.init_for_window(w); LS.set_layer(w, level)
    w.set_visual(w.get_screen().get_rgba_visual())
    return w

css = Gtk.CssProvider()
css.load_from_data(b"""
window { background: transparent; }
#panel { background: #e8e8e8; border-radius: 0; border: 3px solid #000000; padding: 14px; }
label { color: #0d0d0d; font: 13px "CaskaydiaCove Nerd Font"; }
label.dim { color: #777777; }
label.today { background: #0d0d0d; color: #e8e8e8; border-radius: 0; }
#icon, button label { font: 18px "CaskaydiaCove Nerd Font Propo"; }
#title { font-weight: bold; }
#month { font-size: 24px; font-weight: bold; }
#day { font-size: 64px; font-weight: bold; }
button { background: transparent; background-image: none; border: none;
         box-shadow: none; text-shadow: none; padding: 2px 6px; min-width: 0; }
button:hover { background: #cccccc; }
scale trough { background: #bbbbbb; min-height: 4px; }
scale highlight { background: #0d0d0d; }
scale slider { background: #0d0d0d; min-width: 12px; min-height: 12px; border: none; }
""")
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css,
    Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

# capas invisibles que detectan el clic fuera
display = Gdk.Display.get_default()
for n in range(display.get_n_monitors()):
    c = layer_window(LS.Layer.TOP)
    LS.set_monitor(c, display.get_monitor(n))
    LS.set_exclusive_zone(c, -1)
    for e in (LS.Edge.TOP, LS.Edge.BOTTOM, LS.Edge.LEFT, LS.Edge.RIGHT):
        LS.set_anchor(c, e, True)
    c.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
    c.connect("button-press-event", quit)
    c.show_all()

def volume(panel):
    start = round(float(run("wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@").split()[1]) * 100)
    row = Gtk.Box(spacing=8)
    icon, pct = label(name="icon", x=0.5), label()
    icon.set_size_request(24, -1); pct.set_width_chars(4)
    scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
    scale.set_draw_value(False); scale.set_size_request(160, -1)
    def show(v):
        icon.set_text(volume_icon(v)); pct.set_text(f"{v}%")
    def changed(w):
        v = int(w.get_value()); show(v)
        subprocess.run(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "0"])
        subprocess.run(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", f"{v}%"])
    scale.set_value(start); show(start)
    scale.connect("value-changed", changed)
    gear = button(chr(0xF0493), lambda *_: (subprocess.Popen(["pavucontrol"], start_new_session=True), quit()))
    for w in (icon, scale, pct, gear): row.pack_start(w, False, False, 0)
    panel.add(row)

def system(panel):
    values = []
    for code in (0xF0EE0, 0xF08AE, 0xF035B, 0xF02CA):
        row = Gtk.Box(spacing=10); value = label("...")
        row.pack_start(label(chr(code), "icon"), False, False, 0)
        row.pack_start(value, False, False, 0)
        panel.add(row); values.append(value)
    def sample():
        v = list(map(int, open("/proc/stat").readline().split()[1:9]))
        return sum(v), v[3] + v[4]
    prev = [sample()]
    time.sleep(0.2)
    def update():
        t, i = sample(); pt, pi = prev[0]; prev[0] = (t, i)
        cpu = f"{100 * (1 - (i - pi) / max(t - pt, 1)):.0f}%"
        for d in glob.glob("/sys/class/hwmon/hwmon*"):
            if open(d + "/name").read().strip() == "k10temp":
                cpu += f"  {int(open(d + '/temp1_input').read()) // 1000}°"
        g = run("nvidia-smi", "--query-gpu=utilization.gpu,temperature.gpu", "--format=csv,noheader,nounits").split(", ")
        m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo")}
        disk = os.statvfs("/")
        values[0].set_text(cpu)
        values[1].set_text(f"{g[0]}%  {g[1]}°" if len(g) == 2 else "--")
        values[2].set_text(f"{(m['MemTotal'] - m['MemAvailable']) / 1048576:.1f}G")
        values[3].set_text(f"{disk.f_bavail * disk.f_frsize / 1e9:.0f}G")
        return True
    update(); GLib.timeout_add_seconds(2, update)

def cal(panel):
    today = datetime.date.today()
    shown = [today.year, today.month]
    body = Gtk.Box(spacing=16)
    left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    head = Gtk.Box()
    title = label(name="title", x=0.5)
    grid = Gtk.Grid(column_spacing=4, row_spacing=2, column_homogeneous=True)
    for col, name in enumerate(("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")):
        l = label(name, x=0.5); l.get_style_context().add_class("dim")
        grid.attach(l, col, 0, 1, 1)
    cells = []
    for r in range(6):
        for col in range(7):
            l = label(x=0.5); l.set_size_request(26, 22)
            grid.attach(l, col, r + 1, 1, 1); cells.append(l)
    def draw():
        y, m = shown
        title.set_text(f"{datetime.date(y, m, 1):%B %Y}")
        days = [d for week in calendar.Calendar().monthdayscalendar(y, m) for d in week]
        days += [0] * (42 - len(days))
        for l, d in zip(cells, days):
            l.set_text(str(d) if d else "")
            style = l.get_style_context()
            if d and datetime.date(y, m, d) == today: style.add_class("today")
            else: style.remove_class("today")
    def move(step):
        y, m = divmod(shown[0] * 12 + shown[1] - 1 + step, 12)
        shown[:] = [y, m + 1]; draw()
    head.pack_start(button(chr(0xF0141), lambda *_: move(-1)), False, False, 0)
    head.pack_start(title, True, True, 0)
    head.pack_start(button(chr(0xF0142), lambda *_: move(1)), False, False, 0)
    left.add(head); left.add(grid)

    right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    right.set_size_request(110, -1)
    right.pack_start(label(f"{today:%b}", "month", 0.5), False, False, 6)
    right.pack_start(label(f"{today:%d}", "day", 0.5), False, False, 0)
    right.pack_start(label(f"{today:%A}", x=0.5), False, False, 0)
    settings = 'timedatectl; echo; echo "Zona: sudo timedatectl set-timezone America/Lima"; echo "Sincronizar: sudo timedatectl set-ntp true"; exec zsh'
    right.pack_end(button(chr(0xF0493), lambda *_: (subprocess.Popen(["kitty", "sh", "-c", settings], start_new_session=True), quit())), False, False, 0)

    body.add(left); body.add(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL)); body.add(right)
    panel.add(body); draw()

def weather(panel):
    import json, threading, urllib.request
    wait = label("Cargando..."); panel.add(wait)
    def show(data):
        wait.destroy()
        if not data:
            panel.add(label("Sin datos del clima")); panel.show_all(); return
        c = data["current_condition"][0]
        panel.add(label(data["nearest_area"][0]["areaName"][0]["value"], "title"))
        panel.add(label(f"{weather_icon(c['weatherCode'])}  {c['temp_C']}°", "month"))
        panel.add(label(c["weatherDesc"][0]["value"]))
        panel.add(label(f"Sensación {c['FeelsLikeC']}°   Humedad {c['humidity']}%"))
        panel.add(label(f"Viento {c['windspeedKmph']} km/h"))
        panel.add(Gtk.Separator())
        for day in data["weather"][:3]:
            name = datetime.date.fromisoformat(day["date"]).strftime("%a")
            code = day["hourly"][4]["weatherCode"]
            panel.add(label(f"{name}   {weather_icon(code)}   {day['maxtempC']}° / {day['mintempC']}°"))
        panel.show_all()
    def fetch():
        try:
            with urllib.request.urlopen("https://wttr.in/?format=j1", timeout=15) as r:
                data = json.load(r)
        except Exception:
            data = None
        GLib.idle_add(show, data)
    threading.Thread(target=fetch, daemon=True).start()

child = None
if kind == "apps":
    base = os.path.expanduser("~/.config/waybar/")
    child = subprocess.Popen(["waybar", "-c", base + "apps.jsonc", "-s", base + "apps.css"])
else:
    win = layer_window(LS.Layer.OVERLAY)
    for edge, gap in ((LS.Edge.RIGHT, 6), (LS.Edge.BOTTOM, 4 if kind == "calendar" else 70)):
        LS.set_anchor(win, edge, True); LS.set_margin(win, edge, gap)
    LS.set_keyboard_mode(win, LS.KeyboardMode.ON_DEMAND)
    panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, name="panel")
    win.add(panel)
    {"volume": volume, "system": system, "calendar": cal, "weather": weather}[kind](panel)
    win.connect("key-press-event", lambda w, e: e.keyval == Gdk.KEY_Escape and quit())
    win.show_all()

GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGTERM, quit)
Gtk.main()
if child: child.terminate()
