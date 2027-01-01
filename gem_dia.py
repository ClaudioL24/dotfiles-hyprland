import numpy as np
import toml
from PIL import Image, ImageFilter
import random, subprocess, math, pathlib, shutil, os
rng = random.Random(11)
# color de cada faceta de la version Dia, en orden
COLS=["#e3effb", "#cdeaf5", "#eef2ff", "#e3effb", "#cdeaf5", "#dbe4ff", "#dbe4ff", "#cdeaf5", "#7f8fd8", "#7f8fd8", "#9fd8f0", "#9fd8f0", "#9fd8f0", "#4f5590", "#cdeaf5", "#eef2ff", "#cdeaf5", "#cdeaf5", "#dbe4ff", "#eef2ff", "#9fd8f0", "#d9c48a", "#9fd8f0", "#b9c6f2", "#4f5590", "#4f5590", "#4f5590", "#4f5590", "#eef2ff", "#eef2ff", "#dbe4ff", "#dbe4ff", "#b7a6cf", "#9fd8f0", "#b9c6f2", "#d9c48a", "#9fd8f0", "#9fd8f0", "#4f5590", "#7f8fd8", "#4f5590", "#4f5590", "#dbe4ff", "#dbe4ff", "#b9c6f2", "#d9c48a", "#9fd8f0", "#9fd8f0", "#6c6f8f", "#4f5590", "#6d6a9a", "#6c6f8f", "#4f5590", "#6c6f8f", "#4f5590", "#4f5590", "#9fd8f0", "#9fd8f0", "#7f8fd8", "#9fd8f0", "#7f8fd8", "#d9c48a", "#6d6a9a", "#6d6a9a", "#6d6a9a", "#6c6f8f", "#6d6a9a", "#4f5590", "#6d6a9a", "#6d6a9a", "#9fd8f0", "#9fd8f0", "#7f8fd8", "#7f8fd8", "#7f8fd8", "#7f8fd8", "#6c6f8f", "#8d7090", "#6d6a9a", "#4f5590", "#4f5590", "#6d6a9a", "#6d6a9a", "#4f5590", "#7f8fd8", "#7f8fd8", "#7f8fd8", "#7f8fd8", "#7f8fd8", "#7f8fd8", "#4f5590", "#8d7090", "#4f5590", "#4f5590", "#6d6a9a", "#4f5590", "#4f5590", "#6d6a9a"]
pts=[[(x*42+rng.randint(-15,15), y*42+rng.randint(-15,15)) for x in range(8)] for y in range(8)]
tex=""
colores=iter(COLS)
for y in range(7):
    for x in range(7):
        a,b,c,e=pts[y][x],pts[y][x+1],pts[y+1][x+1],pts[y+1][x]
        for t in ((a,b,c),(a,c,e)):
            col=next(colores)
            tex+=f'<polygon points="{" ".join(f"{px},{py}" for px,py in t)}" fill="{col}" stroke="{col}" stroke-width="1"/>'
def path(polys): return " ".join("M"+" L".join(f"{x} {y}" for x,y in P)+" Z" for P in polys)
def R(x,y,w,h): return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def rot(P,a,c=(128,128)):
    s,co=math.sin(math.radians(a)),math.cos(math.radians(a))
    return [(round(c[0]+(x-c[0])*co-(y-c[1])*s),round(c[1]+(x-c[0])*s+(y-c[1])*co)) for x,y in P]
