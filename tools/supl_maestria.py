"""Tablas de maestría en armas del Compendio de reglas (pp. 67-79), extraídas con las tablas del PDF."""
import fitz, re, json, os, sys
LV = ["Sin entrenar", "Básico", "Entrenado", "Experto", "Maestro", "Gran Maestro"]
def cl(s): return re.sub(r"\s+", " ", (s or "").replace("­", "")).strip()
VOC = [("Bonificador a la armadura", r"bonificador a la\s*armadura"), ("Bonificador al ataque", r"bonificador\s*al ataque"), ("Pérdida de iniciativa", r"p[eé]rdida de\s*iniciativa"), ("Salvación por veneno", r"salvaci[oó]n por veneno"),
       ("Salvación contra atrapar", r"salvaci[oó]n contra atrapar"), ("Descarga adicional", r"descarga adicional"), ("Doble daño", r"doble (?:de )?da[nñ]o"), ("Daño", r"da[nñ]o"), ("Enganchar", r"enganchar"), ("Desviar", r"desviar"),
       ("Desarmar", r"desarmar"), ("Aturdir", r"aturdir"), ("Alcance", r"alcance"), ("Atrapar", r"atrapar"), ("Desmontar", r"desmontar"), ("Ensartar", r"ensartar"), ("Noquear", r"noquear"), ("Cargar", r"cargar")]
def columnas(txt, n):
    t = txt.lower().replace("\n", " "); hits = []
    for name, rx in VOC:
        for m in re.finditer(rx, t):
            if not any(a <= m.start() < b for a, b, _ in hits): hits.append((m.start(), m.end(), name))
    hits.sort(); return [h[2] for h in hits]
def armas(base):
    d = fitz.open(os.path.join(base, "compendium-de-reglas.pdf")); out = []
    for pn in range(68, 79):
        pg = d[pn]; words = pg.get_text("words")
        for tb in pg.find_tables().tables:
            rows = tb.extract()
            first = next((i for i, r in enumerate(rows) if cl(r[0]).lower().startswith("sin entrenar")), None)
            if first is None: continue
            x0, y0, x1, y1 = tb.bbox
            above = [w for w in words if y0 - 22 <= w[3] <= y0 + 3 and x0 - 5 <= w[0] <= x1]
            title = cl(" ".join(w[4] for w in sorted(above, key=lambda w: (round(w[1]), w[0]))))
            ncol = max(len(r) for r in rows); mg = [""] * ncol
            for r in rows[:first]:
                for i, c in enumerate(r):
                    if cl(c): mg[i] = (mg[i] + " " + cl(c)).strip()
            hdrtxt = " | ".join(m for m in mg if m)
            if not title:
                tc = [cl(c) for c in rows[0] if cl(c)]; title = tc[0] if len(tc) == 1 else ""
            data = [[cl(c) for c in r if cl(c)] for r in rows[first:]]; data = [r for r in data if r]
            out.append({"title": title, "hdr": hdrtxt, "rows": data, "page": pn + 1})
    for t in out: t["heads"] = columnas(t["hdr"], len(t["rows"][0]) - 1 if t["rows"] else 0)
    return out
TITULOS = ["Alabarda", "Alabarda de sable", "Asspiel, Espotón", "Arco corto", "Arco largo", "Ballesta ligera", "Ballesta de mano", "Ballesta de repetición", "Ballesta pesada", "Boleadoras", "Bastón", "Cachiporra", "Cerbatana", "Cestus",
 "Cimitarra, Maquiahuitl", "Corcesca", "Cuchillo de brecha, Naginata", "Daga, Daga de plata, Kris", "Espada bastarda", "Espada de dos manos, Dadao", "Espada corta, Khopesh, Wakizashi, Kukri losong", "Espada larga", "Garrote", "Hacha de mano",
 "Hacha de asta o de petos", "Hacha de combate o batalla", "Katana", "Lanza, Yari, Arpón", "Látigo", "Martillo ligero", "Martillo pesado, Mangual", "Nunchaku", "Maza, Lucero del Alba", "Partesana, Pico de Grajo", "Pica ligera",
 "Martillo de Kondor, Kama", "Sai", "Shuriken", "Tridente", "Tetsubo", "Red"]
def arreglar(r):
    out = []
    for t, n in zip(r, TITULOS):
        t["title"] = n; rows = [[re.sub(r"^\+ ", "+", c) for c in x] for x in t["rows"]]
        # celdas partidas «-1 contra» + «1»
        fixed = []
        for x in rows:
            y = []; i = 0
            while i < len(x):
                if re.search(r"contra\s*$", x[i]) and i + 1 < len(x): y.append(re.sub(r"(\d)contra", r"\1 contra", x[i]) + " " + x[i + 1]); i += 2
                else: y.append(x[i]); i += 1
            fixed.append(y)
        t["rows"] = fixed
        if n == "Cerbatana": t["heads"] = ["Bonificador al ataque", "Daño", "Salvación por veneno", "Alcance"]
        if n in ("Martillo ligero", "Tridente"): t["heads"] = ["Bonificador al ataque"] + t["heads"]
        if n == "Cestus":
            t["rows"] = [["Sin entrenar", "-", "1"], ["Básico", "-", "1d3"], ["Entrenado", "+2", "1d4+1"], ["Experto", "+4", "2d4"], ["Maestro", "+6", "2d4"], ["Gran Maestro", "+8", "3d4"]]
        if n == "Pica ligera": t["rows"][-1] = t["rows"][-1][:4] + ["—"] + t["rows"][-1][4:]
        if n == "Látigo":
            L, W = [], []
            for x in t["rows"]:
                m = re.match(r"(Sin entrenar|Básico|Entrenado|Experto|Maestro|Gran Maestro)\s*(.*)", x[0]); L.append([m.group(1), m.group(2) or "-"] + x[1:3]); W.append(x[3:])
            out.append({"title": "Lanza de justa", "heads": ["Bonificador al ataque", "Daño", "Cargar"], "rows": L, "page": t["page"]})
            t["rows"] = W; t["heads"] = ["Bonificador al ataque", "Daño", "Atrapar"]
        out.append({k: t[k] for k in ("title", "heads", "rows", "page")})
    for t in out:
        assert all(len(x) == len(t["heads"]) + 1 for x in t["rows"]) and len(t["rows"]) == 6, (t["title"], t["heads"], t["rows"])
    return out
if __name__ == "__main__":
    r = arreglar(armas(sys.argv[1]))
    json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "suplemento_maestria.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
