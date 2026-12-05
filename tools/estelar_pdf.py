#!/usr/bin/env python3
"""Aventuras en la Marca Estelar: clases (cap. 2) y tablas de progresión / salvación -> tools/data/estelar_classes.json
Uso: python3 -I tools/estelar_pdf.py LaMarcaEstelar_web.pdf"""
import sys, re, json, os
import pymupdf as fitz

CLASSES = [  # (nombre, encabezado tal como sale en el texto)
    ("Aventurero/a Espacial", r"Aventurero/a\s*\n?Espacial"), ("Cantante de Rock", r"Cantante de\s*\n?Rock"), ("Científico/Técnico", r"Científico/\s*\n?Técnico"),
    ("Explorador Estelar", r"Explorador\s*\n?Estelar"), ("Macarra Espacial", r"Macarra\s*\n?Espacial"), ("Marine Espacial", r"Marine Espacial"),
    ("Médico", r"Médico\s*\n?Requisitos"), ("Mutante", r"Mutante\s*\n?Requisitos"), ("Piloto", r"Piloto\s*\n?Requisitos"),
    ("Pirata Espacial", r"Pirata Espacial\s*\n?Requisitos"), ("Psíquico", r"Psíquico\s*\n?Requisitos"), ("Robot", r"Robot\s*\n?Requisitos")]
SAVE_ORDER = ["Aventurero/a Espacial", "Cantante de Rock", "Científico/Técnico", "Explorador Estelar", "Marine Espacial",
              "Médico", "Macarra Espacial", "Mutante", "Piloto", "Pirata Espacial", "Psíquico", "Robot"]   # orden de las tablas en las págs. 66-68
AB = {"Fuerza": "fue", "Destreza": "des", "Constitución": "con", "Inteligencia": "int", "Sabiduría": "sab", "Carisma": "car", "Mutación": "mut"}
SKILLS = ["Acrobacias", "Aguante", "Averiguar Intenciones", "Escalar", "Intimidar", "Nadar", "Percepción", "Persuasión", "Sigilo", "Supervivencia",
          "Ciencia", "Computadora", "Comunicaciones", "Delito", "Demoliciones", "Evaluar", "Medicina", "Pilotar", "Poner/Quitar Trampas", "Rastrear", "Reparar",
          "Usar Aparatos Alienígenas", "Usar Sustancias Peligrosas"]

def clean(s):
    s = s.replace("\xad\n", "").replace("\xad", "").replace("-\n", "")
    return re.sub(r"\s*\n\s*", " ", s).strip()

def num(s):
    s = s.replace(".", "").replace("+", "").replace("*", "").strip()
    return 0 if s in ("-", "–", "") else int(s)

def page_text(d, a, b):
    return "\n".join(d[i].get_text() for i in range(a, b + 1))

def progression(body, width):
    """Filas de la tabla «Progresión de Niveles…» a partir del flujo de texto (una celda por línea)."""
    m = re.search(r"Base\s*\n[^\n]*\n?[^\n]*\n?\s*1\n0\n", body) or re.search(r"\n1\n0\n", body)
    j = body.index("\n1\n0\n", m.start() if m else 0)
    toks = [t.strip() for t in body[j + 1:].replace("\xad", "").split("\n") if t.strip()]
    rows, k, lvl = [], 0, 1
    while k + width <= len(toks) and toks[k] == str(lvl):
        r = toks[k:k + width]
        if not re.fullmatch(r"[\d\.]+", r[1]): break
        rows.append(r); k += width; lvl += 1
    return rows

