#!/usr/bin/env python3
"""La ciudad de Xorandor (XR1): objetos mágicos, hechizos, bestiario, equipo y venenos -> tools/data/suplemento_xorandor.json"""
import sys, re, json, os, glob
import pymupdf as fitz
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from supl_bestiary import FIELDS, KEY
XKEY = re.compile(r"^(Clase de armadura|Dados de golpe|Movimiento|Ataque|Daño|Salvaci[óo]n|Moral|Valor del tesoro|Alineamiento|Valor PX|Valor P\.X\.?)\s*:\s*(.*)$")
KEYMAP = {"Clase de armadura": "ca", "Dados de golpe": "dg", "Movimiento": "mov", "Ataque": "atq", "Daño": "dano", "Salvación": "salv", "Salvacion": "salv", "Moral": "moral",
          "Valor del tesoro": "tesoro", "Alineamiento": "al", "Valor PX": "px", "Valor P.X": "px", "Valor P.X.": "px"}

def flow(doc, p0, p1):
    """Líneas de texto (columna izquierda y luego derecha) con los guiones de fin de línea ya unidos."""
    out = []
    for pn in range(p0, p1 + 1):
        pg = doc[pn]; W = pg.rect.width; cols = [[], []]
        for b in pg.get_text("dict")["blocks"]:
            if b["type"] != 0: continue
            for l in b["lines"]:
                t = "".join(s["text"] for s in l["spans"]).strip()
                if t and not (re.fullmatch(r"\d{1,3}", t) and l["bbox"][1] > 780): cols[0 if l["bbox"][0] < W / 2 - 5 else 1].append((l["bbox"][1], l["bbox"][0], t.replace("\xad", ""), "Bold" in l["spans"][0]["font"]))
        for c in cols:
            for y, x, t, bold in sorted(c): out.append((pn, t, bold))
    return out

def join(lines):
    txt = ""
    for l in lines:
        if txt.endswith("-") and l[:1].islower(): txt = txt[:-1] + l
        else: txt = (txt + " " + l) if txt else l
    return re.sub(r"\s+", " ", txt).strip()

def items(doc):
    """Objetos mágicos (págs. 58-60 del libro; índices 57-59)."""
    out = []; cat = None; cur = None
    CATS = {"Anillos", "Armaduras y escudos", "Armas mágicas", "Bastones", "Cetros", "Pociones", "Varitas", "Otros objetos mágicos"}
    for pn, t, bold in flow(doc, 57, 59):
        if t in CATS: cat = t; cur = None; continue
        if t in ("Objetos mágicos",) or t.startswith("Los objetos mágicos"): continue
        m = re.match(r"^Valor:\s*(.+)$", t)
        if m and cur is not None: cur["value"] = m.group(1); cur["body"] = []; continue
        if cur is not None and "value" in cur: 
            # ¿nuevo título? (línea corta sin punto final seguida de «Valor:») -> se resuelve mirando la siguiente línea
            cur["body"].append(t)
        else: pass
    return out

def items2(doc):
    L = flow(doc, 57, 59); out = []; cat = None; i = 0
    CATS = {"Anillos", "Armaduras y escudos", "Armas mágicas", "Bastones", "Cetros", "Pociones", "Varitas", "Otros objetos mágicos"}
    cur = None
    while i < len(L):
        pn, t, bold = L[i]
        if t in CATS: cat = t; i += 1; continue
        nxt = L[i + 1][1] if i + 1 < len(L) else ""
        if re.match(r"^Valor:", nxt) and cat:
            if cur: cur["text"] = join(cur.pop("_b")); out.append(cur)
            cur = {"name": t.rstrip(":"), "cat": cat, "value": re.sub(r"^Valor:\s*", "", nxt), "_b": [], "page": pn + 1}; i += 2; continue
        if cur is not None: cur["_b"].append(t)
        i += 1
    if cur: cur["text"] = join(cur.pop("_b")); out.append(cur)
    return out

