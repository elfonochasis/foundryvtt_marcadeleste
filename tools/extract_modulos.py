"""Extrae las fichas de criaturas de los módulos de Aventuras en la Marca del Este (texto de pdftotext sin -layout) a tools/data/suplemento_modulos.json.
Uso: python3 tools/extract_modulos.py <dir con .txt>   (revisar a mano los nombres: RENAME / SKIP)."""
import re, sys, json, os, unicodedata
MODS = {"0b371762-La_Taiga_Maldita": "La Taiga maldita", "10b89dd0-El_altar_Impio": "El altar impío", "Tiempos_oscuros_en_Dormunder": "Tiempos oscuros en Dormunder",
        "a734f2e7-no-profanaras-el-sueno-de-los-muertos": "No profanarás el sueño de los muertos", "c5a0b528-b16-la-piramide-del-faraon-negro": "La pirámide del faraón negro"}
def num(s):
    m = re.search(r"-?\d+", s or ""); return int(m.group()) if m else None
def field(blk, *keys):
    for k in keys:
        m = re.search(rf"(?:^|[;,.]\s*){k}\s*[:.]?\s*([^;]+?)(?=\s*[;]|\s*$)", blk, re.I)
        if m: return m.group(1).strip().rstrip(".,")
    return ""
def blocks(txt):
    lines = txt.split("\n"); out = []
    for i, l in enumerate(lines):
        if not re.match(r"\s*CA: ?-?\d+", l): continue
        j = i - 1
        while j >= 0 and not lines[j].strip(): j -= 1
        name = lines[j].strip()
        k = i; body = []
        while k < len(lines) and lines[k].strip(): body.append(lines[k].strip()); k += 1
        stat = " ".join(body)
        # descripción: párrafos siguientes hasta la próxima ficha o encabezado corto
        desc = []; k2 = k
        while k2 < len(lines) and len(" ".join(desc)) < 900:
            t = lines[k2].strip()
            if re.match(r"CA: ?-?\d+", t): break
            if t: desc.append(t)
            k2 += 1
        out.append({"name": name, "stat": stat, "desc": " ".join(desc)})
    return out
if __name__ == "__main__":
    src = sys.argv[1]; res = []
    for f, titulo in MODS.items():
        for b in blocks(open(os.path.join(src, f + ".txt"), encoding="utf-8").read()):
            s = b["stat"]
            ca = re.match(r"CA: ?(-?\d+)", s); dg = re.search(r"DG:? ?([^;(]+?)(?: ?\((\d+) PG\))?[;:]", s); pg = re.search(r"(\d+) PG|PG: ?(\d+)", s)
            res.append({"mod": titulo, "name": b["name"], "stat": s, "desc": b["desc"], "ca": int(ca.group(1)) if ca else None,
                        "dg": dg.group(1).strip() if dg else "", "pg": int(next(x for x in pg.groups() if x)) if pg else None,
                        "ba": num(field(s, "BA")), "px": num((re.search(r"PX[:.] ?([\d.]+)", s) or [None, ""])[1].replace(".", "") if re.search(r"PX[:.] ?([\d.]+)", s) else "")})
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "suplemento_modulos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(res))
