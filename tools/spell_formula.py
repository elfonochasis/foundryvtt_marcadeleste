import re
KW = re.compile(r"da[ñn]o|puntos de golpe|\bPG\b|cura\b|curar|sana\b|restaur|recuper|regener", re.I)
DICE = re.compile(r"(\d+)d(\d+)(?:\s*([+-])\s*(\d+))?")
BAD = re.compile(r"absorb|resist|protege|inmun|ignor|reduc|puerta|escudo|barrera de protecci|neutraliz|dispers", re.I)
def formula(body):
    for sent in re.split(r"(?<=[.;])\s+", body):
        if not KW.search(sent) or BAD.search(sent): continue
        for m in DICE.finditer(sent):
            tail = sent[m.end():m.end() + 40].lower()
            if re.match(r"\s*(dg|dados de golpe|asaltos|turnos|horas|minutos|d[ií]as|metros|criaturas)", tail): continue
            n, f, sg, k = m.groups()
            bonus = f"{sg}{k}" if sg else ""
            if re.search(r"por nivel|/nivel|por cada nivel", tail[:30]):
                cap = re.search(r"m[aá]ximo (?:de )?(\d+)\s*(?:d\d+|dados)", sent + " " + body, re.I)
                lv = f"min(@details.level, {cap.group(1)})" if cap else "@details.level"
                return f"({lv})d{f}{bonus}"
            if int(n) > 20: continue
            return f"{n}d{f}{bonus}"
    return ""
if __name__ == "__main__":
    import json, sys
    for fn in ("aventuras", "cronicas"):
        for r in json.load(open(f"data/spells_{fn}.json")):
            fo = formula(r["body"])
            if fo: print(fn[:1], r["name"], "→", fo)
