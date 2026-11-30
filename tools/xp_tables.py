"""Tablas de progresión (PX, nivel, DG, BA) de las clases de Caja Roja, leídas de las líneas del PDF por columnas."""
import re, sys
import pymupdf as fitz
XP = re.compile(r"^(\d{1,3}(?:\.\d{3})*)\s+(\d{1,2})\s+(\d{1,2}d\d+|\d{1,2}|\+\d+\s*PG\s*\*{0,2})\s+([+-]?\d+\+?)$")
def lines(page):
    ws = page.get_text("words"); out = []
    for half in (0, 1):
        col = sorted([w for w in ws if (w[0] < page.rect.width / 2) == (half == 0)], key=lambda w: (w[1], w[0]))
        cur = []; y = None
        for w in col:
            if y is None or abs(w[1] - y) > 2.5:
                if cur: out.append((half, y, " ".join(t[4] for t in sorted(cur, key=lambda t: t[0]))))
                cur = [w]; y = w[1]
            else: cur.append(w)
        if cur: out.append((half, y, " ".join(t[4] for t in sorted(cur, key=lambda t: t[0]))))
    return out
def groups(pdf, a, b):
    d = fitz.open(pdf); gs = []
    for pn in range(a - 1, b):
        for h, y, t in lines(d[pn]):
            m = XP.match(t)
            if not m: continue
            xp, lv, dg, ba = m.groups()
            row = {"xp": int(xp.replace(".", "")), "level": int(lv), "dg": dg, "ba": int(ba.replace("+", "")), "page": pn + 1}
            if row["level"] == 1 and row["xp"] == 0: gs.append([row])
            elif gs and row["level"] == gs[-1][-1]["level"] + 1: gs[-1].append(row)
            else: gs and gs[-1].append({**row, "gap": True})
    return gs
if __name__ == "__main__":
    gs = groups(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    print(len(gs), "tablas")
    for g in gs: print(g[0]["page"], len(g), g[-1]["level"], [r["xp"] for r in g][:4], any(r.get("gap") for r in g))
