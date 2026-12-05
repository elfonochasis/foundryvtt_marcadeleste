#!/usr/bin/env python3
"""Aventuras en la Marca Estelar: bestiario (cap. 8) -> tools/data/estelar_bestiario.json
Uso: python3 -I tools/estelar_bestiario.py LaMarcaEstelar_web.pdf"""
import sys, re, json, os
import pymupdf as fitz

NOISE = re.compile(r"^(MONSTRUOS Y ALIENÍGENAS|CAPÍTULO 8º|\d{2,3})$")
FIELDS = [("ca", r"Clase de [Aa]rmadura"), ("dg", r"Dados de golpe(?: \([^)]*\))?"), ("mov", r"Rango de Movimiento"), ("atq", r"Ataque"), ("dano", r"Daño"), ("salv", r"Salvaci[óo]n"),
          ("hab", r"Habilidades Generales"), ("moral", r"Moral"), ("tesoro", r"Valor de tesoro"), ("px", r"Valor P\.?X\.?")]
KEY = re.compile(r"^(" + "|".join(f"(?P<{k}>{r})" for k, r in FIELDS) + r")\s*:\s*(.*)$")

def lines(d, a, b):
    out = []
    for i in range(a, b + 1):
        for l in d[i].get_text().replace("\xad\n", "").split("\n"):
            l = l.rstrip()
            if l.strip() and not NOISE.match(l.strip()): out.append(l.strip())
    return out

def parse_block(L, i):
    """Lee los campos de la ficha que empieza en L[i]; devuelve (campos, índice siguiente)."""
    f, cur = {}, None
    while i < len(L):
        m = KEY.match(L[i])
        if m:
            cur = next(k for k, _ in FIELDS if m.group(k)); f[cur] = m.group(len(FIELDS) + 2).strip()
            if cur == "px": i += 1; break
        elif cur and cur != "px" and not (cur in ("moral", "tesoro") and re.match(r"^[A-ZÁÉÍÓÚ]", L[i]) and len(f[cur]) > 0 and L[i - 1].strip()[-1:] not in ",-"):
            f[cur] += " " + L[i]
        else: break
        i += 1
    return f, i

def build(pdf):
    d = fitz.open(pdf)
    L = lines(d, 119, 175)
    starts = [i for i, l in enumerate(L) if re.match(r"^Clase de [Aa]rmadura:", l)]
    out = []
    for n, s in enumerate(starts):
        # nombre: línea(s) anteriores a la ficha (1-2 líneas cortas sin punto final; la segunda puede ser «(Elfos-Serpiente)»)
        j = s - 1; name = [L[j]]
        if j > 0 and (L[j].startswith("(") or (len(L[j - 1]) < 28 and not re.search(r"[\.,:;]$", L[j - 1]) and L[j - 1][0].isupper() and len(L[j]) < 28 and L[j - 1] != "Lista de")):
            name.insert(0, L[j - 1])
        f, e = parse_block(L, s)
        nxt = starts[n + 1] if n + 1 < len(starts) else len(L)
        nn = 1 + (1 if (nxt - 1 > e and (L[nxt - 1].startswith("(") or (len(L[nxt - 2]) < 28 and not re.search(r"[\.,:;]$", L[nxt - 2]) and len(L[nxt - 1]) < 28))) else 0)
        body = L[e:nxt - nn] if n + 1 < len(starts) else L[e:]
        out.append({"name": " ".join(name).strip(), **f, "text": body})
    return out


# ---- fichas en tabla (varias criaturas por tabla): página, grupo, nombres de las columnas ----
TABLAS = [
    (122, "Arañas", ["Aranea", "Araña Astral", "Araña Camaleón", "Araña de las Arenas"]),
    (123, "Arañas", ["Araña del Hielo", "Araña de Leng", "Viuda Negra", "Tarántula"]),
    (139, "Constructos", ["Constructo de Madera", "Constructo de Huesos Alienígenas", "Constructo de Cristal Alienígena", "Constructo de Metal Estelar"]),
    (142, "Dragón Gaseoso", ["Dragón Gaseoso Joven", "Dragón Gaseoso Medio", "Dragón Gaseoso Venerable"]),
    (143, "Dragón del Vacío", ["Dragón de Vacío Joven", "Dragón de Vacío Medio", "Dragón de Vacío Venerable"]),
    (144, "Dragón de Radiación", ["Dragón de Radiación Joven", "Dragón de Radiación Medio", "Dragón de Radiación Venerable"]),
    (145, "Dragón Terrestre", ["Dragón Terrestre Joven", "Dragón Terrestre Medio", "Dragón Terrestre Venerable"]),
    (146, "Dragón Lunar", ["Dragón Lunar Joven", "Dragón Lunar Medio", "Dragón Lunar Venerable"]),
    (147, "Dragón Estelar", ["Dragón Estelar Joven", "Dragón Estelar Medio", "Dragón Estelar Venerable"]),
    (149, "Elementales", ["Elemental de Aire", "Elemental de Tierra", "Elemental de Fuego", "Elemental de Agua"]),
    (149, "Elementales", ["Elemental de Ácido", "Elemental de Radiación"]),
    (151, "Elfos Estelares", ["Elfo Estelar Científico", "Elfo Estelar Soldado", "Elfo Estelar Psión"]),
    (152, "Elfos Oscuros", ["Elfo Oscuro Científico", "Elfo Oscuro Soldado", "Elfo Oscuro Sacerdote"]),
    (153, "Felinos", ["León", "León montañés", "Pantera"]),
    (154, "Felinos", ["Tigre", "Dientes de sable"]),
    (155, "Gigantes", ["Gigante Primitivo", "Gigante de Vacío", "Gigante de Hielo"]),
    (156, "Gigantes", ["Gigante Solar", "Gigante Espacial", "Gigante Cósmico"]),
    (170, "Serpientes", ["Cobra escupidora", "Corredora gigante", "Víbora con orificios", "Cascabel gigante", "Pitón gigante"]),
    (172, "Trasgoides", ["Goblin", "Neogoblin", "Osgoblin"])]
