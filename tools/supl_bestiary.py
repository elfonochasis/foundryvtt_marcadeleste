#!/usr/bin/env python3
"""Criaturas de los suplementos de Aventuras -> tools/data/suplemento_bestiario.json
Fuentes: BS1 Bestiario de Criaturas Extraordinarias (+ Miscelánea y otros). Ficha en líneas «Clase de armadura: …»."""
import sys, re, json, os, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pdf_extract import stream
from spells_from_pdf import dehyph
FIELDS = [("ca", r"Clase de armadura"), ("dg", r"Dados de golpe"), ("mov", r"Movimiento"), ("atq", r"Ataque"), ("dano", r"Daño"), ("salv", r"Salvaci[óo]n"),
          ("moral", r"Moral"), ("tesoro", r"Valor del tesoro"), ("al", r"Alineamiento"), ("px", r"Valor P\.?X\.?")]
KEY = re.compile(r"^(" + "|".join(f"(?P<{k}>{r})" for k, r in FIELDS) + r")\s*:\s*(.*)$")

def page_lines(doc, pn):
    out = []
    for b in doc[pn].get_text("dict")["blocks"]:
        if b["type"] != 0: continue
        for l in b["lines"]:
            t = "".join(s["text"] for s in l["spans"]).strip()
            if not t: continue
            s0 = l["spans"][0]
            out.append({"t": t, "x": l["bbox"][0], "y": l["bbox"][1], "f": s0["font"], "sz": round(s0["size"])})
    return out

def blocks_from(doc, p0, p1, W=297):
    """Cada ficha lleva su título centrado encima (UnZialishALME 15) y su texto a una o dos columnas hasta el siguiente título."""
    mons = []
    for pn in range(p0, p1):
        L = page_lines(doc, pn)
        heads = sorted([l for l in L if "unzial" in l["f"].lower() and l["sz"] == 15], key=lambda l: l["y"])
        rest = [l for l in L if not ("unzial" in l["f"].lower())]
        groups = []
        for h in heads:
            if groups and h["y"] - groups[-1][-1]["y"] < 20: groups[-1].append(h)
            else: groups.append([h])
        names = [(" ".join(x["t"] for x in g), g[0]["y"]) for g in groups]
        segs = [[] for _ in range(len(names) + 1)]
        for l in rest:
            if re.fullmatch(r"\d{1,2}", l["t"]) and l["y"] > 780: continue
            k = sum(1 for _, y in names if l["y"] >= y - 1)
            segs[k].append(l)
        for k, seg in enumerate(segs):
            seg.sort(key=lambda l: (0 if l["x"] < W else 1, l["y"]))
            lines = [l["t"] for l in seg]
            if k == 0 and (not names or True):
                if mons and not any(KEY.match(t) for t in lines): mons[-1]["_body"] += lines; continue
                if k == 0 and names and not any(KEY.match(t) for t in lines): 
                    if mons: mons[-1]["_body"] += lines
                    continue
            if k == 0: continue
            cur = {"name": re.sub(r"\s+", " ", names[k - 1][0]), "page": pn + 1, "_body": []}; last = None
            for t in lines:
                m = KEY.match(t)
                if m:
                    last = next(kk for kk, _ in FIELDS if m.group(kk)); cur[last] = m.group(len(FIELDS) + 2).strip(); continue
                if last and last != "px" and re.match(r"^[a-záéíóúñ(+\-\d]", t) and not cur["_body"]: cur[last] += " " + t; continue
                if last == "px": last = None
                cur["_body"].append(t)
            if "ca" in cur or "dg" in cur: mons.append(cur)
    for r in mons:
        r["text"] = dehyph([x[:-1] + "-" if x.endswith("\xad") else x for x in r.pop("_body")]).replace("\xad", "")
    return mons

if __name__ == "__main__":
    up = sys.argv[1]; res = {}
    import pymupdf as fitz
    res["BS1"] = blocks_from(fitz.open(glob.glob(up + "/*BS1-bestiario.pdf")[0]), 3, 32)
    print(len(res["BS1"]), [r["name"] for r in res["BS1"]])
    json.dump(res, open(os.path.join(HERE, "data", "suplemento_bestiario.json"), "w"), ensure_ascii=False, indent=1)
