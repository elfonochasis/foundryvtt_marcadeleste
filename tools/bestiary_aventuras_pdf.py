#!/usr/bin/env python3
"""Extrae el bestiario de la Caja Roja (pp. 143-190) -> tools/data/bestiary_aventuras.json
Uso: python3 -I tools/bestiary_aventuras_pdf.py /ruta/caja_roja.pdf
Los monstruos con ficha en línea ("CA 5 [14], DG 6 (39 pg), ATQ …, PX 600.") se leen directamente; los grupos con tabla
(dragones, elementales, grandes felinos, gigantes, gólems) se transcriben en TABLAS más abajo porque la tabla del PDF viene en columnas."""
import sys, re, json, os
import pymupdf as fitz

PDF = sys.argv[1] if len(sys.argv) > 1 else "/mnt/user-data/uploads/caja_roja.pdf"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "bestiary_aventuras.json")
TABLE_GROUPS = {"Dragón", "Elemental", "Grandes felinos", "Gigantes", "Golem"}

def lines_of(doc, first=144, last=192):
    rows = []
    for pn in range(first, last + 1):
        for b in doc[pn].get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                txt = "".join(s["text"] for s in l["spans"]).strip()
                if txt:
                    s0 = l["spans"][0]
                    rows.append((pn + 1, round(s0["size"], 1), "Unzial" in s0["font"].title(), "Bold" in s0["font"], txt))
    return rows

def clean(t): return re.sub(r"\s+", " ", t.replace("- ", "-") if False else t).strip()

def join_wrapped(parts):
    out = ""
    for p in parts:
        p = p.strip()
        if out.endswith("-") and p[:1].islower(): out = out[:-1] + p     # palabra cortada a final de línea
        else: out += ("" if not out else " ") + p
    return out

def num(s): return int(s.replace(".", "")) if s and s.strip().replace(".", "").isdigit() else None

def parse_stat(text):
    t = re.sub(r"\s+", " ", text)
    m = {}
    g = lambda pat, flags=0: (re.search(pat, t, flags) or [None, None])[1]
    ca = re.match(r"CA\s+(-?\d+|-)\s*(?:\[(-?\d+)\])?", t)
    m["ca"] = None if not ca or ca.group(1) == "-" else int(ca.group(1))
    m["caPos"] = int(ca.group(2)) if ca and ca.group(2) else None
    m["dgText"] = g(r"DG\s+(.+?)(?:\s*\(|,\s*ATQ)")
    m["hpAvg"] = num(g(r"DG[^()]*\((\d+)\s*pg\)"))
    m["atq"] = g(r"ATQ\s+(.+?),\s*BA\b")
    m["ba"] = g(r"\bBA\s+(.+?),\s*MV")
    m["mv"] = g(r"\bMV\s+(.+?),\s*TS")
    m["ts"] = g(r"\bTS\s+(.+?),\s*ML")
    m["ml"] = g(r"\bML\s+(.+?),\s*VT")
    m["vt"] = g(r"\bVT\s+(.+?),\s*AL")
    m["al"] = g(r"\bAL\s+(.+?),\s*PX")
    m["px"] = g(r"\bPX\s+(.+?)\.(?:\s|$)")
    return m

def extract(doc):
    rows = lines_of(doc)
    mons, group, variant = [], None, None
    i = 0
    # saltar hasta la primera ficha
    while i < len(rows):
        pg, sz, un, bold, txt = rows[i]
        if un and sz >= 14:
            if txt in ("Capítulo 10:", "La Marca del este") or txt.startswith("Capítulo"): break
            if txt != "Bestiario": group, variant = txt, None
            i += 1; continue
        if un and 11.5 <= sz <= 12.5 and group:
            variant = txt; i += 1; continue
        if un and sz < 11:
            i += 1; continue
        if txt.startswith("CA ") and re.match(r"CA\s+(-?\d+|-)\b", txt) and group not in TABLE_GROUPS:
            blk = [txt]; j = i + 1
            while j < len(rows) and not re.search(r"\bPX\s+[^,]*?\.(\s|$)", " ".join(blk) + " ") and j < i + 10:
                if rows[j][2] and rows[j][1] >= 11: break
                blk.append(rows[j][4]); j += 1
            stat = join_wrapped(blk)
            # PX puede ir seguido del inicio de la descripción en la misma línea
            mm = re.search(r"\bPX\s+(Ver descripción|Según[^.]*|[\d./ ]+)\.\s*(.*)$", stat)
            desc_first = mm.group(2) if mm else ""
            if mm: stat = stat[:mm.end(1) + 1]
            desc = [desc_first] if desc_first else []
            while j < len(rows):
                r = rows[j]
                if r[2] and r[1] >= 11: break
                if r[2] and r[1] < 11: j += 1; continue          # número de página
                if re.fullmatch(r"\d{3}", r[4]): j += 1; continue
                desc.append(r[4]); j += 1
            name = variant if variant and group not in (variant,) else group
            if variant and variant not in ("Negro", "Pardo", "Polar", "Cavernas") and group in ("Oso",): name = f"Oso {variant.lower()}"
            if group == "Oso" and variant in ("Negro", "Pardo", "Polar", "Cavernas"):
                name = "Oso " + ("de las cavernas" if variant == "Cavernas" else variant.lower())
            mons.append({"name": name, "group": group, "page": pg, "stat": stat, **parse_stat(stat), "desc": join_wrapped(desc)})
            i = j; variant = variant  # el siguiente bloque del mismo grupo lleva su propio subtítulo
            continue
        i += 1
    return mons

if __name__ == "__main__":
    doc = fitz.open(PDF)
    mons = extract(doc)
    json.dump(mons, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(mons), "fichas ->", OUT)
    for m in mons: print(f"{m['name']:<26} CA {m['ca']} DG {m['dgText']} ({m['hpAvg']}) BA {m['ba']} MV {m['mv']} TS {m['ts']} ML {m['ml']} VT {m['vt']} AL {m['al']} PX {m['px']}")
