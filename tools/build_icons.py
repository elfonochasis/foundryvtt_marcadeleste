"""Genera icons/gi (fichas de color + glifos) y styles/gi.css a partir de un clon de github.com/game-icons/icons.
Uso: python3 tools/build_icons.py <ruta-al-clon>"""
import os, re, sys, shutil, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import icon_map as M
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = sys.argv[1]
OUT = os.path.join(ROOT, "icons", "gi")
find = {}
PRIO = ["lorc", "delapouite"]
for a in PRIO + sorted(x for x in os.listdir(SRC) if x not in PRIO):
    d = os.path.join(SRC, a)
    if os.path.isdir(d) and not a.startswith(".") and a != "badges":
        for f in os.listdir(d):
            if f.endswith(".svg"): find.setdefault(f[:-4], a)
PATH_RE = re.compile(r'<path fill="#fff" d="([^"]+)"')
def glyph_d(name):
    s = open(os.path.join(SRC, find[name], name + ".svg"), encoding="utf-8").read()
    m = PATH_RE.search(s); assert m, name
    return m.group(1)
def tile(color, d):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{color}"/><stop offset="1" stop-color="#1b1109"/></linearGradient></defs>'
            f'<rect width="512" height="512" rx="72" fill="url(#g)"/><rect x="10" y="10" width="492" height="492" rx="64" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="6"/>'
            f'<path fill="#fff" d="{d}"/></svg>')
def glyph(d): return f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><path d="{d}"/></svg>'
if os.path.isdir(OUT): shutil.rmtree(OUT)
need = set()   # (categoria, icono)
for c, rx, i in M.RULES:
    cats = {"spell": ["arcane", "divine"], "weapon": ["weapon"], "armor": ["armor"], "equipment": ["equipment", "magic", "consumable"], "consumable": ["consumable", "magic", "equipment"],
            "magic": ["magic"], "class": ["class"], "species": ["species"], "monster": ["monster"]}[c]
    for k in cats: need.add((k, i))
for k, i in M.DEFAULT.items():
    for c in (["arcane", "divine"] if k == "spell" else [k]): need.add((c, i))
need.add(("feature", M.DEFAULT["feature"]))
need |= {("status", i) for i in M.STATUS.values()}
for cat, i in sorted(need):
    os.makedirs(os.path.join(OUT, cat), exist_ok=True)
    open(os.path.join(OUT, cat, i + ".svg"), "w", encoding="utf-8").write(tile(M.COLORS[cat], glyph_d(i)))
ui = set(M.UI.values()); os.makedirs(os.path.join(OUT, "glyph"), exist_ok=True)
for i in sorted(ui): open(os.path.join(OUT, "glyph", i + ".svg"), "w", encoding="utf-8").write(glyph(glyph_d(i)))
css = ["/* Generado por tools/build_icons.py — iconos de game-icons.net (CC BY 3.0). Glifos incrustados: no dependen de archivos externos. */",
       ".gi { display:inline-block; width:1.15em; height:1.15em; vertical-align:-.2em; background-color:currentColor; -webkit-mask-repeat:no-repeat; mask-repeat:no-repeat; -webkit-mask-position:center; mask-position:center; -webkit-mask-size:contain; mask-size:contain; flex:none; }"]
for k, i in M.UI.items():
    svg = glyph(glyph_d(i)).replace('%', '%25').replace('"', "'").replace('#', '%23').replace('<', '%3C').replace('>', '%3E')
    u = f'url("data:image/svg+xml;utf8,{svg}")'
    css.append(f".gi-{k} {{ -webkit-mask-image:{u}; mask-image:{u}; }}")
open(os.path.join(ROOT, "styles", "gi.css"), "w", encoding="utf-8").write("\n".join(css) + "\n")
used = sorted({i for _, i in need} | ui)
names = {l.split(",")[0][2:].strip(): l.split(",", 1)[1].strip() if "," in l else "" for l in open(os.path.join(SRC, "license.txt"), encoding="utf-8") if l.startswith("- ")}
disp = {a: next((n for n in names if n.replace(" ", "").lower() == a.replace("-", "").lower()), a) for a in set(find.values())}
rows = "\n".join(f"| {i} | {disp[find[i]]} | https://game-icons.net/1x1/{find[i]}/{i}.html |" for i in used)
open(os.path.join(OUT, "CREDITS.md"), "w", encoding="utf-8").write(
 "# Créditos de iconos\n\nIconos de [game-icons.net](https://game-icons.net), licencia [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).\n"
 "Se han recolocado sobre una ficha de color o convertido en máscara de un solo color; no se ha alterado su forma.\n\n| Icono | Autor | Origen |\n|---|---|---|\n" + rows + "\n")
print(len(need), "fichas;", len(ui), "glifos;", len(used), "iconos distintos")
