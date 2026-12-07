"""Criaturas y PNJ de los módulos (La Taiga maldita, El altar impío, Tiempos oscuros en Dormunder, No profanarás el sueño de los muertos, La pirámide del faraón negro).
Los datos salen de tools/extract_modulos.py (tools/data/suplemento_modulos.json); solo se importan las fichas cuyo nombre se leyó limpio y que no están ya en el bestiario."""
import json, os, re, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = {"Kobold, hechicero": "Kobold hechicero"}
SKIP = {"Acarreador enano", "nigromántico singular)"}
def norm(s): return unicodedata.normalize("NFD", re.sub(r"\(.*?\)", "", s).lower().strip()).encode("ascii", "ignore").decode()
def limpio(n): return bool(n) and len(n) <= 48 and not re.search(r"[;:]|^\d|^\(|^[a-zá-ú]|efectos del juego|^CA\b", n) and not n.endswith(".")
def numero(s, k):
    m = re.search(rf"{k}:? ?\+?(\d+)", s); return int(m.group(1)) if m else None
def build(g):
    add_actor, p, A, gsave, SK, packs, actors = g["add_actor"], g["p"], g["A"], g["gsave"], g["SK"], g["packs"], g["actors"]
    S = "aventuras-suplemento-"
    ya = {norm(d["name"]) for k in actors if k.startswith("aventuras-") for d in actors[k]}
    n = 0
    datos = [e for f in ("suplemento_modulos.json", "suplemento_modulos2.json", "suplemento_modulos3.json") for e in json.load(open(os.path.join(HERE, "data", f), encoding="utf-8"))]
    for e in datos:
        name = NAMES.get(e["name"], e["name"]); s = e["stat"]
        if not limpio(name) or name in SKIP or norm(name) in ya or e["ca"] is None or not e["px"]: continue
        ya.add(norm(name))
        dg = re.match(r"(\d+)\s*(?:\+\s*(\d+))?", e["dg"] or ""); hd = int(dg.group(1)) if dg else 1; bon = int(dg.group(2)) if dg and dg.group(2) else 0
        ts = re.search(r"(?:TS|Salvaci[oó]n|Tirada de salvaci[oó]n):? ?([A-Za-z]+)? ?(\d+)", s); tsl = int(ts.group(2)) if ts else hd
        mv = re.search(r"Mov(?:imiento)?:? ?(\d+)", s); mv = int(mv.group(1)) if mv else 9
        ml = numero(s, "ML") or numero(s, "Moral") or 8
        al = (re.search(r"(?:AL|Alineamiento);? ?:? ?([A-Za-zé]+)", s) or [None, ""])[1]
        vt = (re.search(r"Tesoro:? ?([^;]+)", s) or [None, ""])[1].strip()
        dmg = re.findall(r"\d+[dD]\d+(?:\s?[+-]\s?\d+)?", re.sub(r"^.*?(?:Ataque|ATQ|Ataques)", "", s, count=1)) or ["1d6"]
        atq = [(f"Ataque {i + 1}" if len(dmg) > 1 else "Ataque", d.lower().replace(" ", ""), "") for i, d in enumerate(dmg[:3])]
        hp = e["pg"] or max(1, round(hd * 4.5)) + bon
        add_actor(S + "bestiario", A, name, {"hd": {"count": hd, "faces": 8, "bonus": bon}, "hp": {"value": hp, "max": hp}, "ac": {"value": e["ca"], "alt": f"{19 - e['ca']}"}, "ba": e["ba"] or 0, "attackBonus": 0,
            "movement": mv, "movementText": f"{mv} m", "saves": dict(zip(SK, gsave(tsl))), "saveText": f"G{tsl}", "saveCat": "F", "morale": min(ml, 12), "treasure": vt, "alignment": al, "xp": e["px"] or 0,
            "count": "", "size": "", "intelligence": "", "kind": ""}, atq, "", name,
            f"<p><em>Fuente: {e['mod']}.</em></p>" + ("<p><em>El módulo no indica los PX: se han estimado según los dados de golpe.</em></p>" if e.get("estimado") else "") + f"<p><b>Ficha del módulo:</b> {s}</p><p><em>Las salvaciones se muestran como las del guerrero del nivel indicado; consulta la ficha original para la categoría exacta.</em></p>")
        n += 1
    print("criaturas de módulos:", n)
    import supl_modulos_objetos, supl_pozas; supl_modulos_objetos.build(g); supl_pozas.build(g)