arrow=[(70,22),(196,170),(112,180),(70,222)]
double=[(20,128),(72,80),(72,110),(184,110),(184,80),(236,128),(184,176),(184,146),(72,146),(72,176)]
shapes={
 "flecha":[arrow],
 "mano":[[(80,34),(92,20),(112,20),(120,34),(120,104),(146,96),(164,108),(184,104),(200,118),(216,120),(216,180),(188,236),(104,236),(44,152),(44,132),(64,124),(80,142)]],
 "agarrar":[[(58,96),(74,80),(96,88),(114,74),(138,86),(158,78),(180,94),(204,94),(212,116),(212,174),(184,228),(96,228),(46,166),(46,122)]],
 "texto":[[(76,26),(116,26),(128,38),(140,26),(180,26),(180,54),(144,54),(144,202),(180,202),(180,230),(140,230),(128,218),(116,230),(76,230),(76,202),(112,202),(112,54),(76,54)]],
 "cruz":[[(114,22),(142,22),(142,114),(234,114),(234,142),(142,142),(142,234),(114,234),(114,142),(22,142),(22,114),(114,114)]],
 "redim_h":[double],
 "redim_diag":[rot(double,45)],
 "mover":[[(128,14),(170,58),(142,58),(142,114),(198,114),(198,86),(242,128),(198,170),(198,142),(142,142),(142,198),(170,198),(128,242),(86,198),(114,198),(114,142),(58,142),(58,170),(14,128),(58,86),(58,114),(114,114),(114,58),(86,58)]],
 "cargando":[[(64,24),(192,24),(192,52),(148,128),(192,204),(192,232),(64,232),(64,204),(108,128),(64,52)]],
 "ayuda":[[(68,82),(98,34),(160,34),(192,66),(192,108),(146,146),(146,172),(110,172),(110,130),(154,98),(154,80),(144,68),(114,68),(100,90)],R(108,192,40,40)],
 "prohibido":[[(88,24),(168,24),(232,88),(232,168),(168,232),(88,232),(24,168),(24,88)]],
 "copiar":[[(40,20),(150,148),(78,156),(40,192)],[(128,160),(160,160),(160,128),(192,128),(192,160),(224,160),(224,192),(192,192),(192,224),(160,224),(160,192),(128,192)]],
}
def svg(name,P):
    d=path(P); extra=""
    if name=="prohibido":
        d+=" "+path([[(100,58),(156,58),(178,80),(92,166),(58,132),(58,100)],[(100,198),(156,198),(198,156),(198,124),(164,90),(78,176)]])
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"><defs><clipPath id="c"><path d="{d}" clip-rule="evenodd"/></clipPath></defs>'
    s+=f'<path d="{d}" fill="none" stroke="#15142b" stroke-width="14" stroke-linejoin="miter"/><g clip-path="url(#c)">{tex}</g>'
    s+=f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="5" stroke-linejoin="miter"/>'
    if name=="flecha": s+='<path d="M94 74 l4 14 14 4 -14 4 -4 14 -4 -14 -14 -4 14 -4z" fill="#fff"/>'
    return s+"</svg>"

HOME = pathlib.Path.home()
REPO = HOME / "bibata"
MARKS, OUT = REPO / "bitmaps/marcas", REPO / "bitmaps/Bibata-Dia"
BIN = REPO / ".venv/bin"

def run(*a):
    subprocess.run([str(x) for x in a], check=True, cwd=REPO)

def render(text, dest):
    subprocess.run(["rsvg-convert", "-o", str(dest)], input=text.encode(), check=True)
    return Image.open(dest).convert("RGBA")

def shape(name):
    return render(svg(name, shapes[name]), OUT / "_tmp.png")

def move(im, dx, dy):
    c = Image.new("RGBA", (256, 256)); c.paste(im, (dx, dy), im); return c

