"""Compendios de Aventuras en la Marca Estelar a partir de tools/data/estelar_*.json (extraídos del PDF). Se invoca desde generate_packs.py."""
import json, os, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
J = lambda n: json.load(open(os.path.join(D, n), encoding="utf-8"))
RS = "estelar"
AB = ["fue", "des", "con", "int", "sab", "car"]

def build(add, add_actor, p, packs, actors):
    cls, eqp, pod, obj, bes = J("estelar_classes.json"), J("estelar_equipo.json"), J("estelar_poderes.json"), J("estelar_objetos.json"), J("estelar_bestiario_raw.json")

    # ---------------- Clases ----------------
    ARM = {  # clases que NO pueden usar cada grupo (texto de cada clase)
        "Ligeras": ["Psíquico", "Robot"], "Medias": ["Científico/Técnico", "Macarra Espacial", "Mutante", "Pirata Espacial", "Psíquico", "Robot"],
        "Pesadas": ["Cantante de Rock", "Científico/Técnico", "Explorador Estelar", "Macarra Espacial", "Mutante", "Piloto", "Pirata Espacial", "Psíquico", "Robot"],
        "Escudos": ["Cantante de Rock", "Científico/Técnico", "Explorador Estelar", "Piloto", "Pirata Espacial", "Psíquico", "Robot"],
        "Campos": ["Cantante de Rock", "Explorador Estelar", "Mutante", "Pirata Espacial"]}
    def clean(t):
        t = re.sub(r"^\d+\s+", "", t)
        out = []
        for s in re.split(r"(?<=[.!?])\s+", t):
            if len(re.findall(r"\d", s)) > max(6, len(s) * 0.06) or "Puntuación" in s: continue
            out.append(s)
        return " ".join(out)
    for name, c in cls.items():
        prog = []
        fixed_from = fixed = 0
        for r in c["progression"]:
            m = re.match(r"\+(\d+) PV", r["dg"])
            if m and not fixed: fixed_from, fixed = r["level"], int(m.group(1))
            slots = r["extra"] if name == "Médico" else []
            prog.append({"level": r["level"], "xp": r["xp"], "ba": r["ba"], "thac0": 0, "saves": r["saves"], "slots": slots, "cantrips": 0, "features": "", "sp": r["sp"], "extra": r["extra"]})
        txt = clean(c["text"])
        desc = p(txt) + p(f"<b>Requisitos:</b> {c['requisitos']}. <b>Característica principal:</b> {c['principal']}. <b>Dado de golpe:</b> 1d{c['dg']}. <b>Habilidades de clase:</b> {c['habilidades_txt']}. <b>Nivel máximo:</b> {c['maxLevel']}.")
        if name == "Médico": desc += p("La tabla de progresión indica los usos diarios de biogeles de potencia 1 a 4 (se llevan como «niveles» de la hoja de poderes).")
        if name == "Psíquico": desc += p("La tabla de progresión indica los poderes conocidos y los puntos de poder (cada poder cuesta tantos puntos como el nivel de poder con que se use).")
        if name == "Robot": desc += p("La tabla de progresión indica las capacidades de robot a elegir.")
        req = {k: c["req"].get(k, 0) for k in AB}
        add("estelar-clases", RS, "class", name, {"description": desc, "hitDie": c["dg"], "primaryAbility": next((x for x in c["primary"] if x in AB), ""), "requirements": req,
            "casting": "biogel" if name == "Médico" else "", "armorText": "", "weaponText": "", "alignmentText": "", "xpIncrement": 0, "maxLevel": c["maxLevel"],
            "hpFixedFrom": fixed_from, "hpFixed": fixed, "secondary": False, "features": [], "situational": [], "progression": prog, "skills": c["skills"]})

    def forbidden(group): return ", ".join(ARM[group])
    # ---------------- Armas ----------------
    THROWN = re.compile(r"arrojada|dardo|jabalina|lanza|granada|aceite|napalm", re.I)
    def weapon(n, w, ranged, kind):
        rng = " / ".join(w["range"]) if w.get("range") else ""
        props = [kind] + ([f"Munición: {w['ammo']}"] if w.get("ammo") and w["ammo"] != "-" else []) + ([f"Disparos: {w['shots']}"] if w.get("shots") and w["shots"] != "1" else [])
        add("estelar-armas", RS, "weapon", n, {"description": p(". ".join(props)), "quantity": 1, "weight": w["weight"], "ve": 0, "cost": w["cost"], "damage": w["damage"], "bonus": 0, "ranged": ranged,
            "thrown": ranged and bool(THROWN.search(n)), "range": rng, "equipped": True, "crit": "", "size": "", "damageType": "", "properties": ". ".join(props)})
    for key, kind, ranged in (("melee_simple", "Arma simple cuerpo a cuerpo", False), ("melee_marcial", "Arma marcial cuerpo a cuerpo", False),
                              ("distancia_ligera", "Arma a distancia ligera", True), ("distancia_pesada", "Arma a distancia pesada", True)):
        for w in eqp[key]: weapon(w["name"], w, ranged, kind)
    for m in eqp["municion"]:
        add("estelar-equipo", RS, "consumable", m["name"], {"description": p("Munición."), "quantity": 1, "weight": m["weight"], "ve": 0, "cost": m["cost"], "formula": "", "heals": False,
            "charges": {"enabled": False, "value": 0, "max": 0}})
    # ---------------- Armaduras ----------------
    for grp, lst in eqp["armaduras"].items():
        g = {"Armaduras Ligeras": "Ligeras", "Armaduras Medias": "Medias", "Armaduras Pesadas": "Pesadas", "Escudos": "Escudos", "Campos de Fuerza": "Campos"}[grp]
        for a in lst:
            ca = int(re.sub(r"[^\d]", "", a["ca"]) or 0)
            exo = a["name"].startswith("Exoesqueleto")
            forb = forbidden(g) + (", Aventurero/a Espacial" if exo else "")
            note = {"Campos": "Campo de fuerza (ver Equipo del manual).", "Escudos": "Escudo."}.get(g, f"Armadura {g.lower()}." + (" No se suma el bono de DES a la CA." if g == "Pesadas" else ""))
            add("estelar-armaduras", RS, "armor", a["name"], {"description": p(note), "quantity": 1, "weight": a["weight"], "ve": 0, "cost": a["cost"], "acBonus": ca, "maxDex": 0 if g == "Pesadas" else 99,
                "checkPenalty": 0, "equipped": False, "onlyFor": "", "forbidden": forb.strip(", "), "slot": "shield" if g == "Escudos" else "field" if g == "Campos" else "body"})
    # ---------------- Equipo ----------------
    for e in eqp["equipo"]:
        add("estelar-equipo", RS, "equipment", e["name"], {"description": p(e.get("notes") or e["name"]), "quantity": 1, "weight": e["weight"], "ve": 0, "cost": e["cost"], "equipped": False, "acBonus": 0, "saveBonus": 0})
    # ---------------- Objetos alienígenas ----------------
    def tidy(t):
        t = re.sub(r"OBJETOS ALIENÍGENAS.*?50\.000\s+110\s+", "", t or "", flags=re.S)
        return t.strip()
    for o in obj["armas"]:
        add("estelar-objetos-magicos", RS, "equipment", f"Arma: {o['name']}", {"description": p(tidy(o.get("text")) or "Cualidad especial de un arma alienígena (ver manual)."), "quantity": 1, "weight": 0, "ve": 0, "cost": o["price"], "equipped": False, "acBonus": 0, "saveBonus": 0})
    for o in obj["armaduras"]:
        n = int(re.search(r"\+(\d)", o["name"]).group(1)); shield = o["name"].startswith("Escudo")
        add("estelar-objetos-magicos", RS, "armor", o["name"], {"description": p(f"{'Escudo' if shield else 'Armadura'} alienígena con bonificador +{n} a la CA."), "quantity": 1, "weight": 0, "ve": 0, "cost": o["price"],
            "acBonus": n, "maxDex": 99, "checkPenalty": 0, "equipped": False, "onlyFor": "", "forbidden": "", "slot": "shield" if shield else "body"})
    for d in packs["estelar-objetos-magicos"]:   # armaduras y escudos alienígenas: icono de la carpeta de armaduras
        if d["type"] == "armor": d["img"] = d["img"].rsplit("/", 2)[0] + ("/armor/shield.svg" if d["name"].startswith("Escudo") else "/armor/chest-armor.svg")
    for grp in ("biogeles", "drogas"):
        for o in obj[grp]:
            add("estelar-objetos-magicos", RS, "consumable", o["name"], {"description": p(tidy(o.get("text")) or o["name"]), "quantity": 1, "weight": 0, "ve": 0, "cost": o["price"], "formula": "", "heals": False,
                "charges": {"enabled": False, "value": 0, "max": 0}})
    for grp in ("joyas", "objetos"):
        for o in obj[grp]:
            add("estelar-objetos-magicos", RS, "equipment", o["name"], {"description": p(tidy(o.get("text")) or o["name"]), "quantity": 1, "weight": 0, "ve": 0, "cost": o["price"], "equipped": False, "acBonus": 0, "saveBonus": 0})
    # ---------------- Poderes psiónicos y biogeles (conjuros) ----------------
    def fx(text):
        m = re.search(r"(\d+d\d+(?:\s*\+\s*\d+)?)", text); return m.group(1).replace(" ", "") if m else ""
    for b in pod["biogeles"]:
        add("estelar-conjuros", RS, "spell", b["name"], {"description": p(b["text"].replace("\n", "<br>")), "level": b.get("potencia") or 1, "school": "Biogel", "castingTime": "", "range": b.get("alcance", ""), "duration": b.get("duracion", ""),
            "save": "", "type": "divine", "classes": "Médico", "formula": "", "prepared": 0, "used": 0})
    for w in pod["poderes"]:
        add("estelar-conjuros", RS, "spell", w["name"], {"description": p(w["text"].replace("\n", "<br>")), "level": 0, "school": "Poder psiónico", "castingTime": "", "range": w.get("alcance", ""), "duration": w.get("duracion", ""),
            "save": "", "type": "psi", "classes": "Psíquico", "formula": "", "prepared": 0, "used": 0})
    # ---------------- Mutaciones y deformaciones (rasgos) ----------------
    for m in pod["mutaciones"]:
        src = m["kind"] or "Mutación"
        extra = " · ".join(x for x in (f"Alcance: {m['alcance']}" if m.get("alcance") else "", f"Duración: {m['duracion']}" if m.get("duracion") else "", f"Área: {m['area']}" if m.get("area") else "") if x)
        add("estelar-rasgos", RS, "feature", m["name"], {"description": p(m["text"].replace("\n", "<br>")) + (p(extra) if extra else ""), "source": src, "table": "", "level": 1, "uses": {"value": 0, "max": 0, "per": "", "auto": False}})
    # ---------------- Rasgos de clase y capacidades de robot ----------------
    import estelar_rasgos
    for cl, n, lv, t in estelar_rasgos.F:
        add("estelar-rasgos", RS, "feature", n, {"description": p(t), "source": f"Clase: {cl}", "table": "", "level": lv, "uses": {"value": 0, "max": 0, "per": "", "auto": False}}, seed=f"estelar-rasgos:{cl}:{n}")
    for n, t in estelar_rasgos.capacidades(os.path.join(D, "estelar_classes.json")):
        add("estelar-rasgos", RS, "feature", n, {"description": p(t), "source": "Capacidad de robot", "table": "", "level": 1, "uses": {"value": 0, "max": 0, "per": "", "auto": False}})
    # ---------------- Bestiario ----------------
    CODE = {"AE": "Aventurero/a Espacial", "E": "Explorador Estelar", "CT": "Científico/Técnico", "ME": "Marine Espacial", "PS": "Psíquico"}
    num = lambda s, d=0: int(re.search(r"\d+", re.sub(r"(?<=\d)[.,](?=\d{3})", "", s or "")).group()) if re.search(r"\d", s or "") else d
    def saves_for(salv):
        m = re.match(r"\s*([A-Z]{1,2})\s?(\d+)", salv or "")
        if not m or m.group(1) not in CODE: return [15] * 5, salv or ""
        c = cls[CODE[m.group(1)]]; lvl = int(m.group(2)); lvl = int(str(lvl)[0]) if lvl > 20 else lvl
        row = next((r for r in c["progression"] if r["level"] == lvl), c["progression"][-1])
        return row["saves"], f"{CODE[m.group(1)]} {lvl}"
    DICE = re.compile(r"\d+d\d+(?:\s*[+-]\s*\d+)?")
    def attacks(atq, dano, name):
        found = [(int(c) if c else 1, re.sub(r"\s+", " ", n).strip(), int(b)) for c, n, b in re.findall(r"(?:(\d+)\s+)?([A-Za-zÁÉÍÓÚáéíóúñÑ ]+?)\s*\+\s*(\d+)", atq or "")]
        dm = [d.replace(" ", "") for d in DICE.findall(dano or "")]
        out = []; pos = 0; units = sum(f[0] for f in found)
        for i, (cnt, an, bon) in enumerate(found):
            an = re.sub(r"^(y|o|un|una)\s+", "", an, flags=re.I).strip().capitalize()
            j = pos if len(dm) == units else i
            out.append((f"{an}" + (f" (×{cnt})" if cnt > 1 else ""), dm[min(j, len(dm) - 1)] if dm else "1d6", bon)); pos += cnt
        if not out:
            out = [("Ataque", dm[0] if dm else "1d6", 0)]
        return out
    for b in bes:
        n = b["name"].rstrip(":").replace("Tïndalos", "Tíndalos").strip()
        dg = b["dg"] or "1"; cnt = 0 if dg.strip().startswith("1/2") else num(dg.split("(")[0], 1); pv = re.search(r"\((\d+)(?:\s*PV)?\)", dg)
        hp = int(pv.group(1)) if pv else max(1, round(cnt * 4.5))
        sv, svt = saves_for(b.get("salv"))
        atks = attacks(b.get("atq"), b.get("dano"), n)
        special = []
        for lab, k in (("Daño", "dano"), ("Habilidades generales", "hab"), ("Habilidades de clase", "habc"), ("Arma de aliento", "aliento")):
            if b.get(k): special.append(f"<b>{lab}:</b> {b[k]}")
        txt = b.get("text") or (J("estelar_grupos.json").get(n) or {}).get("text")
        body = (" ".join(txt) if isinstance(txt, list) else (txt or "")).strip()
        spec = p("<br>".join(special)) + (p(body) if body else "")
        sysd = {"hd": {"count": cnt, "faces": 8, "bonus": 0}, "hp": {"value": hp, "max": hp}, "ac": {"value": num(b.get("ca"), 10), "alt": ""}, "ba": 0, "attackBonus": 0,
            "movement": num(re.split(r"[,(]", b.get("mov") or "")[0], 9), "movementText": b.get("mov") or "", "saves": dict(zip(["veneno", "aparatos", "radiacion", "aliento", "psionica"], sv)), "saveText": svt, "saveCat": "",
            "morale": min(12, num(b.get("moral"), 8)), "treasure": b.get("tesoro") or "", "alignment": "", "xp": num(b.get("px")), "count": "", "size": "", "intelligence": "", "kind": b.get("group") or ""}
        add_actor("estelar-bestiario", RS, n, sysd, [(a, d, f"Ataque {bn:+d}" if bn else "") for a, d, bn in atks], spec, n, f"Aventuras en la Marca Estelar, pág. {b.get('page', '')}".rstrip(", pág. ") if b.get("page") else "")
        # el bono de ataque de cada ataque va en el arma
        for it in actors["estelar-bestiario"][-1]["items"]:
            m = re.match(r"Ataque \+(\d+)", it["system"]["properties"])
            if m: it["system"]["bonus"] = int(m.group(1))
