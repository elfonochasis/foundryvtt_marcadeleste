"""Objetos mágicos y artefactos del Tomo de magia (SP1, pp. 18-21)."""
import fitz, re, json, sys, os
def dehyph(t): return re.sub(r"­\s*|\s*­", "", t)
def items(base):
    doc = fitz.open(os.path.join(base, "e469a234-SP1-tomo-de-magia.pdf"))
    out = []; cur = None; started = False
    for pn in range(16, 22):
        pg = doc[pn]; w = pg.rect.width
        lines = []
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                txt = "".join(s["text"] for s in l["spans"]).strip()
                if not txt: continue
                sp = l["spans"][0]; x, y = l["bbox"][0], l["bbox"][1]
                lines.append((0 if x < w / 2 else 1, y, x, txt, sp["font"], round(sp["size"])))
        lines.sort(key=lambda r: (r[0], r[1]))
        for col, y, x, txt, font, size in lines:
            if "Objetos mágicos" in txt and size >= 14: started = True; continue
            if not started: continue
            if txt.isdigit() and y > 700: continue
            if "UnZial" in font and 11 <= size <= 13:
                if cur and cur["_t"] and y - cur["_y"] < 18 and col == cur["_c"]:
                    cur["name"] += " " + txt; cur["_y"] = y; continue
                cur = {"name": txt, "text": "", "page": pn + 1, "_t": True, "_y": y, "_c": col}; out.append(cur)
            elif cur:
                cur["_t"] = False; cur["text"] += " " + txt
    for c in out:
        c["text"] = re.sub(r"\s+", " ", dehyph(c["text"])).strip(); c["name"] = re.sub(r"\s+", " ", dehyph(c["name"])).strip()
        for k in ("_t", "_y", "_c"): c.pop(k)
    return [c for c in out if len(c["text"]) > 40]
if __name__ == "__main__":
    r = items(sys.argv[1]); json.dump(r, open(os.path.join(os.path.dirname(__file__), "data", "suplemento_objetos_tomo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for c in r: print(c["page"], c["name"], "|", c["text"][:70])
