#!/usr/bin/env python3
"""Daemon de notificaciones: tarjeta clara, cuenta atrás, X y abrir archivo."""
import html, os, re, signal, subprocess, time, urllib.parse
from ctypes import CDLL
CDLL("libgtk-layer-shell.so.0")
import gi
gi.require_version("Gtk", "3.0"); gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, Gio, GLib, Pango, GtkLayerShell as LS

SECONDS = 5      # duración de cada notificación
WIDTH = 320
MAX_VISIBLE = 4

XML = """<node><interface name="org.freedesktop.Notifications">
<method name="GetCapabilities"><arg type="as" direction="out"/></method>
<method name="Notify">
<arg type="s" direction="in"/><arg type="u" direction="in"/><arg type="s" direction="in"/>
<arg type="s" direction="in"/><arg type="s" direction="in"/><arg type="as" direction="in"/>
<arg type="a{sv}" direction="in"/><arg type="i" direction="in"/><arg type="u" direction="out"/></method>
<method name="CloseNotification"><arg type="u" direction="in"/></method>
<method name="GetServerInformation"><arg type="s" direction="out"/><arg type="s" direction="out"/>
<arg type="s" direction="out"/><arg type="s" direction="out"/></method>
<signal name="NotificationClosed"><arg type="u"/><arg type="u"/></signal>
<signal name="ActionInvoked"><arg type="u"/><arg type="s"/></signal>
</interface></node>"""

CSS = b"""
* { border-radius: 0; }
window { background: transparent; }
.card { background: #e8e8e8; border: 3px solid #000000; }
.card.critical { border-color: #d00000; }
.card label { color: #0d0d0d; font: 12px "CaskaydiaCove Nerd Font"; }
.card label.icon { font: 24px "CaskaydiaCove Nerd Font Propo"; }
.card label.title { font-weight: bold; }
button.close { background: none; border: none; box-shadow: none; padding: 0 4px; min-width: 0; min-height: 0; }
button.close:hover { background: #cccccc; }
progressbar trough, progressbar progress { min-height: 4px; border: none; border-radius: 0; }
progressbar trough { background: #bbbbbb; }
progressbar progress { background: #0d0d0d; }
"""

bus = None
cards = {}        # id -> Card
history = []      # notificaciones cerradas, para restaurar
next_id = 1

def emit(signal_name, signature, *values):
    bus.emit_signal(None, "/org/freedesktop/Notifications", "org.freedesktop.Notifications",
                    signal_name, GLib.Variant(signature, values))

def clean(text):
    return html.unescape(re.sub(r"<[^>]*>", "", text)).strip()

def find_file(icon, body, hints):
    candidates = [hints.get("image-path", ""), icon, clean(body)]
    candidates += re.findall(r"(?:file://)?(/[^<>\n]+?\.\w{2,5})(?=$|[\s<\"'])", body)
    for c in candidates:
        if c.startswith("file://"):
            c = urllib.parse.unquote(c[7:])
        c = os.path.expanduser(c)
        if c.startswith(("/home/", "/mnt/", "/run/media/")) and os.path.isfile(c):
            return c
    return None

def glyph(app, summary, path):
    text = f"{app} {summary} {path or ''}".lower()
    for words, code in ((("obs", ".mkv", ".mp4", "grabaci", "record"), 0xF0567),
                        (("shot", "captura", ".png", ".jpg"), 0xF0100),
                        (("blue",), 0xF00AF),
                        (("network", "wifi", "ethernet", "conex"), 0xF0200),
                        (("volume", "volumen", "audio"), 0xF057E),
                        (("keepass",), 0xF030B),
                        (("librewolf", "helium"), 0xF059F)):
        if any(w in text for w in words):
            return chr(code)
    return chr(0xF009A)

def label(text, style, lines=1):
    l = Gtk.Label(label=text, xalign=0)
    l.get_style_context().add_class(style)
    l.set_line_wrap(True); l.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
    l.set_lines(lines); l.set_ellipsize(Pango.EllipsizeMode.END)
    l.set_max_width_chars(1); l.set_hexpand(True)
    return l

