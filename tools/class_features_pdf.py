#!/usr/bin/env python3
"""Extrae las habilidades de clase de ambos manuales -> tools/data/class_features.json
Uso: python3 -I tools/class_features_pdf.py caja_roja.pdf Cronicasdelamarca.pdf
Cabeceras: 22 pt = clase, 15 pt = apartado ("Habilidades…" es solo contenedor), 12 pt = habilidad; 11 pt = texto; 9 pt = tablas; 8 pt = nº de página."""
import sys, re, json, os, html
import pymupdf as fitz
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "class_features.json")
SKIP_H = re.compile(r"^(Tabla|Tipos de|Lista de|Tabla de)\b", re.I)
JUNK_CLASS = re.compile(r"^(Clases de|aventurero|Básicas|avanzadas|Capítulo)", re.I)

def paragraphs(doc, first, last):
    """Genera (pág, tamaño, negrita, texto, inicio_de_bloque) por línea."""
    for pn in range(first - 1, last):
        for b in doc[pn].get_text("dict")["blocks"]:
            start = True
            for l in b.get("lines", []):
                t = "".join(s["text"] for s in l["spans"]).strip()
                if not t: continue
                s0 = l["spans"][0]
                yield pn + 1, round(s0["size"], 1), "Bold" in s0["font"], t, start
                start = False

def join(lines):
    out = ""
    for t in lines:
        if out.endswith("-") and t[:1].islower(): out = out[:-1] + t
        else: out = (out + " " + t) if out else t
    return out.strip()

def extract(pdf, first, last, stop_pat=None):
    doc = fitz.open(pdf)
    classes, cur_cls, feat, heading_buf = {}, None, None, None
    def flush_par(f):
        if f and f["_par"]: f["paras"].append(join(f["_par"])); f["_par"] = []
    for pg, sz, bold, t, start in paragraphs(doc, first, last):
        if stop_pat and sz >= 20 and re.match(stop_pat, t): break
        if sz >= 20:                                                   # título de clase (puede ocupar varias líneas)
            if JUNK_CLASS.match(t): continue
            if heading_buf is not None and heading_buf[0] == "cls": heading_buf[1].append(t); continue
            heading_buf = ("cls", [t]); continue
        if heading_buf and heading_buf[0] == "cls":
            name = " ".join(heading_buf[1]).strip(); heading_buf = None
            cur_cls = name; classes.setdefault(cur_cls, []); feat = None; mode = False
        if cur_cls is None: continue
        if sz == 15.0:                                                 # apartado
            flush_par(feat)
            if heading_buf and heading_buf[0] == "h15": heading_buf[1].append(t); continue
            heading_buf = ("h15", [t]); continue
        if sz == 12.0:
            flush_par(feat)
            if heading_buf and heading_buf[0] == "h12": heading_buf[1].append(t); continue
            heading_buf = ("h12", [t]); continue
        if heading_buf:
            kind, parts = heading_buf; name = " ".join(parts).strip(); heading_buf = None
            if kind == "h15":
                if re.match(r"Habilidades\b", name, re.I): feat = None; mode = True
                else: feat = {"name": name, "paras": [], "_par": []}; classes[cur_cls].append(feat); mode = True
            else:
                if SKIP_H.match(name): pass                               # tabla: el texto posterior continúa la habilidad anterior
                else: feat = {"name": name, "paras": [], "_par": []}; classes[cur_cls].append(feat)
        if sz == 11.0 and feat is not None:
            if start and feat["_par"]: flush_par(feat)
            feat["_par"].append(t)
    for fl in classes.values():
        for f in fl:
            flush_par(f); f.pop("_par", None)
    return {k: [f for f in v if f["paras"]] for k, v in classes.items()}

if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "/mnt/user-data/uploads/caja_roja.pdf"
    c = sys.argv[2] if len(sys.argv) > 2 else "/mnt/user-data/uploads/Cronicasdelamarca.pdf"
    res = {"aventuras": extract(a, 16, 38), "cronicas": extract(c, 13, 37, r"Aventureros multiclase")}
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for g, cl in res.items():
        for k, v in cl.items(): print(g, k, len(v), [f["name"] for f in v])
