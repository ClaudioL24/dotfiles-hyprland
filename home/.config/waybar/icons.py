"""Iconos compartidos por bar.py y popup.py."""

def volume_icon(v):
    code = 0xF075F if v == 0 else 0xF057F if v <= 33 else 0xF0580 if v <= 66 else 0xF057E if v < 100 else 0xF075D
    return chr(code)

def weather_icon(code, night=False):
    code = int(code)
    if code == 113: return chr(0xF0594 if night else 0xF0599)
    if code == 116: return chr(0xF0595)
    if code in (119, 122): return chr(0xF0590)
    if code in (143, 248, 260): return chr(0xF0591)
    if code in (200, 386, 389, 392, 395): return chr(0xF0593)
    if code in (299, 302, 305, 308, 356, 359): return chr(0xF0596)
    return chr(0xF0597)
