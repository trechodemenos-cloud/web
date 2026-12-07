"""Imágenes para compartir (1200×630) de cada página estática.

Las usa build_static.py: og.make(ruta, antetitulo, titulo, chip, pie) escribe og/<ruta>.png
y devuelve su URL. Solo regenera una imagen si cambia su contenido (tools/og_cache.json).
Sin colores de partido: papel, tinta y el amarillo de la marca.
"""
import hashlib, json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TTF = os.path.join(ROOT, "tools", "ttf")
OUT = os.path.join(ROOT, "og")
CACHE_F = os.path.join(ROOT, "tools", "og_cache.json")
VERSION = "1"
PAPER, INK, MUTED, RULE, HL = (243, 244, 241), (20, 24, 31), (79, 87, 99), (217, 220, 214), (255, 214, 10)
W, H, M = 1200, 630, 64

_f = {}
def font(name, size):
    k = (name, size)
    if k not in _f:
        _f[k] = ImageFont.truetype(os.path.join(TTF, name + ".ttf"), size)
    return _f[k]
BLACK = lambda s: font("schibsted-grotesk-latin-900-normal", s)
BOLD = lambda s: font("schibsted-grotesk-latin-700-normal", s)
MED = lambda s: font("schibsted-grotesk-latin-500-normal", s)
MONO = lambda s: font("jetbrains-mono-latin-600-normal", s)

try:
    CACHE = json.load(open(CACHE_F))
except Exception:
    CACHE = {}

def wrap(d, text, f, width, maxl):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    if len(lines) > maxl:
        lines = lines[:maxl]
        while lines[-1] and d.textlength(lines[-1] + "…", font=f) > width:
            lines[-1] = lines[-1].rsplit(" ", 1)[0] if " " in lines[-1] else lines[-1][:-1]
        lines[-1] = lines[-1].rstrip(",;:. ") + "…"
    return lines

def draw(kicker, title, chip, foot):
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    # cabecera
    f = BLACK(40); x = M; y = 44
    d.text((x, y), "Trecho", font=f, fill=INK); x2 = x + d.textlength("Trecho", font=f)
    wdm = d.textlength("DeMenos", font=f)
    d.rectangle([x2 + 2, y + 4, x2 + wdm + 12, y + 52], fill=HL)
    d.text((x2 + 7, y), "DeMenos", font=f, fill=INK)
    fm = MONO(20); u = "trechodemenos.es"
    d.text((W - M - d.textlength(u, font=fm), y + 16), u, font=fm, fill=INK)
    d.rectangle([M, 118, W - M, 121], fill=INK)
    # antetítulo
    d.text((M, 148), kicker.upper(), font=MONO(22), fill=MUTED)
    # título: el mayor tamaño que quepa en 4 líneas
    top, bottom = 192, 500
    for s in (68, 62, 56, 50, 45, 40):
        lines = wrap(d, title, BLACK(s), W - 2 * M, 4)
        lh = int(s * 1.12)
        if len(lines) * lh <= bottom - top and not (s > 40 and lines[-1].endswith("…")):
            break
    for i, l in enumerate(lines):
        d.text((M, top + i * lh), l, font=BLACK(s), fill=INK)
    # pie
    yb = 534; x = M
    if chip:
        fc = MONO(24); tw = d.textlength(chip, font=fc)
        d.rectangle([x, yb, x + tw + 32, yb + 50], fill=HL, outline=INK, width=3)
        d.text((x + 16, yb + 10), chip, font=fc, fill=INK); x += tw + 56
    if foot:
        ff = MED(25)
        ft = wrap(d, foot, ff, W - M - x, 1)[0]
        d.text((x, yb + 9), ft, font=ff, fill=MUTED)
    return im

def make(path, kicker, title, chip="", foot=""):
    rel = path.strip("/") or "inicio"
    dest = os.path.join(OUT, rel + ".png")
    h = hashlib.sha1(json.dumps([VERSION, kicker, title, chip, foot], ensure_ascii=False).encode()).hexdigest()[:16]
    if CACHE.get(rel) != h or not os.path.exists(dest):
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        draw(kicker, title, chip, foot).quantize(colors=24, dither=Image.Dither.NONE).save(dest, optimize=True)
        CACHE[rel] = h
    return f"/og/{rel}.png"

def save_cache():
    json.dump(CACHE, open(CACHE_F, "w"), ensure_ascii=False, indent=0, sort_keys=True)