class Card(Gtk.EventBox):
    def __init__(self, nid, data):
        super().__init__()
        self.nid, self.data, self.hover = nid, data, False
        app, icon, summary, body, actions, hints = data
        self.critical = hints.get("urgency", 1) == 2
        self.path = find_file(icon, body, hints)
        self.actions = actions[::2]
        self.left = SECONDS

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        box.get_style_context().add_class("card")
        if self.critical:
            box.get_style_context().add_class("critical")
        row = Gtk.Box(spacing=10, margin=10)
        ic = Gtk.Label(label=glyph(app, summary, self.path), valign=Gtk.Align.CENTER)
        ic.get_style_context().add_class("icon"); ic.set_size_request(30, -1)
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        texts.add(label(clean(summary) or app, "title", 2))
        if clean(body):
            texts.add(label(clean(body), "body", 4))
        close = Gtk.Button(label="\U000F0156", valign=Gtk.Align.START)
        close.get_style_context().add_class("close")
        close.connect("clicked", lambda *_: remove(self.nid, 2))
        row.pack_start(ic, False, False, 0)
        row.pack_start(texts, True, True, 0)
        row.pack_start(close, False, False, 0)
        self.bar = Gtk.ProgressBar(fraction=1.0)
        box.add(row); box.add(self.bar); self.add(box)
        self.set_size_request(WIDTH, -1)

        self.add_events(Gdk.EventMask.POINTER_MOTION_MASK | Gdk.EventMask.LEAVE_NOTIFY_MASK)
        self.connect("motion-notify-event", lambda *_: setattr(self, "hover", True))
        self.connect("leave-notify-event", self.on_leave)
        self.connect("button-release-event", self.on_click)

    def on_leave(self, _, event):
        if event.detail != Gdk.NotifyType.INFERIOR:
            self.hover = False

    def on_click(self, _, event):
        if event.button == 1:
            if self.path:
                subprocess.Popen(["dolphin", "--select", self.path], start_new_session=True)
            elif "default" in self.actions:
                emit("ActionInvoked", "(us)", self.nid, "default")
        remove(self.nid, 2)

def refresh():
    for i, child in enumerate(stack.get_children()):
        child.set_visible(i < MAX_VISIBLE)
    if cards:
        win.resize(1, 1); win.show()
    else:
        win.hide()

def add(nid, data):
    old = cards.pop(nid, None)
    position = stack.get_children().index(old) if old else 0
    if old:
        old.destroy()
    card = cards[nid] = Card(nid, data)
    stack.add(card); stack.reorder_child(card, position)
    card.show_all(); refresh()

def remove(nid, reason):
    card = cards.pop(nid, None)
    if card:
        history.append(card.data); del history[:-20]
        card.destroy(); refresh()
        emit("NotificationClosed", "(uu)", nid, reason)

def restore():
    global next_id
    if history:
        add(next_id, history.pop()); next_id += 1
    return True

last = time.monotonic()
def tick():
    global last
    now = time.monotonic(); step, last = now - last, now
    for card in [c for c in stack.get_children() if c.get_visible()]:
        if card.hover:
            continue
        card.left -= step
        card.bar.set_fraction(max(card.left / SECONDS, 0))
        if card.left <= 0:
            remove(card.nid, 1)
    return True

def call(conn, sender, path, iface, method, params, invocation):
    global next_id
    reply = None
    if method == "GetCapabilities":
        reply = GLib.Variant("(as)", (["body", "actions", "persistence"],))
    elif method == "GetServerInformation":
        reply = GLib.Variant("(ssss)", ("notifd", "moon", "1.0", "1.2"))
    elif method == "Notify":
        app, replaces, icon, summary, body, actions, hints, _timeout = params.unpack()
        nid = replaces or next_id
        next_id = max(next_id, nid) + 1
        add(nid, (app, icon, summary, body, actions, hints))
        reply = GLib.Variant("(u)", (nid,))
    elif method == "CloseNotification":
        remove(params.unpack()[0], 3)
    invocation.return_value(reply)

def on_bus(connection, _name):
    global bus
    bus = connection
    bus.register_object("/org/freedesktop/Notifications",
                        Gio.DBusNodeInfo.new_for_xml(XML).interfaces[0], call, None, None)

def on_lost(*_):
    print("Otro daemon de notificaciones ya está activo.")
    Gtk.main_quit()

css = Gtk.CssProvider(); css.load_from_data(CSS)
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css,
                                         Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
win = Gtk.Window()
win.set_visual(win.get_screen().get_rgba_visual()); win.set_app_paintable(True)
LS.init_for_window(win); LS.set_layer(win, LS.Layer.OVERLAY); LS.set_namespace(win, "notifd")
for edge in (LS.Edge.TOP, LS.Edge.RIGHT):
    LS.set_anchor(win, edge, True); LS.set_margin(win, edge, 8)
stack = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
stack.show(); win.add(stack)

Gio.bus_own_name(Gio.BusType.SESSION, "org.freedesktop.Notifications",
                 Gio.BusNameOwnerFlags.DO_NOT_QUEUE, on_bus, None, on_lost)
GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGUSR1, restore)
GLib.timeout_add(50, tick)
Gtk.main()