LABELS = {"c.a.": "ca", "dg (pv)": "dg", "dg": "dg", "rango de movimiento": "mov", "movimiento": "mov", "ataque": "atq", "daño": "dano", "salvación": "salv", "arma de aliento": "aliento",
          "habilidades generales": "hab", "habilidades de clase": "habc", "moral": "moral", "valor de tesoro": "tesoro", "valor del tesoro": "tesoro", "valor px": "px", "valor p.x.": "px"}
SAVE = re.compile(r"^[A-Z]{1,3}\s?\d{1,2}$")
def cl(s): return re.sub(r"\s+", " ", (s or "").replace("\n", " ")).strip()
def table_rows(t, n):
    """Filas {campo: [valor por columna]}; las celdas de etiqueta apilada se reparten por líneas."""
    rows = t.extract()
    if cl(rows[0][0]).lower() != "c.a.": rows = rows[1:]
    out = {}
    for r in rows:
        lab = cl(r[0]).lower()
        cells = r[1:1 + n]
        if lab in LABELS:
            out[LABELS[lab]] = [cl(c.split("\n")[-1]) if lab == "c.a." else cl(c) for c in cells]
        elif lab == "ataques":
            out["atq"] = [cl(c) for c in cells]
        elif lab.startswith("salvaci") and "moral" in lab:   # salvación, habilidades, moral y tesoro apilados (serpientes)
            for c in range(n):
                ln = [x.strip() for x in ((cells[c] if c < len(cells) else "") or "").split("\n") if x.strip()]
                out.setdefault("salv", [""] * n)[c] = ln[0]; out.setdefault("tesoro", [""] * n)[c] = ln[-1]; out.setdefault("moral", [""] * n)[c] = ln[-2]
                out.setdefault("hab", [""] * n)[c] = " ".join(ln[1:-2])
        elif lab.startswith("moral"):
            for i, k in enumerate(("moral", "tesoro", "px")):
                out[k] = [cl((c or "").split("\n")[i]) if i < len((c or "").split("\n")) else "" for c in cells]
        else:
            hasmov = lab.startswith("movimiento")
            for c in range(n):
                ln = [x.strip() for x in ((cells[c] if c < len(cells) else "") or "").split("\n") if x.strip()]
                for k, v in secuencial(ln, hasmov).items(): out.setdefault(k, [""] * n)[c] = v
    return out
def secuencial(ln, hasmov):
    f = {}
    if len(ln) < 4: return f
    f["px"], f["tesoro"], f["moral"] = ln[-1], ln[-2], ln[-3]
    mid = ln[:-3]
    si = next((i for i, x in enumerate(mid) if SAVE.match(x)), None)
    head, hab = (mid[:si], mid[si + 1:]) if si is not None else (mid, [])
    if si is not None: f["salv"] = mid[si]
    if hasmov and head:
        mv = head.pop(0)
        while mv.count("(") > mv.count(")") and head: mv += " " + head.pop(0)
        f["mov"] = mv
    if len(head) >= 2: f["atq"] = head.pop(0)
    f["dano"] = " ".join(head)
    f["hab"] = " ".join(hab)
    return f

def tablas(pdf):
    d = fitz.open(pdf); out = []; used = {}
    for page, group, names in TABLAS:
        k = used.get(page, 0); used[page] = k + 1
        ts = [t for t in d[page].find_tables().tables if "C.A" in " ".join((r[0] or "") for r in t.extract()[:2])]
        t = ts[k]
        rows = table_rows(t, len(names))
        for c, nm in enumerate(names):
            rec = {"name": nm, "group": group, "page": page}
            for fld in ("ca", "dg", "mov", "atq", "dano", "salv", "hab", "habc", "aliento", "moral", "tesoro", "px"):
                v = rows.get(fld, [""] * len(names))
                rec[fld] = v[c] if c < len(v) else ""
            out.append(rec)
    return out

def full(pdf):
    a = build(pdf)
    for r in a: r["group"] = ""
    return a + tablas(pdf)

if __name__ == "__main__":
    res = full(sys.argv[1])
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "estelar_bestiario_raw.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(res))
    for r in res[44:]: print(r["name"], "|", r.get("ca"), "|", r.get("dg"), "|", r.get("mov"), "|", r.get("atq"), "|", r.get("dano"), "|", r.get("salv"), "|", r.get("moral"), "|", r.get("tesoro"), "|", r.get("px"))
