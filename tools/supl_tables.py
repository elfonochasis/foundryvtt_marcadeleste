#!/usr/bin/env python3
"""Tablas aleatorias de los suplementos -> tools/data/suplemento_tablas.json
Uso: python3 -I tools/supl_tables.py <dir de PDF>"""
import sys, re, json, os, glob
import pymupdf as fitz
HERE = os.path.dirname(os.path.abspath(__file__))
FORM = re.compile(r"^(\d*)d(\d+)(?:\s*[x×*]\s*(\d+))?$", re.I)

def text_lines(path, p0=0, p1=None):
    d = fitz.open(path); out = []
    for pn in range(p0, p1 if p1 is not None else len(d)):
        for l in d[pn].get_text().replace("\xad\n", "").split("\n"):
            l = l.strip()
            if l: out.append(l)
    return out

def rng(f):
    m = FORM.match(f.replace(" ", "")); n = int(m.group(1) or 1); k = int(m.group(3) or 1)
    return n * k, n * int(m.group(2)) * k

def parse(lines, head=re.compile(r"^Tabla (\d+):\s*(.*)$")):
    """Secciones 'Tabla N: Título' con una fórmula de dados y filas «n» / texto."""
    secs = []; cur = None
    for i, l in enumerate(lines):
        m = head.match(l)
        if m:
            cur = {"n": int(m.group(1)), "name": m.group(2).strip(), "lines": []}; secs.append(cur); continue
        if cur is not None: cur["lines"].append(l)
    out = []
    for s in secs:
        L = s["lines"]; k = 0
        # el título puede continuar en la línea siguiente (hasta la descripción)
        while k < len(L) and not FORM.match(L[k].replace(" ", "")) and len(s["name"]) < 90 and (L[k][:1].islower() or s["name"].endswith((" con", " de", " y", " en"))) and len(L[k]) < 60:
            s["name"] += " " + L[k]; k += 1
        fi = next((j for j, x in enumerate(L) if FORM.match(x.replace(" ", ""))), None)
        if fi is None: continue
        formula = L[fi].replace(" ", ""); lo, hi = rng(formula)
        desc = " ".join(L[k:fi]); title = None; rows = []; exp = lo; cur_row = None
        for x in L[fi:]:
            if FORM.match(x.replace(" ", "")): continue          # cabecera repetida
            if title is None and not re.fullmatch(r"\d+(-\d+)?", x): title = x; continue
            if title is not None and x == title and (cur_row is None or True) and not re.fullmatch(r"\d+(-\d+)?", x): continue
            m = re.fullmatch(r"(\d+)(?:-(\d+))?", x)
            if m and int(m.group(1)) == exp and exp <= hi:
                a = int(m.group(1)); b = int(m.group(2) or a)
                cur_row = [a, b, []]; rows.append(cur_row); exp = b + 1; continue
            if cur_row is not None: cur_row[2].append(x)
        rows = [(a, b, re.sub(r"\s+", " ", " ".join(t)).replace("- ", "-").strip()) for a, b, t in rows]
        rows = [(a, b, t) for a, b, t in rows if t]
        if rows: out.append({"n": s["n"], "name": s["name"], "formula": formula, "desc": desc, "rows": rows, "title": title})
    return out

if __name__ == "__main__":
    up = sys.argv[1]; res = {}
    res["vestir"] = parse(text_lines(glob.glob(up + "/*vestireldungeon.pdf")[0], 1))
    for t in res["vestir"]:
        lo, hi = rng(t["formula"]); ok = t["rows"][0][0] == lo and t["rows"][-1][1] == hi
        print(t["n"], t["name"], t["formula"], len(t["rows"]), "OK" if ok else f"INCOMPLETA {t['rows'][0][0]}..{t['rows'][-1][1]} de {lo}..{hi}")
    json.dump(res, open(os.path.join(HERE, "data", "suplemento_tablas.json"), "w"), ensure_ascii=False, indent=1)
