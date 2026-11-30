"""Extrae las tablas de clase de Caja Roja (pp. 16-38): progresión (PX, DG, BA), salvaciones y conjuros, usando find_tables de PyMuPDF."""
import re, sys, json
import pymupdf as fitz
def toks(row): return " ".join(c for c in row if c).split()
def num(s): return int(s.replace(".", ""))
def caption(page, bbox):
    x0, y0, x1, y1 = bbox
    r = fitz.Rect(x0 - 5, max(0, y0 - 40), x1 + 5, y0 + 1)
    return " ".join(page.get_text("text", clip=r).split())
def extract(pdf, a=16, b=38):
    d = fitz.open(pdf); out = []
    for pn in range(a - 1, b):
        pg = d[pn]
        for t in pg.find_tables().tables:
            rows = [toks(r) for r in t.extract()]
            head = " ".join(rows[0]) if rows else ""
            cap = caption(pg, t.bbox)
            kind = "xp" if "Experiencia" in head else "save" if ("Venenos" in head or "Varitas" in head) else "spell" if "conjuro" in head.lower() else None
            if not kind: continue
            out.append({"page": pn + 1, "kind": kind, "caption": cap, "head": head, "rows": rows[1:]})
    return out
if __name__ == "__main__":
    for t in extract(sys.argv[1]):
        print("\n--- pág", t["page"], t["kind"], "|", t["caption"][-90:])
        print("   cab:", t["head"][:100])
        for r in t["rows"]: print("  ", r)