def build(pdf):
    d = fitz.open(pdf)
    full = page_text(d, 23, 43)
    res = {}
    # posiciones de cada clase
    starts = []
    for name, pat in CLASSES:
        m = re.search(pat + (r"" if "Requisitos" in pat else r"\s*\n?Requisitos"), full)
        starts.append((name, m.start()))
    starts.append(("_end", len(full)))
    extra_cols = {"Médico": 1, "Psíquico": 2, "Robot": 1}
    for (name, a), (_, b) in zip(starts, starts[1:]):
        block = full[a:b]
        meta = clean(block.split("Nivel Máximo:")[0])
        c = {"name": name}
        m = re.search(r"Requisitos:\s*(.*?)\s*Característica", meta); c["requisitos"] = m.group(1) if m else ""
        c["req"] = {}
        for ab, k in AB.items():
            mm = re.search(ab + r"\s*\([A-Z]+\)\s*(\d+)", c["requisitos"])
            if mm: c["req"][k] = int(mm.group(1))
        m = re.search(r"Característica[s]? Principal(?:es)?:\s*(.*?)\s*Dado de golpe", meta); c["principal"] = m.group(1) if m else ""
        c["primary"] = [AB[x] for x in AB if x in c["principal"]]
        m = re.search(r"Dado de golpe:\s*1d(\d+)", meta); c["dg"] = int(m.group(1))
        m = re.search(r"Habilidades de Clase:\s*(.*)$", meta); c["habilidades_txt"] = m.group(1).strip() if m else ""
        nospace = lambda x: re.sub(r"\s+", "", x.lower())
        c["skills"] = [s for s in SKILLS[10:] if nospace(s)[:14] in nospace(c["habilidades_txt"])]
        m = re.search(r"Nivel Máximo:\s*(\d+)", clean(block)); c["maxLevel"] = int(m.group(1))
        # descripción: lo que sigue a «Nivel Máximo», sin tablas ni barras laterales de progresión
        desc = block.split("Nivel Máximo:", 1)[1]
        desc = re.sub(r"\n?\d+\s*\n(?:CAPÍTULO 2º|CLASES DE PERSONAJE)\s*\n", "\n", desc)
        desc = re.sub(r"Progresión de Niveles.*?\* Los modificadores[^\n]*\n[^\n]*\n?", "", desc, flags=re.S | re.I)
        desc = re.sub(r"Progresión de Niveles.*?\n(?=[A-ZÁÉÍÓÚ][a-z])", "", desc, flags=re.S)
        c["text"] = clean(desc)
        res[name] = c
    # tablas de progresión: se leen del flujo de texto de cada página
    TITLE = {"Aventurero": "Aventurero/a Espacial", "Cantante": "Cantante de Rock", "Científico": "Científico/Técnico", "Explorador": "Explorador Estelar", "Macarra": "Macarra Espacial",
             "Marine": "Marine Espacial", "Médico": "Médico", "Mutante": "Mutante", "Piloto": "Piloto", "Pirata": "Pirata Espacial", "Psíquico": "Psíquico", "Robot": "Robot"}
    width = {"Médico": 9, "Psíquico": 7, "Robot": 6}
    for m in re.finditer(r"Progresión de Niveles d[eol]+(?:/la)? ?(?:l )?([^\n]+)", full):
        key = next(v for k, v in TITLE.items() if k in m.group(1))
        rows = progression(full[m.start():m.start() + 6000], width.get(key, 5))
        res[key]["progression"] = [{"level": int(r[0]), "xp": num(r[1]), "dg": r[2], "ba": num(r[3]), "sp": num(r[4]), "extra": [num(x) for x in r[5:]]} for r in rows]
    # tiradas de salvación (págs. 66-68, una tabla por clase, en el orden SAVE_ORDER)
    ts = []
    for pg in (66, 67, 68):
        for t in d[pg].find_tables().tables:
            rows = t.extract()
            if len(rows) == 1 and "\n" in rows[0][0]:       # tabla en una sola fila: columnas apiladas
                cols = [c.split("\n") for c in rows[0]]
                nhs = [next(i for i, x in enumerate(c) if re.fullmatch(r"\d+", x)) for c in cols[1:]]
                head = ["Nivel"] + [" ".join(c[:n]) for c, n in zip(cols[1:], nhs)]
                rows = [head] + [[cols[0][1 + k]] + [c[n + k] for c, n in zip(cols[1:], nhs)] for k in range(len(cols[0]) - 1)]
            exp = []
            for r in rows:   # celdas con varias líneas = varias filas de la tabla
                parts = [(c or "").split("\n") for c in r]
                n = max(len(x) for x in parts)
                if n > 1 and r[0] != "Nivel" and all(len(x) in (1, n) for x in parts[1:]) and len(parts[0]) == n:
                    exp += [[x[i] if len(x) == n else x[0] for x in parts] for i in range(n)]
                else: exp.append([(c or "").replace("\n", " ") for c in r])
            ts.append(exp)
    ts = [t for t in ts if t[0][0] == "Nivel" and len(t) > 1]
    return res, d, ts

def attach_saves(out, ts):
    """Salvaciones por nivel en el orden CONFIG.MARCA.saves de Estelar: veneno, aparatos, radiación, aliento, psiónica (el mutante usa «petrificación o parálisis» en lugar de aparatos)."""
    assert len(ts) == len(SAVE_ORDER), len(ts)
    for name, t in zip(SAVE_ORDER, ts):
        head = [h.lower() for h in t[0]]
        idx = lambda *keys: next(i for i, h in enumerate(head) if any(k in h for k in keys))
        cols = [idx("veneno"), idx("aparatos", "petrific"), idx("radiaci"), idx("aliento"), idx("psi")]
        byl = {}
        for r in t[1:]:
            a, _, b = r[0].replace("+", "-99").partition("-")
            for l in range(int(a), int(b or a) + 1): byl[l] = [int(r[c]) for c in cols]
        for row in out[name]["progression"]: row["saves"] = byl.get(row["level"], byl[max(k for k in byl if k <= 99 and k <= row["level"])] if row["level"] in byl else byl[max(byl)])

if __name__ == "__main__":
    out, d, ts = build(sys.argv[1])
    attach_saves(out, ts)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "estelar_classes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in out.items(): print(k, v["dg"], v["req"], v["primary"], v["skills"], v["maxLevel"], len(v["progression"]), v["progression"][0]["saves"], v["progression"][-1]["saves"])
