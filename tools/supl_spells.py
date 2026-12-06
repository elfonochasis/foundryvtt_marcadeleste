#!/usr/bin/env python3
"""Conjuros nuevos de los suplementos de Aventuras -> tools/data/suplemento_conjuros.json (Tomo de Magia y Compendium de reglas).
Uso: python3 -I tools/supl_spells.py <dir de PDF>"""
import sys, re, json, os, glob
import pymupdf as fitz
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdf_extract import stream
from spells_from_pdf import dehyph
HERE = os.path.dirname(os.path.abspath(__file__))
CLS = {"mago y elfo": "mago", "mago": "mago", "clérigo": "clerigo", "druida": "druida", "ilusionista": "ilusionista", "paladín": "clerigo"}

def tomo(path):
    out = []; cls = None; lvl = 0; cur = None
    def fin():
        nonlocal cur
        if cur and (cur["range"] or cur["duration"]): out.append(cur)
        cur = None
    for pg, f, sz, t in stream(path, 4, 20):
        if f == "UnZialishALME" and sz >= 15:
            m = re.match(r"conjuros de (mago y elfo|mago|cl[ée]rigo|druida|ilusionista) de nivel (\d)", t.lower())
            fin()
            if m: cls, lvl = CLS[m.group(1).replace("clerigo", "clérigo")], int(m.group(2))
            else: cls = None
            continue
        if cls is None: continue
        if f == "UnZialishALME" and sz == 12:
            if cur and not cur["range"] and not cur["body"]: cur["name"] += " " + t.strip()   # título en dos líneas
            else: fin(); cur = {"name": t.strip(), "cls": cls, "level": lvl, "range": "", "duration": "", "body": [], "page": pg, "src": "Tomo de Magia"}
            continue
        if cur is None: continue
        if t.startswith("Alcance:"): cur["range"] = t.split(":", 1)[1].strip()
        elif t.startswith("Duración:"): cur["duration"] = t.split(":", 1)[1].strip()
        else: cur["body"].append(t)
    fin()
    for r in out: r["body"] = dehyph(r["body"])
    return out

def compendium(path):
    """Hechizos del capítulo 11 (págs. 140-209): nombre en negrita, Alcance/Duración y cuerpo."""
    d = fitz.open(path); out = []; cls = None; lvl = 0; cur = None; ci = 0; ORDER = ["mago", "clerigo", "druida"]
    def fin():
        nonlocal cur
        if cur and (cur["range"] or cur["duration"]) and cur["body"]: out.append(cur)
        cur = None
    for pn in range(140, 205):
        for b in d[pn].get_text("dict")["blocks"]:
            if b["type"] != 0: continue
            for l in b["lines"]:
                t = "".join(s["text"] for s in l["spans"]).strip()
                if not t: continue
                bold = all("Bold" in s["font"] for s in l["spans"] if s["text"].strip())
                m2 = re.match(r"^(\d)º\s*Nivel\s*$", t)
                if m2:
                    fin(); n = int(m2.group(1))
                    if n <= lvl: ci += 1
                    lvl = n; cls = ORDER[min(ci, 2)]; continue
                if bold and len(t) < 50 and not re.match(r"(?i)^(alcance|duraci)", t):
                    if cur and not cur["range"] and not cur["body"]: cur["name"] += " " + t
                    else: fin(); cur = {"name": t, "cls": cls, "level": lvl, "range": "", "duration": "", "body": [], "page": pn + 1, "src": "Compendium de reglas"}
                    continue
                if cur is None or cls is None: continue
                if t.startswith("Alcance:"): cur["range"] = t.split(":", 1)[1].strip()
                elif t.startswith("Duración:"): cur["duration"] = t.split(":", 1)[1].strip()
                else: cur["body"].append(t)
    fin()
    for r in out: r["body"] = dehyph(r["body"])
    return out

if __name__ == "__main__":
    up = sys.argv[1]
    a = tomo(glob.glob(up + "/*SP1-tomo-de-magia.pdf")[0]); print("tomo", len(a))
    b = compendium(glob.glob(up + "/compendium-de-reglas.pdf")[0]); print("compendium", len(b))
    json.dump({"tomo": a, "compendium": b}, open(os.path.join(HERE, "data", "suplemento_conjuros.json"), "w"), ensure_ascii=False, indent=1)
