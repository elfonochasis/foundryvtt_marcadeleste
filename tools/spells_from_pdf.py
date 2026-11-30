#!/usr/bin/env python3
"""Extrae las fichas de conjuros de los PDF oficiales a tools/data/spells_*.json.
Uso: python3 tools/spells_from_pdf.py <caja_roja.pdf> <cronicas.pdf>"""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdf_extract import stream
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
def dehyph(lines):
    out = ""
    for ln in lines:
        ln = ln.strip()
        if not ln: continue
        if out.endswith("-") and ln[:1].islower(): out = out[:-1] + ln
        else: out = (out + " " + ln) if out else ln
    return re.sub(r"\s+", " ", out).strip()
CLS = {"mago": "mago", "mago y elfo": "mago", "clérigo": "clerigo", "druida": "druida", "ilusionista": "ilusionista"}

def caja(path):
    s = stream(path, 57, 121); out = []; cls = None; lvl = 0; cur = None
    def fin():
        nonlocal cur
        if cur and (cur["range"] or cur["duration"]): out.append(cur)
        cur = None
    for pg, f, sz, t in s:
        if f == "UnZialishALME" and sz >= 15:
            m = re.match(r"conjuros de (mago y elfo|mago|cl[ée]rigo|druida)(?: de)?(?: nivel)?\s*(\d)?", t.lower())
            if m:
                fin(); cls = CLS.get(m.group(1), m.group(1).replace("é", "é"))
                if m.group(1) in ("clérigo", "clerigo"): cls = "clerigo"
                if m.group(2): lvl = int(m.group(2))
                elif "nivel" in t.lower(): lvl += 1
                else: lvl = 0
            elif "nivel" in t.lower() or "Conjuros" in t: fin(); cur = None
            continue
        if f == "UnZialishALME" and sz == 22: fin(); lvl = 0; continue
        if cls is None or lvl == 0: continue
        if f == "UnZialishALME" and sz == 12:
            fin(); cur = {"name": t.strip(), "cls": cls, "level": lvl, "range": "", "duration": "", "body": [], "page": pg}; continue
        if cur is None or sz < 10: continue
        if f.endswith("Bold-SC7") and t.startswith("Alcance:"): cur["range"] = t.split(":", 1)[1].strip()
        elif f.endswith("Bold-SC7") and t.startswith("Duración:"): cur["duration"] = t.split(":", 1)[1].strip()
        else: cur["body"].append(t)
    fin()
    for r in out: r["body"] = dehyph(r["body"])
    return out

def cronicas(path):
    s = stream(path, 78, 146); out = []; cur = None; i = 0
    def fin():
        nonlocal cur
        if cur and cur["levels"]: out.append(cur)
        cur = None
    while i < len(s):
        pg, f, sz, t = s[i]; i += 1
        if f == "UnZialishALME" and sz == 12:
            tb = t
            while not re.search(r"\)\s*$", tb) and i < len(s) and s[i][1] == "UnZialishALME" and s[i][2] in (9, 12): tb += " " + s[i][3]; i += 1
            fin(); m = re.match(r"(.+?)\s*\((.+)\)\s*$", tb)
            lv = []
            if m:
                for part in re.split(r",\s*", m.group(2)):
                    mm = re.match(r"\s*(mago|ilusionista|cl[ée]rigo|druida)\s+nivel\s+(\d)", part)
                    if mm: lv.append(("clerigo" if mm.group(1).startswith("cl") else mm.group(1), int(mm.group(2))))
            if lv: cur = {"name": m.group(1).strip(), "levels": lv, "stats": {}, "body": [], "page": pg}
            continue
        if f == "UnZialishALME" and sz >= 15: fin(); continue
        if cur is None: continue
        if sz <= 9:
            for k in ("TL", "Alcance", "Componentes", "Duración", "TS", "RC"):
                if t.startswith(k + ":"): cur["stats"][k] = t.split(":", 1)[1].strip()
        else: cur["body"].append(t)
    fin()
    for r in out: r["body"] = dehyph(r["body"])
    return out

if __name__ == "__main__":
    c = caja(sys.argv[1]); k = cronicas(sys.argv[2])
    os.makedirs(DATA, exist_ok=True)
    json.dump(c, open(os.path.join(DATA, "spells_aventuras.json"), "w"), ensure_ascii=False, indent=1)
    json.dump(k, open(os.path.join(DATA, "spells_cronicas.json"), "w"), ensure_ascii=False, indent=1)
    print("aventuras", len(c), "cronicas", len(k))