def fallback(mark):
    # punteros poco usados: conserva la forma de Bibata con el mismo estilo
    t = np.array(render(f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256">{tex}</svg>', OUT / "_tmp.png"), float)[..., :3]
    a = np.array(mark, float)
    rgb, alpha = a[..., :3] / 255, a[..., 3]
    total = np.maximum(rgb.sum(-1, keepdims=True), 1e-6)
    r, g, b = [rgb[..., i:i+1] / total for i in range(3)]
    core = np.array(Image.fromarray(alpha.astype(np.uint8)).filter(ImageFilter.MinFilter(11)), float)
    edge = ((alpha - core).clip(0, 255) / 255)[..., None]
    light = np.array([255, 255, 255], float)
    out = g * t + b * (edge * light + (1 - edge) * (t * .65 + light * .35)) + r * light
    return Image.fromarray(np.dstack([out.clip(0, 255), alpha]).astype(np.uint8), "RGBA")

def main():
    run("npx", "cbmp", "-d", "svg/original", "-o", "bitmaps/marcas", "-bc", "#00FF00", "-oc", "#0000FF", "-wc", "#FF0000")
    OUT.mkdir(parents=True, exist_ok=True)
    s = {n: shape(n) for n in shapes}
    arrow = move(s["flecha"], -15, -5)
    horiz = s["redim_h"]
    vert = horiz.rotate(90)
    diag_bd = s["redim_diag"]
    diag_fd = diag_bd.transpose(Image.FLIP_LEFT_RIGHT)
    pairs = [
        (arrow, "left_ptr link context-menu circle pointer-move"),
        (arrow.transpose(Image.FLIP_LEFT_RIGHT), "right_ptr"),
        (move(s["mano"], 8, -2), "hand2"),
        (s["agarrar"], "grabbing hand1 dnd-ask dnd-copy dnd-link"),
        (s["texto"], "xterm"),
        (s["texto"].rotate(90), "vertical-text"),
        (s["cruz"], "cross crosshair plus tcross"),
        (s["cruz"].rotate(45), "X_cursor"),
        (horiz, "sb_h_double_arrow left_side right_side sb_left_arrow sb_right_arrow"),
        (vert, "sb_v_double_arrow top_side bottom_side sb_up_arrow sb_down_arrow"),
        (diag_bd, "bd_double_arrow top_left_corner bottom_right_corner"),
        (diag_fd, "fd_double_arrow top_right_corner bottom_left_corner"),
        (s["mover"], "move"),
        (s["ayuda"], "question_arrow"),
        (s["prohibido"], "crossed_circle dnd_no_drop"),
        (move(s["copiar"], -15, -5), "copy"),
    ]
    done = {name: im for im, names in pairs for name in names.split()}
    small = s["cargando"].resize((128, 128))
    frames = sorted(MARKS.glob("wait-*.png"))
    for f in sorted(MARKS.glob("*.png")):
        n = f.stem
        if n.startswith("wait-"):
            im = s["cargando"].rotate(-180 * frames.index(f) / len(frames), resample=Image.BICUBIC)
        elif n.startswith("left_ptr_watch"):
            k = int(n.split("-")[-1])
            im = arrow.copy()
            im.alpha_composite(small.rotate(-180 * k / len(frames), resample=Image.BICUBIC), (122, 122))
        elif n in done:
            im = done[n]
        else:
            im = fallback(Image.open(f).convert("RGBA").resize((256, 256)))
        im.save(OUT / f.name)
    (OUT / "_tmp.png").unlink()

    # puntos de clic al centro para los punteros cuya forma cambio
    cfg = toml.load(REPO / "configs/normal/x.build.toml")
    for k, v in cfg["cursors"].items():
        if k.endswith(("_side", "_corner")) or k.startswith("sb_") or k in ("question_arrow", "dnd_no_drop"):
            v["x_hotspot"] = v["y_hotspot"] = 128
    (REPO / "configs/normal/dia.build.toml").write_text(toml.dumps(cfg))
    run(BIN / "ctgen", "configs/normal/dia.build.toml", "-p", "x11", "-d", "bitmaps/Bibata-Dia",
        "-o", "themes", "-n", "Bibata-Dia", "-c", "Bibata Dia")

    dest = HOME / ".local/share/icons/Bibata-Dia"
    shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(REPO / "themes/Bibata-Dia", dest, symlinks=True)
    subprocess.run(["gsettings", "set", "org.gnome.desktop.interface", "cursor-theme", "Bibata-Dia"])
    print("\nListo: tema Bibata-Dia instalado. Reinicia para aplicarlo.")

main()
