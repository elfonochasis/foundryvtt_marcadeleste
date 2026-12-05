#!/usr/bin/env python3
"""Descripciones de las criaturas del bestiario que van en tablas de grupo (arañas, dragones, elementales…) -> tools/data/estelar_grupos.json
Uso: python3 -I tools/estelar_grupos.py LaMarcaEstelar_web.pdf"""
import sys, re, json, os, unicodedata
import pymupdf as fitz
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estelar_bestiario as eb

NOISE = re.compile(r"^(MONSTRUOS Y ALIENÍGENAS|CAPÍTULO 8º|\d{2,3})$")
def norm(s):
    s = unicodedata.normalize("NFD", re.sub(r"\(.*?\)", "", s).lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    out = []
    for w in re.findall(r"[a-z]+", s):
        if w in ("de", "del", "el", "la", "los", "las"): continue
        if w.endswith("ones"): w = w[:-2]
        elif w.endswith(("ales", "ores", "ares")): w = w[:-2]
        elif w.endswith("s") and len(w) > 3: w = w[:-1]
        out.append(w)
    return tuple(out)

def blocks(d, a, b):
    out = []
    for pg in range(a, b + 1):
        p = d[pg]; tabs = [fitz.Rect(t.bbox) for t in p.find_tables().tables]
        for bl in p.get_text("blocks"):
            r = fitz.Rect(bl[:4]); t = re.sub(r"\s+", " ", bl[4].replace("\xad\n", "")).strip()
            if not t or NOISE.match(t): continue
            if any(r.intersects(x) and (r & x).get_area() > 0.5 * r.get_area() for x in tabs): continue
            cap = any(-6 < x.y0 - r.y1 < 45 and r.x0 < x.x1 and r.x1 > x.x0 for x in tabs)
            out.append((t, r, cap))
    return out

def sections(d):
    secs = []; cur = None
    for t, r, cap in blocks(d, 121, 175):
        head = len(t) < 48 and t[0].isupper() and not re.search(r"[.,:;]$", t) and not t.startswith("Clase de")
        if cap and head: continue
        if head and not re.match(r"^(Ataque|Da[ñn]o|Salvaci)", t):
            cur = [t, []]; secs.append(cur)
        elif cur is not None and not re.match(r"^(Clase de|Dados de|Rango de|Ataque:|Da[ñn]o:|Salvaci[óo]n:|Habilidades|Moral:|Valor)", t, re.I):
            cur[1].append(t)
    return [(h, " ".join(b)) for h, b in secs if b]

ALIAS = {"Gigante de Hielo": "Gigantes de la Escarcha", "Constructo de Cristal Alienígena": "Constructos de Cristal de Leng"}
def build(pdf):
    d = fitz.open(pdf); S = [(norm(h), h, t) for h, t in sections(d)]
    out = {}
    for page, group, names in eb.TABLAS:
        for n in names:
            nt = set(norm(ALIAS.get(n, n)))
            sc = [(len(set(hn) & nt) / len(set(hn) | nt), len(hn), hn, h, t) for hn, h, t in S if set(hn) & nt]
            best = None
            if sc:
                m = max(sc, key=lambda x: (x[0], x[1]))
                if m[0] >= .34: best = (m[2], m[3], m[4])
            if best: out[n] = {"heading": best[1], "text": best[2]}
    return out

if __name__ == "__main__":
    r = build(sys.argv[1])
    json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "estelar_grupos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    allnames = [n for _, _, ns in eb.TABLAS for n in ns]
    print(len(r), "/", len(allnames), "sin descripción:", [n for n in allnames if n not in r])
    for n, v in r.items(): print(n, "<-", v["heading"], len(v["text"]))
