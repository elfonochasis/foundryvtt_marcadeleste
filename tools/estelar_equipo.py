#!/usr/bin/env python3
"""Aventuras en la Marca Estelar: tablas de equipo (cap. 3) -> tools/data/estelar_equipo.json
Uso: python3 -I tools/estelar_equipo.py LaMarcaEstelar_web.pdf"""
import sys, re, json, os
import pymupdf as fitz

COST = re.compile(r"^[\d\.,]+\s*(Cr|Ch|Bt)\.*$")
WEIGHT = re.compile(r"^(?:[\d\.,]+|½|1/2|-)\s*[Kk]g\.?$|^[\d,\.]+ ?Kg\.?$|^-$|^½ Kg\.?$")
RANGE = re.compile(r"^[\d\.,]+ m$")

def cost_cr(s):
    """«1.500 Cr.», «5 Ch.», «10 Bt.» -> créditos (1 Cr = 10 Ch = 100 Bt)."""
    m = re.match(r"^([\d\.,]+)\s*(Cr|Ch|Bt)", s.strip())
    n = float(m.group(1).replace(".", "").replace(",", ".")) if not re.fullmatch(r"\d{1,3},\d{3}", m.group(1)) else float(m.group(1).replace(",", ""))
    return n * {"Cr": 1, "Ch": 0.1, "Bt": 0.01}[m.group(2)]

def weight_kg(s):
    s = s.strip().replace("½", "0,5").replace("1/2", "0,5")
    m = re.match(r"([\d,\.]+)", s)
    return float(m.group(1).replace(",", ".")) if m else 0.0

def lines(d, i):
    out = []
    for t in d[i].get_text().split("\n"):
        t = t.strip().replace("\xad", "")
        m = re.match(r"^(.*[A-Za-zÁ-ú\)])\s+([\d\.,]+\s*(?:Cr|Ch|Bt)\.)$", t)
        if m: out += [m.group(1).strip(), m.group(2)]
        elif t: out.append(t)
    return out

def join_name(parts):
    n = " ".join(parts)
    return re.sub(r"-\s+", "-", n).replace("( ", "(").strip()

def weapons(d, i, start_after, stop_at=None):
    t = lines(d, i)
    k = next(j for j, x in enumerate(t) if x in ("Larga", "Distancia Larga", "Distancia  Larga")) + 1
    rows, name = [], []
    while k < len(t):
        x = t[k]
        if stop_at and x.startswith(stop_at): break
        if COST.match(x) and name:
            cost = x; k += 1; rest = []
            while k < len(t) and sum(bool(RANGE.match(r)) for r in rest) < 3: rest.append(t[k]); k += 1
            wi = max(j for j, r in enumerate(rest) if re.search(r"[Kk]g", r) or r == "-" and j >= 2) if any(re.search(r"[Kk]g", r) for r in rest) else None
            wi = next(j for j, r in enumerate(rest) if re.search(r"Kg", r))
            shots = rest[wi - 1]; body = rest[:wi - 1]
            dmg = [body[0]]
            while len(body) > len(dmg) and (body[len(dmg)].startswith("(") or body[len(dmg)] == "asaltos"): dmg.append(body[len(dmg)])
            rows.append({"name": join_name(name).replace("Arcáico", "Arcaico"), "cost": cost_cr(cost), "damage": " ".join(dmg), "ammo": " ".join(body[len(dmg):]) or "-",
                         "shots": shots, "weight": weight_kg(rest[wi]), "range": [r for r in rest[wi + 1:wi + 4]]})
            name = []
        else:
            name.append(x); k += 1
    return rows

def simple_table(t, start, stop, ncols):
    """name, coste, [daño | CA], peso"""
    k = next(j for j, x in enumerate(t) if x == start) + 1
    rows, name = [], []
    while k < len(t) and not (stop and t[k] == stop):
        x = t[k]
        if COST.match(x) and name:
            vals = t[k + 1:k + ncols]; k += ncols
            rows.append((join_name(name), cost_cr(x), *vals)); name = []
        else: name.append(x); k += 1
    return rows

