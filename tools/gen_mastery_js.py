"""Genera module/mastery-data.mjs a partir de tools/data/suplemento_maestria.json (tablas del Compendio, cap. 5)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "data", "suplemento_maestria.json")
OUT = os.path.join(HERE, "..", "module", "mastery-data.mjs")

def num(x):
    m = re.search(r"[+-]?\d+", x.replace("−", "-").replace("–", "-")) if x not in ("-", "—", "") else None
    return int(m.group()) if m else 0

# Alias de armas del sistema que no coinciden con el título de la tabla
ALIAS = {
    "Hacha de combate o batalla": ["Hacha de combate", "Hacha de batalla"], "Hacha de asta o de petos": ["Hacha de asta", "Hacha de petos"],
    "Asspiel, Espotón": ["Asspiel", "Espotón", "Espontón"], "Alabarda de sable": ["Alabarda sable"], "Boleadoras": ["Boleadora"], "Lanza de justa": ["Lanza de caballería"],
    "Hacha de mano": ["Hacha arrojadiza"], "Espada corta, Khopesh, Wakizashi, Kukri losong": ["Espada khopesh", "Khopesh", "Wakizashi", "Kukri", "Kukri losong"],
    "Martillo pesado, Mangual": ["Martillo pesado", "Mangual"], "Cuchillo de brecha, Naginata": ["Cuchillo de brecha", "Naginata"],
    "Martillo de Kondor, Kama": ["Martillo de Kondor", "Kama"], "Espada de dos manos, Dadao": ["Espada de dos manos", "Dadao"],
}

def names(title):
    out = [a.strip() for a in title.split(",") if a.strip()]
    return list(dict.fromkeys(out + ALIAS.get(title, [])))

def build():
    tables = []
    for t in json.load(open(SRC, encoding="utf-8")):
        heads = t["heads"]; assert heads[0] == "Bonificador al ataque", t["title"]
        hasdmg = heads[1] == "Daño"; first = 2 if hasdmg else 1
        rows = []
        for r in t["rows"]:
            extra = {h: c for h, c in zip(heads[first:], r[first + 1:]) if c not in ("-", "—", "")}
            rows.append({"atk": num(r[1]), "dmg": re.sub(r"\s+", "", r[2]) if hasdmg and r[2] not in ("-", "") else "", "extra": extra})
        tables.append({"title": t["title"], "names": names(t["title"]), "rows": rows})
    return tables

def write():
    body = json.dumps(build(), ensure_ascii=False, indent=1)
    open(OUT, "w", encoding="utf-8").write(
        "/* GENERADO por tools/gen_mastery_js.py — tablas de maestría en armas del Compendio de reglas (cap. 5). No editar a mano. */\n"
        f"export const MASTERY_TABLES = {body};\n")

if __name__ == "__main__":
    write()
