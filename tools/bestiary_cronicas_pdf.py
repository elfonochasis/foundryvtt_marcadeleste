#!/usr/bin/env python3
"""Extrae el bestiario de Crónicas de la Marca (cap. 11) -> tools/data/bestiary_cronicas.json
Uso: python3 -I tools/bestiary_cronicas_pdf.py /ruta/Cronicasdelamarca.pdf"""
import sys, re, json, os
import pymupdf as fitz
PDF = sys.argv[1] if len(sys.argv) > 1 else "/mnt/user-data/uploads/Cronicasdelamarca.pdf"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "bestiary_cronicas.json")
KEYS = ["Número de criaturas", "Tamaño", "DG", "Movimiento", "CA", "Ataques", "Especial", "Salvación", "Inteligencia", "Alineamiento", "Tipo", "Moral", "Valor de tesoro", "Valor PX"]
KRE = re.compile(r"^(" + "|".join(KEYS) + r"):\s*(.*)$")

def join(parts):
    out = ""
    for p in parts:
        p = p.strip()
        if not p: continue
        if out.endswith("-") and p[:1].islower(): out = out[:-1] + p
        else: out += ("" if not out else " ") + p
    return out

def extract(doc, first=159, last=205):
    lines = []
    for pn in range(first, last + 1):
        for l in doc[pn].get_text().split("\n"):
            l = l.strip()
            if l: lines.append((pn + 1, l))
    mons, i = [], 0
    starts = [k for k, (_, l) in enumerate(lines) if l.startswith("Número de criaturas:")]
    for n, s in enumerate(starts):
        name = lines[s - 1][1]
        if not re.match(r"^[A-ZÁÉÍÓÚÑ][^.]{1,40}$", name): continue
        end = starts[n + 1] - 1 if n + 1 < len(starts) else len(lines)
        fields, cur, k = {}, None, s
        while k < end:
            m = KRE.match(lines[k][1])
            if m:
                cur = m.group(1); fields.setdefault(cur, []).append(m.group(2))
                if cur == "Valor PX": k += 1; break
            elif cur:
                if re.fullmatch(r"\d{3}", lines[k][1]) or lines[k][1].startswith("====="): k += 1; continue
                fields[cur][-1] += " " + lines[k][1] if not fields[cur][-1].endswith("-") else lines[k][1]
            k += 1
        desc = join([l for _, l in lines[k:end] if not re.fullmatch(r"\d{3}", l)])
        mons.append({"name": name, "page": lines[s][0], **{key: join(v) if len(v) == 1 else " | ".join(join([x]) for x in v) for key, v in fields.items()}, "desc": desc})
    return mons

if __name__ == "__main__":
    mons = extract(fitz.open(PDF))
    json.dump(mons, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(mons), "criaturas ->", OUT)
    for m in mons: print(f"{m['name']:<24} N {m.get('Número de criaturas')} | {m.get('Tamaño')} | DG {m.get('DG')} | Mov {m.get('Movimiento')} | CA {m.get('CA')} | Sal {m.get('Salvación')} | Int {m.get('Inteligencia')} | AL {m.get('Alineamiento')} | {m.get('Tipo')} | ML {m.get('Moral')} | VT {m.get('Valor de tesoro')} | PX {m.get('Valor PX')}")