def columns_table(d, i, edges):
    """Tabla «Equipo variado»: columnas por posición x (nombre | coste | peso | notas); cada fila se ancla en su coste."""
    spans = []
    for b in d[i].get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            txt = "".join(s["text"] for s in l["spans"]).strip().replace("\xad", "")
            if txt and txt not in ("Equipo Variado", "Equipo", "Coste", "Peso", "Notas") and not txt.startswith("CAPÍTULO") and not re.fullmatch(r"\d{2}", txt):
                spans.append((l["bbox"][0], (l["bbox"][1] + l["bbox"][3]) / 2, txt))
    col = lambda x: sum(x >= e for e in edges)
    anchors = sorted([(y, t) for x, y, t in spans if col(x) == 1 and COST.match(t.replace("..", "."))], key=lambda a: a[0])
    cuts = [-1e9] + [(a[0] + b[0]) / 2 for a, b in zip(anchors, anchors[1:])] + [1e9]
    out = []
    for n, (y, cost) in enumerate(anchors):
        sel = lambda c: [(yy, t) for x, yy, t in spans if col(x) == c and cuts[n] <= yy < cuts[n + 1]]
        name = join_name([t for _, t in sorted(sel(0))])
        wt = " ".join(t for _, t in sorted(sel(2))); notes = " ".join(t for _, t in sorted(sel(3)))
        out.append({"name": name, "cost": cost_cr(cost.replace("..", ".")), "weight": weight_kg(wt) if wt else 0, "notes": re.sub(r"\s+", " ", notes).strip()})
    return out

def build(pdf):
    d = fitz.open(pdf)
    res = {}
    t = lines(d, 45)
    res["municion"] = [{"name": n, "cost": c, "weight": weight_kg(w)} for n, c, w in simple_table(t, "Peso", "* Recargar munición de Energía o Proyectiles requiere un turno completo.", 2)]
    res["distancia_ligera"] = weapons(d, 46, "Distancia Larga")
    res["distancia_pesada"] = weapons(d, 47, "Distancia Larga", stop_at="Armas Simples")
    t47 = lines(d, 47)
    res["melee_simple"] = [{"name": n, "cost": c, "damage": dm, "weight": weight_kg(w)} for n, c, dm, w in simple_table(t47[t47.index("Armas Simples Cuerpo a Cuerpo") if "Armas Simples Cuerpo a Cuerpo" in t47 else 0:], "Peso", None, 3)] if "Armas Simples Cuerpo a Cuerpo" in t47 else []
    res["melee_marcial"] = [{"name": n, "cost": c, "damage": dm, "weight": weight_kg(w)} for n, c, dm, w in simple_table(lines(d, 48), "Peso", None, 3)]
    ta = lines(d, 49)
    groups, cur = {}, None
    for j, x in enumerate(ta):
        if x in ("Armaduras Ligeras", "Armaduras Medias", "Armaduras Pesadas", "Escudos", "Campos de Fuerza"): cur = x; groups[cur] = []; continue
        if cur and COST.match(x) and j >= 1:
            groups[cur].append({"name": join_name([ta[j - 1]]), "cost": cost_cr(x), "ca": ta[j + 1], "weight": weight_kg(ta[j + 2])})
    res["armaduras"] = groups
    res["equipo"] = columns_table(d, 50, [118, 176, 208]) + columns_table(d, 51, [118, 176, 208])
    # notas que el maquetado reparte entre filas contiguas: se asignan según la tabla impresa
    FIX = {"Laboratorio médico": "Proporciona +2 a Medicina pudiendo, para el caso, incluso superar el nivel de habilidad 5 (y evitar así fallos). Permite curar 1d6+2 en lugar de 1d4 con tiradas de medicina, pero un fallo causa 3 PV si se usa, no 1 PV.",
           "Linterna de mano": "Ilumina 20m en una dirección, dura 60 turnos (6 horas)", "Saco pequeño": "Puede llevar 1 Kg por cada 1 Ch.",
           "Sensores científicos": "Proporciona +1 a Ciencia pero nunca permiten superar el nivel de habilidad 5 y requieren tener Ciencia 1 y Computadora 2 para poder usarlos.",
           "Tienda de campaña": "Puede alojar 2 personas.", "Pala": ""}
    for e in res["equipo"]:
        if e["name"] in FIX: e["notes"] = FIX[e["name"]]
        e["cost"] = round(e["cost"], 4)
    return res

if __name__ == "__main__":
    res = build(sys.argv[1])
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "estelar_equipo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in res.items(): print(k, len(v) if isinstance(v, list) else {a: len(b) for a, b in v.items()})
