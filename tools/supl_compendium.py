#!/usr/bin/env python3
"""Compendium de reglas (caja Verde) -> tools/data/suplemento_compendium.json: monstruos, objetos mágicos, equipo.
Uso: python3 -I tools/supl_compendium.py <dir de PDF>"""
import sys, re, json, os, glob
import pymupdf as fitz
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from supl_xorandor import XKEY, KEYMAP, join

def lines(doc, p0, p1):
    out = []
    for pn in range(p0, p1 + 1):
        for b in doc[pn].get_text("dict")["blocks"]:
            if b["type"] != 0: continue
            for l in b["lines"]:
                t = "".join(s["text"] for s in l["spans"]).replace("\xad", "").strip()
                if not t or re.fullmatch(r"\d{1,3}", t): continue
                out.append((pn, t, all("Bold" in s["font"] for s in l["spans"] if s["text"].strip())))
    return out

def monsters(doc):
    """Capítulo 13 (págs. 232-323): «Nombre» + ficha en líneas + descripción."""
    L = lines(doc, 232, len(doc) - 1); out = []; cur = None; i = 0
    while i < len(L):
        pn, t, bold = L[i]
        if t.startswith("Clase de armadura:"):
            names = []
            j = i - 1
            while j >= 0 and len(L[j][1]) < 50 and not re.search(r"[.,;:]$", L[j][1]) and (cur is None or j > cur.get("_idx", -1)) and len(names) < 2:
                names.insert(0, L[j][1]); j -= 1
            if cur: cur["text"] = join(cur.pop("_b")[:-len(cur.pop("_trim", []) or []) or None]) if False else join(cur.pop("_b")); out.append(cur)
            name = names[-1] if names else "?"
            # el nombre puede repetirse (cabecera de grupo + variante): usar la última línea corta
            cur = {"name": name, "page": pn + 1, "_b": [], "_idx": i}
            last = None; i += 1; L_i = i - 1
            cur["ca"] = t.split(":", 1)[1].strip()
            while i < len(L):
                m = XKEY.match(L[i][1])
                if not m:
                    if last and last != "px" and re.match(r"^[a-záéíóúñ(+\-\d]", L[i][1]) and len(L[i][1]) < 60 and not re.match(r"^[A-Z]", L[i][1]): cur[last] += " " + L[i][1]; i += 1; continue
                    break
                last = KEYMAP[m.group(1)]; cur[last] = m.group(2).strip(); i += 1
                if last == "px": break
            continue
        if cur is not None: cur["_b"].append(t)
        i += 1
    if cur: cur["text"] = join(cur.pop("_b")); out.append(cur)
    # el nombre de la siguiente criatura queda al final del texto anterior: se retira
    for k in range(len(out) - 1):
        nxt = out[k + 1]["name"]; body = out[k]["text"]
        for cand in (nxt + " " + nxt, nxt):
            if body.endswith(cand): body = body[: -len(cand)].rstrip(); break
        out[k]["text"] = body
    for r in out: r.pop("_idx", None)
    return out

if __name__ == "__main__":
    doc = fitz.open(glob.glob(sys.argv[1] + "/compendium-de-reglas.pdf")[0])
    mons = monsters(doc)
    print(len(mons), [m["name"] for m in mons])
    json.dump({"monsters": mons}, open(os.path.join(HERE, "data", "suplemento_compendium.json"), "w"), ensure_ascii=False, indent=1)
