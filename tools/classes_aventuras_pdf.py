"""Tablas de las 17 clases de Caja Roja leídas del PDF -> tools/data/classes_aventuras.json
Uso: python3 -I tools/classes_aventuras_pdf.py caja_roja.pdf"""
import sys, re, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pymupdf as fitz
from xp_tables import groups
from classes_from_pdf import extract, num
ORDER = ["Clérigo", "Elfo", "Enano", "Explorador", "Guerrero", "Halfling", "Ladrón", "Mago", "Paladín", "Asesino", "Bárbaro", "Bardo", "Druida", "Elfo Oscuro", "Gnomo", "Semielfo", "Semiorco"]
def norm(s): return re.sub(r"[^a-z ]", "", s.lower().replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u"))
def build(pdf):
    gs = groups(pdf, 16, 38)
    assert len(gs) == 17, len(gs)
    res = {}
    for name, g in zip(ORDER, gs):
        rows = []
        for r in g:
            if r.get("gap") or r["level"] != len(rows) + 1: break
            rows.append(r)
        xp = [r["xp"] for r in rows]; ba = [r["ba"] for r in rows]
        fixed_from = next((r["level"] for r in rows if r["dg"].startswith("+")), 0)
        incs = [int(re.match(r"\+(\d+)", r["dg"]).group(1)) for r in rows if r["dg"].startswith("+")]
        res[name] = {"xp": xp, "ba": ba, "maxLevel": len(rows), "hpFixedFrom": fixed_from, "hpFixed": incs[0] if incs else 0,
                     "dgIncs": incs, "saves": [], "slots": []}
    last = {}
    for t in extract(pdf):
        cap = norm(t["caption"]); word = "salvacion" if t["kind"] == "save" else "conjuros"
        key = next((n for n in sorted(ORDER, key=lambda s: -len(s)) if f"{word} de {norm(n)}" in cap), None)
        if key: last[t["kind"]] = key
        else:
            key = last.get(t["kind"])
            if not key: print("¿?", t["caption"][-60:], file=sys.stderr); continue
            print("continuación de", key, t["kind"], "pág", t["page"], file=sys.stderr)
            if t["kind"] == "spell" and t["rows"] and t["rows"][0][0] != "1": key = "Paladín"   # la tabla de la pág. 26 (niveles 9-20) es la del paladín
        if t["kind"] == "save":
            for r in t["rows"]:
                if len(r) >= 6 and re.match(r"^\d+(-\d+|\+)?$", r[0]):
                    a, _, b = r[0].replace("+", "-99").partition("-"); res[key]["saves"].append([int(a), int(b or a)] + [int(x) for x in r[1:6]])
        elif t["kind"] == "spell":
            for r in t["rows"]:
                if r and r[0].isdigit() and len(r) >= 2:
                    res[key]["slots"].append([int(r[0])] + [0 if x in "-–" else int(x) for x in r[1:] if re.fullmatch(r"-|–|\d+", x)])
    return res
if __name__ == "__main__":
    out = build(sys.argv[1])
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "classes_aventuras.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in out.items(): print(k, "niv", v["maxLevel"], "PG fijos desde", v["hpFixedFrom"], "+", v["hpFixed"], "| saves", len(v["saves"]), "| slots", len(v["slots"]))