def spells(doc):
    L = flow(doc, 61, 64); out = []; cls = None; lvl = 0; cur = None
    for pn, t, bold in L:
        if re.match(r"^Hechizos de Mago y Elfo", t): cls = "mago"; continue
        if re.match(r"^Hechizos de Cl[ée]rigo", t): cls = "clerigo"; continue
        m = re.fullmatch(r"Nivel (\d)", t)
        if m: lvl = int(m.group(1)); continue
        if cls and re.match(r"^Alcance:", t) and cur is not None:
            name = cur["body"].pop() if cur["body"] else "?"
            cur["body"] = join(cur["body"]); out.append(cur)
            cur = {"name": name, "cls": cls, "level": lvl, "range": re.sub(r"^Alcance:\s*", "", t), "duration": "", "body": [], "page": pn + 1, "src": "La ciudad de Xorandor"}; continue
        if cls and re.match(r"^Alcance:", t) and cur is None:
            cur = {"name": "?", "cls": cls, "level": lvl, "range": re.sub(r"^Alcance:\s*", "", t), "duration": "", "body": [], "page": pn + 1, "src": "La ciudad de Xorandor"}; continue
        if cur is not None:
            m = re.match(r"^Duración:\s*(.+)$", t)
            if m and not cur["duration"]: cur["duration"] = m.group(1)
            else: cur["body"].append(t)
    if cur: cur["body"] = join(cur["body"]); out.append(cur)
    return out

def bestiary(doc, p0=65, p1=73):
    L = flow(doc, p0, p1); out = []; i = 0; cur = None
    while i < len(L):
        pn, t, bold = L[i]
        if t.startswith("Clase de armadura:") and out is not None:
            name = L[i - 1][1] if i else "?"
            if cur: cur["text"] = join(cur.pop("_b")); out.append(cur)
            cur = {"name": name.rstrip(":"), "page": pn + 1, "_b": []}
            L[i - 1] = (L[i - 1][0], "", False)
            last = None
            while i < len(L):
                m = XKEY.match(L[i][1])
                if not m: break
                last = KEYMAP[m.group(1)]; cur[last] = m.group(2).strip(); i += 1
                if last == "px": break
            continue
        if cur is not None and t: cur["_b"].append(t)
        i += 1
    if cur: cur["text"] = join(cur.pop("_b")); out.append(cur)
    return out

def tienda(doc):
    """Armas/armaduras/otro equipo/venenos (págs. 53-55): «Nombre: / Coste: / Peso: / Descripción:»."""
    L = flow(doc, 52, 54); out = []; sect = None; cur = None
    for pn, t, bold in L:
        if t in ("Armas", "Armaduras", "Otro equipo", "Servicios", "Venenos", "Mercenarios", "Organizaciones"):
            if cur: cur["text"] = join(cur.pop("_b")); out.append(cur)
            sect = t; cur = None; continue
        if sect in ("Servicios", "Mercenarios", "Organizaciones", None): continue
        m = re.match(r"^(Coste|Daño|Peso|CA|Descripción|Distancia Corta)\s*:?\s*(.*)$", t)
        if re.fullmatch(r"[^:]{2,45}:", t) and not m:
            if cur: cur["text"] = join(cur.pop("_b")); out.append(cur)
            cur = {"name": t[:-1], "sect": sect, "_b": [], "page": pn + 1}; continue
        if cur is None: continue
        if m and m.group(1) != "Descripción" and not cur["_b"]: cur[m.group(1).lower()] = m.group(2).strip()
        else: cur["_b"].append(re.sub(r"^Descripción:\s*", "", t))
    if cur: cur["text"] = join(cur.pop("_b")); out.append(cur)
    return out

if __name__ == "__main__":
    doc = fitz.open(glob.glob(sys.argv[1] + "/*xorandor.pdf")[0])
    res = {"items": items2(doc), "spells": spells(doc), "bestiary": bestiary(doc), "tienda": tienda(doc)}
    for k, v in res.items(): print(k, len(v), [x["name"] for x in v][:60])
    json.dump(res, open(os.path.join(HERE, "data", "suplemento_xorandor.json"), "w"), ensure_ascii=False, indent=1)
