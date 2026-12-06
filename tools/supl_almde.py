"""Razas del Suplemento de Reglas ALMDE (no oficial, pp. 6-8)."""
import re, json, os
RAZAS = ["Enano", "Elfo", "Gnomo", "Halfling", "Humano", "Kenku", "Semielfo", "Semiorco", "Goblin"]
def razas(t):
    i = t.find("=====PAGE 5====="); j = t.find("=====PAGE 8=====")
    seg = re.sub(r"[ \t]+\n", "\n", t[i:j]); out = []
    idx = []
    for n in RAZAS:
        m = re.search(r"\n" + n + r"\n(?:Requisitos|Puntuación)", seg)
        if m: idx.append((m.start(), n))
    idx.sort()
    for k, (a, n) in enumerate(idx):
        b = idx[k + 1][0] if k + 1 < len(idx) else len(seg)
        blk = re.sub(r"\s+", " ", seg[a + len(n) + 2:b].replace("Razas Humanoides", " "))
        blk = blk.split("=====PAGE")[0]
        f = lambda key, nxt: (re.search(re.escape(key) + r"\s*(.*?)\s*(?=" + nxt + r"|$)", blk) or [None, ""])[1].strip()
        req = f("Requisitos de Puntuación de Característica:", "Característica Principal") or f("Puntuación de Habilidad Ajs./Máx.:", "Bonificación")
        out.append({"name": n, "req": req, "arm": f("Armadura:", "Armas:"), "armas": f("Armas:", "Habilidades Especiales"),
                    "hab": f("Habilidades Especiales:", "Idiomas:"), "idi": re.sub(r"\s*Razas Humanoides.*$", "", f("Idiomas:", "$"))})
    return out
if __name__ == "__main__":
    r = razas(open("/tmp/sup/suplemento_reglas_ALMDE.txt").read())
    json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "suplemento_almde.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for c in r: print(c["name"], "|", c["req"][:50], "|", c["hab"][:50], "|", c["idi"][:40])
