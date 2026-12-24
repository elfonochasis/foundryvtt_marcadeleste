"""Compendios «Suplemento» de Aventuras en la Marca del Este.

Reúne en un único compendio por tipo (aventuras-suplemento-<tipo>) todo lo nuevo de los suplementos oficiales:
Tomo de magia (SP1), Manual de psiónica (PS1), Bestiario (BS1), La ciudad de Xorandor (XR1), Vestir el megadungeon,
y las reglas opcionales del Compendio de reglas que no figuran en el manual básico. Se omite lo que ya existe en los compendios base.
"""
import json, os, re, unicodedata

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
J = lambda n: json.load(open(os.path.join(D, n), encoding="utf-8"))
def norm(s): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
def clean(s): return re.sub(r"\s+", " ", (s or "").replace("­", "")).strip()

# ---------- armas, armaduras y equipo (Compendio de reglas pp. 51-53 y Xorandor) ----------
# nombre, coste (mo), daño, peso (kg), alcance (m), arrojadiza, a distancia
ARMAS = [("Alabarda sable", 10, "1d8", 3, "", 0, 0), ("Arpón", 6, "1d8", 2, "6", 1, 0), ("Asspiel", 15, "1d8", 3, "", 0, 0), ("Boleadora", 5, "1d4", 1, "10", 1, 0),
 ("Cestus", 5, "1d4", 1, "", 0, 0), ("Corcesca", 8, "1d8", 3, "", 0, 0), ("Cuchillo de brecha", 8, "1d8", 3, "", 0, 0), ("Dadao", 10, "3d4", 2, "", 0, 0),
 ("Espada khopesh", 10, "1d6", 1, "", 0, 0), ("Espontón", 8, "1d8", 3, "", 0, 0), ("Garfio", 3, "1d4", 1, "", 0, 0), ("Hacha de asta", 10, "1d8", 3, "", 0, 0),
 ("Hocino", 5, "1d8", 3, "", 0, 0), ("Kama", 5, "1d6", 1, "", 0, 0), ("Katana", 300, "2d4", 2, "", 0, 0), ("Kris", 50, "1d4", 0.5, "5", 1, 0),
 ("Kukri losong", 15, "1d4+2", 1, "3", 1, 0), ("Lanza de caballería", 15, "1d10", 3.5, "", 0, 0), ("Maquiahuitl", 15, "1d8", 2, "", 0, 0),
 ("Martillo de Kondor", 10, "1d8", 3, "", 0, 0), ("Naginata", 15, "1d8", 3, "", 0, 0), ("Nunchaku", 6, "1d6", 2, "", 0, 0), ("Partesana", 12, "1d8", 3, "", 0, 0),
 ("Pico de grajo", 10, "1d8", 2, "", 0, 0), ("Sai", 8, "1d6", 1.5, "5", 1, 0), ("Shuriken", 1, "1d4", 0.5, "20", 1, 0), ("Tetsubo", 4, "1d8", 3, "", 0, 0),
 ("Wakizashi", 50, "1d6", 1, "", 0, 0), ("Yari", 8, "1d8", 3, "", 0, 0),
 # equipo ninja (Compendio, p. 45-46)
 ("Hankyu", 0, "1d6", 5, "", 0, 1), ("Kawanaga", 0, "1d3", 3, "", 0, 0), ("Kumade", 0, "1d8", 8, "", 0, 0), ("Kusari-gama", 0, "1d6", 5, "", 0, 0),
 ("Nekode", 0, "1d3", 3, "", 0, 0), ("Ninja-to", 0, "1d6", 1, "", 0, 0)]
EXTRA_ARMA = {"Hankyu": "Arco corto similar al occidental. Equipo ninja: no se compra ni se vende. ", "Kawanaga": "Cuerda atada a un gancho, usada originalmente para trepar y convertida por los ninjas en un arma dolorosa. Equipo ninja. ",
 "Kumade": "Bastón de madera con un gancho en la punta, muy común en muelles y almacenes; sirve para trepar y para golpear. Equipo ninja. ", "Kusari-gama": "Pequeña hoz de combate con una cadena rematada en un peso. Equipo ninja. ",
 "Nekode": "Pequeños guanteletes con pinchos metálicos que facilitan la escalada y valen como arma cuerpo a cuerpo. Equipo ninja. ", "Ninja-to": "Espada pequeña de hoja recta y calidad menor, arma preferida de los ninjas; muchas ocultan en la empuñadura un compartimento para veneno, polvos o mapas. Equipo ninja. ",
 "Garfio": "Gancho de mano usado como arma. ", "Katana": "Daño 2d4 a una mano o 1d10 a dos manos. ", "Kris": "Daño 1d4 más veneno. ", "Espada khopesh": ""}
ALIAS_ARMA = {"Boleadora": "Boleadoras", "Cuchillo de brecha": "Cuchillo de brecha", "Espada khopesh": "Khopesh", "Kukri losong": "Kukri Losong", "Hacha de asta": "Hacha de asta"}
# descripciones del texto del manual (pp. 51-53); el nombre del arma encabeza cada párrafo
def _desc_armas(base):
    import fitz
    d = fitz.open(os.path.join(base, "compendium-de-reglas.pdf")); txt = " ".join(d[i].get_text() for i in (50, 51, 52, 53))
    txt = clean(txt); keys = [(ALIAS_ARMA.get(n, n), n) for n, *_ in ARMAS]
    keys += [(x, x) for x in ("Alabarda", "Ballesta de repetición", "Cerbatana", "Hocino", "Pica ligera", "Red", "Armas Orientales")]
    pos = []
    for k, _ in keys:
        m = re.search(r"(?<![\w])" + re.escape(k) + r"[^:.]{0,25}:\s", txt, re.I)
        if m: pos.append((m.start(), m.end(), k))
    pos.sort(); out = {}
    for i, (s, e, k) in enumerate(pos):
        t = txt[e:(pos[i + 1][0] if i + 1 < len(pos) else len(txt))].strip()
        t = re.sub(r"\s*Armas Orientales.*$", "", t)
        if len(t) > 520:
            t = t[:520]; t = t[:t.rfind(".") + 1] or t
        out[k] = t
    return out

ARMADURAS = [("Shinobi shōzoku", 7, 4, "Traje habitual de los ninjas: su color facilita el camuflaje, protege la identidad de quien lo viste y el grosor de la tela ofrece una mínima protección. Equipo ninja."),
 ("Kusari katabira", 5, 15, "Camisa de cota de malla fácil de ocultar bajo las ropas, ideal para actuar disfrazado. No se puede combinar con el shinobi shōzoku. Equipo ninja.")]
EQUIPO_NINJA = [("Metsubishi", "Pequeño artilugio de madera para lanzar polvo o pimienta al rostro de un enemigo. Si la tirada de ataque tiene éxito, la víctima debe superar una salvación contra veneno o quedará aturdida e incapaz de actuar 1d4 asaltos. Equipo ninja.", 3),
 ("Tetsu-bishi", "Bolas con pinchos metálicos (un puñado cubre 5 metros cuadrados). Quien cruce la zona avanza a un tercio de su velocidad o debe superar una salvación contra parálisis o sufrir 1d6 puntos de daño. Equipo ninja.", 2)]

def build(g):
    add, add_actor, p, packs, actors, tables = g["add"], g["add_actor"], g["p"], g["packs"], g["actors"], g["tables"]
    A, _tbl, req, REQ0, prog0 = g["A"], g["_tbl"], g["req"], g["REQ0"], g["prog0"]
    spell, eq, cons, wpn, arm, fmt = g["spell"], g["eq"], g["cons"], g["wpn"], g["arm"], g["fmt"]
    base = g.get("UPLOADS", "/mnt/user-data/uploads")
    S = "aventuras-suplemento-"
    seen = {}
    def have(kind, name):
        if kind not in seen:
            seen[kind] = {norm(re.sub(r"\(.*?\)", "", d["name"])) for k in packs if k.startswith("aventuras-" + kind) and not k.startswith(S) for d in packs[k]} | \
                         {norm(re.sub(r"\(.*?\)", "", d["name"])) for k in actors if k.startswith("aventuras-" + kind) and not k.startswith(S) for d in actors[k]}
        return norm(re.sub(r"\(.*?\)", "", name)) in seen[kind]
    SRC = {"ps1": "Manual de psiónica (PS1)", "tomo": "Tomo de magia (SP1)", "xor": "La ciudad de Xorandor (XR1)", "comp": "Compendio de reglas", "bs1": "Bestiario (BS1)", "crit": "Criaturas de la Marca (suplemento no oficial, trad. Sc8rpi8n)", "ps1": "Manual de psiónica (PS1)"}
    def fuente(k): return f"<p><em>Fuente: {SRC[k]}.</em></p>"
    counts = {}

    # ===== CONJUROS =====
    sp = J("suplemento_conjuros.json"); xo = J("suplemento_xorandor.json")
    FIX = {0: ("Mirada secreta de Verena", None, ""), 1: (None, "Área de 5 m; distancia máxima de lanzamiento 15 m", "lanzamiento de 15 metros "),
           7: ("Mirada secreta de Verena en grupo", "Todos los usuarios de infravisión en un radio de 3 metros alrededor del conjurador", "dedor del conjurador en un radio de 3 metros "),
           22: (None, "20 metros; globo de 7 metros de diámetro desde el lugar de impacto", "el lugar de impacto "),
           26: (None, "Toque; el enlace dura hasta que uno de los dos afectados lo rechace", "uno de los dos afectados lo rechace ")}
    xs = []
    for i, s in enumerate(xo["spells"]):
        s = dict(s)
        if i in FIX:
            nm, rg, cut = FIX[i]
            if nm: s["name"] = nm
            if rg: s["range"] = rg
            if cut and s["body"].startswith(cut): s["body"] = s["body"][len(cut):]
        xs.append(s)
    NEW_COMP = {"Acechador invisible", "Convocar elemental", "Éxtasis Temporal", "Redención"}
    recs = [(r, "tomo") for r in sp["tomo"]] + [(r, "xor") for r in xs] + [(r, "comp") for r in sp["compendium"] if r["name"] in NEW_COMP]
    CL = {"mago": "Mago, Elfo", "clerigo": "Clérigo", "druida": "Druida", "ilusionista": "Ilusionista"}
    merged = {}
    for r, src in recs:
        nm = g["title"](clean(r["name"]))
        typ = "arcane" if r["cls"] in ("mago", "ilusionista") else "divine"
        if have("conjuros", nm): continue
        m = merged.setdefault((norm(nm), r["level"], typ), {"name": nm, "r": r, "src": src, "cl": []})
        if CL[r["cls"]] not in m["cl"]: m["cl"].append(CL[r["cls"]])
    from collections import Counter
    cnt = Counter(k[0] for k in merged)
    for (k, lvl, typ), m in sorted(merged.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        r = m["r"]; classes = ", ".join(m["cl"]); shown = f"{m['name']} ({classes})" if cnt[k] > 1 else m["name"]
        body = clean(r["body"])
        add(S + "conjuros", A, "spell", shown, {"description": p(body) + fuente(m["src"]), "level": lvl, "school": "", "castingTime": "", "range": g["sentence"](clean(r["range"])),
            "duration": g["sentence"](clean(r["duration"])), "save": "TS contra conjuros (ver texto)" if re.search(r"tirada de salvaci[oó]n", body, re.I) else "", "type": typ, "classes": classes,
            "formula": g["spell_formula"](body), "prepared": 0, "used": 0}, seed=f"{S}conjuros:{m['name']}:{lvl}:{typ}")

    # ===== OBJETOS MÁGICOS =====
    def objeto(name, text, cost, src, kind="eq"):
        if have("objetos-magicos", name): return
        d = p(clean(text)) + fuente(src)
        if kind == "cons": cons(S + "objetos-magicos", A, name, clean(text) + " (" + SRC[src] + ")", cost=cost)
        else: eq(S + "objetos-magicos", A, name, clean(text) + " (" + SRC[src] + ")", cost=cost)
    for it in xo["items"]:
        c = int(re.sub(r"\D", "", it["value"]) or 0)
        objeto(it["name"], it["text"], c, "xor", "cons" if it["name"].startswith("Poción") else "eq")
    for it in J("suplemento_objetos_tomo.json"):
        objeto(it["name"], it["text"], 0, "tomo", "cons" if re.match(r"(Poción|Aceite|Ungüento|Corpúsculos)", it["name"]) else "eq")

    # ===== ARMAS / ARMADURAS / EQUIPO =====
    desc = _desc_armas(base)
    for n, c, dmg, w, rg, thr, rngd in ARMAS:
        if have("armas", n): continue
        t = EXTRA_ARMA.get(n, "") + desc.get(ALIAS_ARMA.get(n, n), "")
        add(S + "armas", A, "weapon", n, {"description": p(t or n) + fuente("comp"), "quantity": 1, "weight": w, "ve": 0, "cost": c, "damage": dmg, "bonus": 0, "ranged": bool(rngd), "thrown": bool(thr),
            "range": rg, "equipped": True, "crit": "", "size": "", "damageType": "", "properties": "Arma arrojadiza" if thr else "A distancia" if rngd else "Cuerpo a cuerpo"})
    for n, ca, w, d in ARMADURAS:
        arm(S + "armaduras", A, n, 0, 9 - ca, w, 0, f"CA {ca} [{19 - ca}]. {d}")
    for t in xo["tienda"]:
        txt = clean(t["text"]); n = g["sentence"](t["name"])
        if t["sect"] == "Armaduras" and not have("armaduras", n):
            ca = re.search(r"CA\s*(\d+)", txt)
            if n.startswith("Barda"): arm(S + "armaduras", A, n, 0, 0, 30, 0, g["sentence"](txt))
            elif n.startswith("Capa"): eq(S + "armaduras", A, n, g["sentence"](txt), cost=1000, w=1)
            else: add(S + "armaduras", A, "armor", n, {"description": p(g["sentence"](txt)) + fuente("xor"), "quantity": 1, "weight": 0, "ve": 0, "cost": 0, "acBonus": 0, "maxDex": 99, "checkPenalty": 0, "equipped": False, "onlyFor": "", "forbidden": "", "slot": "body"})
        elif t["sect"] != "Armaduras" and not have("equipo", n) and not have("armas", n):
            cs = t.get("coste", "")
            c = 0
            try: c = g["oro"](cs) if re.match(r"[\d.]+\s*m[opc]", cs) else 0
            except Exception: c = 0
            full = g["sentence"](txt) + (f" Coste: {cs}." if cs and not c else "") + (f" Daño: {t['daño']}." if t.get("daño") else "")
            eq(S + "equipo", A, n, full, cost=c)
    for n, d, w in EQUIPO_NINJA: eq(S + "equipo", A, n, d, w=w)

    # ===== TABLAS (Vestir el megadungeon) =====
    for t in J("suplemento_tablas.json")["vestir"]:
        _tbl(S + "tablas", "aventuras", clean(t["name"]), t["formula"], clean(t["desc"]) + " (Vestir el megadungeon)", [(a, b, clean(x)) for a, b, x in t["rows"]])
    bestiario(g, S, have, SRC, fuente)
    clases(g, S)
    extra(g, S, have, SRC, fuente)
    maestria(g, S, fuente)


# ---------- BESTIARIO ----------
def _int(s, d=None):
    m = re.search(r"-?\d+", (s or "").replace(".", "")); return int(m.group()) if m else d
def _num(s):
    m = re.search(r"\d[\d.]*", s or ""); return int(m.group().replace(".", "")) if m else 0
def parse_dg(t, default=1):
    t = clean(t); hp = re.search(r"\((\d+)\s*pg\)", t); hp = int(hp.group(1)) if hp else None
    m = re.match(r"\s*(\d*)\s*d\s*(\d+)", t)
    if m: cnt, faces, bon = int(m.group(1) or 0), int(m.group(2)), 0
    else:
        m = re.match(r"\s*(\d+)\s*([+-]\s*\d+)?", t); cnt = int(m.group(1)) if m else 0; faces = 8
        bon = int(m.group(2).replace(" ", "")) if m and m.group(2) else 0
    if not cnt: cnt = max(1, round(hp / 4.5)) if hp else default
    return cnt, faces, bon, hp if hp else max(1, round(cnt * (faces + 1) / 2 + bon))
def attacks(atq, dano):
    out = []
    for i, part in enumerate([x.strip() for x in re.split(r"\s*/\s*|;", clean(dano)) if x.strip()]):
        d = re.search(r"\d*d\d+(?:\s*[+-]\s*\d+)?", part)
        if not d: continue
        nm = clean(re.sub(r"\d*d\d+(?:\s*[+-]\s*\d+)?|[()]|cada uno|\bde\b\s*$", "", part)).strip(" :,-") or f"Ataque {i + 1}"
        out.append((g_title(nm), d.group().replace(" ", ""), ""))
    return out or [("Ataque", "1d6", clean(atq))]
def g_title(s): return s[:1].upper() + s[1:]

def bestiario(g, S, have, SRC, fuente):
    add_actor, p = g["add_actor"], g["p"]; A = g["A"]; CLS = g["CLS_A"]["Guerrero"]["ba"]
    NOTE = "<p><em>CA descendente; la ascendente equivalente es 19 − CA.</em></p>"
    JUNK = {"Negro", "Pardo", "Polar", "Cavernas", "Balor  mayor (opcional)", "Gigantes de las Colinas", "Gigantes de la Piedra", "Gigantes de la Escarcha", "Gigantes de Fuego", "Gigantes de las Nubes",
            "Gigantes de las Tormentas", "Elemental de Aire", "Elemental de Fuego", "Elemental de Agua", "Elemental de Tierra", "Lobos comunes", "Lobos gigantes", "Hombres-Lagarto", "Jabalí  Gigante"}
    recs = [(m, "bs1") for m in J("suplemento_bestiario.json")["BS1"]] + [(m, "xor") for m in J("suplemento_xorandor.json")["bestiary"]] + \
           [(m, "comp") for m in J("suplemento_compendium.json")["monsters"] if m["name"] not in JUNK] + \
           [(m, "crit") for m in J("suplemento_criaturas.json")["crit"]]
    done = set()
    for m, src in recs:
        name = g_title(clean(m["name"]))
        if have("bestiario", name) or norm(name) in done or name in ("Cerebro conservado",): continue
        done.add(norm(name))
        cnt, faces, bon, hp = parse_dg(m.get("dg", ""))
        ca = _int(m.get("ca"), 9); mv = _int(m.get("mov"), 9) or 9; tsl = _int(m.get("salv"), cnt) or cnt
        text = clean(m.get("text", "")); text = re.sub(r"(?<=\w)- (?=[a-záéíóúñ])", "", text)
        mc = re.search(r"\w- (?=[A-Z0-9])", text)
        if mc and name in ("Plagas y enjambres", "Basidiron", "Huargo"): text = text[:mc.start()].rstrip(" ,;") + "…"
        px = _num(m.get("px", "")) or 0
        if not px:
            mm = re.search(r"Valor PX:\s*([\d.]+)", text)
            if mm: px = int(mm.group(1).replace(".", "")); text = text.replace(mm.group(0), "").strip()
        pre = ""; al = clean(m.get("al", "")); tes = clean(m.get("tesoro", ""))
        mx = re.search(r"(?:Valor\s+)?P\.?\s?X\.?:\s*([\d.]+)", text, re.I)
        if mx:
            pre = text[:mx.start()].strip(); px = px or int(mx.group(1).replace(".", "")); text = text[mx.end():].strip()
            mq = re.search(r"nivel\s+(\d+)", pre)
            if mq and not m.get("salv"): tsl = int(mq.group(1))
            ma = re.search(r"Alineamiento:\s*([^\s.]+)", pre); al = al or (ma.group(1) if ma else "")
            mt = re.search(r"Valor del tesoro:\s*([\d.]+\s*(?:mo)?|[^A-Z]{1,15})", pre); tes = tes or (clean(mt.group(1)) if mt else "")
        if not px:
            mt2 = re.search(r"Dados de golpe:\s*(\d+)\s*=\s*([\d.]+)", text)
            if mt2: cnt = max(cnt, int(mt2.group(1))); px = int(mt2.group(2).replace(".", "")); hp = max(hp, round(cnt * 4.5))
        mr = re.search(r"Resistencia m[aá]gica:\s*(\d+%)", text)
        extra = f"{('<p><b>Datos del manual:</b> ' + pre + '</p>') if pre else ''}<p><b>Ficha:</b> CA {clean(m.get('ca',''))}; DG {clean(m.get('dg',''))}; MV {clean(m.get('mov',''))}; ATQ {clean(m.get('atq',''))} ({clean(m.get('dano',''))}); TS {clean(m.get('salv',''))}; ML {clean(m.get('moral',''))}.</p>"
        sv = dict(zip(g["SK"], g["gsave"](min(tsl, 20))))
        add_actor(S + "bestiario", A, name, {"hd": {"count": cnt, "faces": faces, "bonus": bon}, "hp": {"value": hp, "max": hp}, "ac": {"value": ca, "alt": f"{19 - ca}"}, "ba": CLS[min(max(cnt, 1), 20) - 1],
            "attackBonus": 0, "movement": mv, "movementText": clean(m.get("mov", "")) or "—", "saves": sv, "saveText": f"G{tsl}", "saveCat": "F", "morale": min(_int(m.get("moral"), 8) or 8, 12),
            "treasure": tes, "alignment": al, "xp": px, "count": "", "size": "", "intelligence": "", "kind": ""},
            attacks(m.get("atq", ""), m.get("dano", "")), p(text), name, NOTE + extra + fuente(src))

# ---------- CLASES ----------
def clases(g, S):
    add, p, A, req, REQ0, prog0, fmt = g["add"], g["p"], g["A"], g["req"], g["REQ0"], g["prog0"], g["fmt"]
    base = {d["name"]: d for d in g["packs"]["aventuras-clases"]}
    def prog(src, xp=None, ba=None, maxl=20):
        pr = json.loads(json.dumps(base[src]["system"]["progression"]))
        for r in pr:
            r["slots"] = [] if not r["slots"] else r["slots"]
            if r["level"] > maxl: r.update({"xp": 0, "ba": 0, "thac0": 0, "saves": [], "slots": []}); continue
            if xp: r["xp"] = xp[r["level"] - 1] if r["level"] <= len(xp) else r["xp"]
        return pr
    def put(name, hd, prim, rq, text, armor, weapon, align, pr, maxl, fixed_from=0, fixed=0, casting="", xpi=0):
        add(S + "clases", A, "class", name, {"description": text, "hitDie": hd, "primaryAbility": prim, "requirements": rq, "casting": casting, "armorText": armor, "weaponText": weapon, "alignmentText": align,
            "xpIncrement": xpi, "maxLevel": maxl, "hpFixedFrom": fixed_from, "hpFixed": fixed, "progression": pr, "secondary": False, "acTable": any("ac" in r for r in pr)})
    fuente = lambda s: f"<p><em>Fuente: {s}.</em></p>"
    # Samurái: tablas de PX, ataque y salvaciones del paladín (Compendio, p. 37)
    # Kenku (K1 «En compañía de cuervos», pp. 3-4)
    xp = [0, 2000, 4000, 8000, 16000, 30000, 60000, 120000, 200000, 300000, 420000, 540000, 660000, 800000, 950000, 1100000, 1200000, 1300000, 1400000, 1500000]
    pr = prog("Ladrón", xp)
    TSK = [(1, 3, [12, 13, 14, 10, 15]), (4, 6, [11, 11, 12, 8, 13]), (7, 9, [8, 9, 11, 6, 11]), (10, 12, [7, 7, 8, 5, 9]), (13, 15, [5, 5, 7, 4, 7]), (16, 18, [4, 4, 6, 3, 5]), (19, 20, [3, 3, 5, 2, 4])]
    for r in pr:
        l = r["level"]; r["ba"] = 0 if l < 5 else 2 if l < 9 else 4 if l < 13 else 6 if l < 17 else 8; r["thac0"] = 19 - r["ba"]
        r["saves"] = next(x[2] for x in TSK if x[0] <= l <= x[1]); r["slots"] = []
    put("Kenku", 6, "des", req(des=13, sab=10),
        "<p><b>Requisitos:</b> DES 13 y SAB 10. <b>Características principales:</b> DES y SAB. <b>Dado de golpe:</b> 1d6 hasta el nivel 9; después +2 PG por nivel (sin bonificador de CON). <b>Nivel máximo:</b> ninguno. <b>Movimiento:</b> como un humano. <b>Alineamiento:</b> neutral o caótico.</p>"
        "<p>Córvido mitad hombre mitad cuervo que ansía explorar otros territorios. Habla común y córvido (con este puede transmitir mensajes a cuervos y otras aves de la familia, y dar órdenes a las domesticadas). No sufre las limitaciones a las armas grandes de enanos y medianos, pero prefiere armas de una mano, arcos cortos, hondas y ballestas ligeras.</p>"
        "<p><b>Sigilo racial:</b> moverse en silencio y esconderse en las sombras con 1-4 en 1d6 si solo lleva armadura de cuero o cuero tachonado; con cualquier otra, 1-2 en 1d6. <b>Imitación de sonidos:</b> reproduce cualquier sonido o frase que haya oído (aunque no entienda el idioma); si hay duda, quien lo oye tiene una salvación contra conjuros para detectar el engaño.</p>" + fuente("K1 En compañía de cuervos, pp. 3-4"),
        "Cuero y cuero tachonado (otras reducen su sigilo)", "Armas de una mano, arcos cortos, hondas y ballestas ligeras", "Neutral o caótico", pr, 0, 10, 2)
    put("Samurái", 8, "fue", req(fue=12, sab=12, car=12),
        "<p><b>Requisitos:</b> FUE 12, SAB 12, CAR 12. <b>Dado de golpe:</b> 1d8 (opcional 1d10). Guerrero de Endo sujeto al «Camino del Guerrero»: dona el 20 % de sus ganancias a su señor y es siempre legal. Usa la tabla de progresión, de ataque y de salvaciones del paladín; si deshonra a su señor pasa a ser un guerrero normal.</p>"
        "<p><b>Combate:</b> lucha con dos armas sin restricciones; ataque adicional a nivel 10 y tercer ataque a nivel 15. A nivel 10 atrae 1d6 seguidores de nivel 1-2.</p>"
        "<p><b>Arquería:</b> +1 al ataque con arco (+2 con arco corto desde una montura). <b>Montura:</b> +2 al ataque en combate a caballo.</p>"
        "<p><b>Daisho:</b> su katana y su wakizashi ganan bonificador al ataque y al daño: +1 (nivel 3), +2 (6), +3 (9), +4 (12), +5 (15), +6 (20).</p>" + fuente("Compendio de reglas, p. 37"),
        "Cualquiera", "Cualquiera (su daisho tradicional: katana y wakizashi)", "Legal", prog("Paladín"), 20, base["Paladín"]["system"]["hpFixedFrom"], base["Paladín"]["system"]["hpFixed"])
    # Ninja: ataque del guerrero, salvaciones del ladrón
    pr = prog("Ladrón")
    for r, rg in zip(pr, prog("Guerrero")): r["ba"], r["thac0"] = rg["ba"], rg["thac0"]
    put("Ninja", 4, "des", req(des=14, int=15, car=14),
        "<p><b>Requisitos:</b> DES 14, INT 15, CAR 14. <b>Dado de golpe:</b> 1d4 (opcional 1d6). Agente de los clanes de Endo. Ataca como el guerrero y salva como el ladrón. Solo puede usar sus habilidades especiales y poderes de Chi si lleva equipo ninja.</p>"
        "<p><b>Asesinar:</b> sorprendiendo a una víctima (moverse en silencio y esconderse) obtiene +4 al ataque y daño ×2. <b>Caer:</b> cada nivel resta 2 metros a la caída. <b>Escapar:</b> tirada de DES para librarse de ataduras. <b>Maestro del disfraz:</b> 95 % base de éxito al disfrazarse.</p>"
        "<p><b>Habilidades de ladrón:</b> abrir cerraduras 25 %→85 %, desactivar trampas 20 %→80 %, moverse en silencio 15 %→90 %, escalar muros 85 %→96 %, esconderse en las sombras 11 %→89 %, escuchar ruidos 1-2→1-5 en 1d6 (niveles 1 a 12).</p>"
        "<p><em>El manual no imprime una tabla de PX propia del ninja: aquí se usa la del ladrón. El Nukenin (ninja fugitivo) gana solo la mitad de los PX.</em></p>" + fuente("Compendio de reglas, pp. 44-46"),
        "Cualquiera (sin equipo ninja pierde sus poderes)", "Cualquiera", "", pr, 20, base["Ladrón"]["system"]["hpFixedFrom"], base["Ladrón"]["system"]["hpFixed"])
    # Místico (monje)
    xp = [0, 2000, 4000, 8000, 17500, 35000, 70000, 140000, 280000, 400000, 550000, 700000, 850000, 1000000, 1150000, 1300000]
    pr = prog("Guerrero", xp, maxl=16)
    MONJE = [(9, 36, 1, "1d4", ""), (8, 39, 1, "1d4+1", "Alerta"), (7, 42, 1, "1d6", ""), (6, 46, 1, "1d6+1", "Sanación"), (5, 49, 2, "1d8", ""), (4, 52, 2, "1d8+1", "Hablar animales"), (3, 56, 2, "1d10", ""),
             (2, 59, 2, "1d12", "Resistencia"), (1, 62, 3, "2d8", ""), (0, 66, 3, "2d10", "Don de lenguas"), (-1, 69, 3, "2d12", ""), (-2, 72, 3, "3d8+1", "Barrera mental"), (-3, 76, 4, "4d6+2", ""),
             (-4, 79, 4, "5d6", "Parpadeo"), (-5, 82, 4, "4d8", ""), (-6, 90, 4, "3d12", "Toque místico")]
    for r in pr:
        if r["level"] <= 16: r["ac"] = MONJE[r["level"] - 1][0]   # tabla de habilidades adicionales del místico (Compendio p. 21)
    TABLA_MONJE = "<p><b>Tabla de habilidades adicionales del místico</b></p><table><tr><th>Nivel</th><th>CA</th><th>Movimiento</th><th>Ataques</th><th>Daño</th><th>Habilidad</th></tr>" + "".join(f"<tr><td>{i + 1}</td><td>{a}</td><td>{m} m</td><td>{n}</td><td>{d}</td><td>{h}</td></tr>" for i, (a, m, n, d, h) in enumerate(MONJE)) + "</table>"
    put("Místico (monje)", 6, "fue", req(des=13, sab=13),
        "<p><b>Requisitos:</b> DES 13, SAB 13. <b>Dado de golpe:</b> 1d6. <b>Nivel máximo:</b> 16. Monje legal; ataca como el guerrero, no usa armadura, escudos ni objetos mágicos defensivos. Sus CA, movimiento, ataques y daño dependen del nivel: nivel 1: CA 9, mov 36, 1 ataque 1d4; nivel 5: CA 5, 2 ataques 1d8; nivel 9: CA 1, 3 ataques 2d8.</p>"
        "<p><b>Habilidades de ladrón:</b> detectar trampas, moverse en silencio, escalar y esconderse en las sombras como un ladrón de su nivel. <b>Alerta:</b> solo es sorprendido con 1 en 1d6. <b>Sanación:</b> cura 1 PG por nivel una vez al día. <b>Barrera mental:</b> inmune a sueño, adivinación, detección de alineamiento, encantamientos, retener y ralentizar. <b>Resistencia:</b> mitad de daño de conjuros y aliento si falla la salvación, ninguno si la supera. <b>Parpadeo:</b> invisible 1 asalto por nivel. <b>Don de lenguas.</b> <b>Toque místico:</b> una vez al día, sin salvación (hechizar persona o monstruo, inmovilizar persona, palabra poderosa, matar o sanar).</p>"
        "<p><b>Ataque marcial:</b> sus golpes cuentan como arma de plata (nivel 2), +1 (5), +2 (8), +3 (11), +4 (14) y +5 (16). Todo tesoro debe donarse a su congregación.</p>"
        "<p><em>El manual no detalla las salvaciones del místico: aquí se usan las del guerrero.</em></p>" + TABLA_MONJE + fuente("Compendio de reglas, pp. 20-22"),
        "Ninguna", "Cualquiera salvo armas pesadas; prefiere bastón largo", "Legal", pr, 16, 10, 2)
    # Místico psiónico (PS1)
    xp = [0, 2200, 4400, 8800, 16600, 33000, 66000, 125000, 250000, 500000, 750000, 1000000, 1250000, 1500000, 1750000, 2000000, 2250000, 2500000, 2750000, 3000000]
    ba = [0, 0, 0, 0, 2, 2, 2, 2, 5, 5, 5, 5, 7, 7, 7, 7, 9, 9, 9, 10]
    SV = [[10, 14, 11, 15, 15], [8, 12, 9, 13, 12], [6, 10, 7, 11, 9], [4, 8, 5, 9, 7], [2, 6, 3, 7, 5]]
    pr = prog0()
    for r in pr:
        l = r["level"]; r["xp"] = xp[l - 1]; r["ba"] = ba[l - 1]; r["thac0"] = 19 - ba[l - 1]; r["saves"] = SV[(l - 1) // 4]
    pfp = [5 * l for l in range(1, 21)]
    put("Místico psiónico", 6, "int", req(int=13, sab=13),
        "<p><b>Dado de golpe:</b> 1d6 (a partir del nivel 10, +1 PG por nivel; sin bonificador de CON). Usa poderes psiónicos con una reserva de <b>puntos de fuerza psiónica (PFP)</b>: 5 por nivel (5 a nivel 1 hasta 100 a nivel 20), que se recuperan con ocho horas de descanso o meditación. Solo armaduras de cuero o más ligeras, sin escudos; armas sencillas.</p>"
        "<p><b>Disciplinas:</b> psicometabólica, presciencia, psicokinética, telepatía, psicoteleportación, metapsiónica y deífica. Con cada nivel elige nuevas maestrías y competencias (coste de 3 PFP y 1 PFP; en metapsiónica 5 y 2). Tiene 1 disciplina a nivel 1, 2 a nivel 3, 3 a nivel 6, 4 a nivel 9 y hasta 6 a nivel 15 (más modos de ataque y de defensa del combate psiónico).</p>"
        + fuente("Manual de psiónica (PS1)"), "Cuero o más ligera, sin escudos", "Armas sencillas", "", pr, 20, 10, 1)
    # Dracónido y Tiefling (BS1)
    sv = [[8, 9, 10, 13, 12], [6, 7, 8, 10, 10], [4, 5, 6, 7, 8]]
    pr = prog("Guerrero")
    for r, rg, re_ in zip(pr, prog("Mago"), prog("Enano")): r["xp"] = rg["xp"] if r["level"] <= 12 else 0; r["saves"] = re_["saves"]   # salvaciones del enano   # «tabla de progresión de los magos»
    CONJ_DRAC = [[1], [2], [2, 1], [2, 2], [2, 2, 1], [2, 2, 2], [2, 2, 2, 1], [2, 2, 2, 2], [2, 2, 2, 2, 1], [2, 2, 2, 2, 2], [2, 2, 2, 2, 2], [2, 2, 2, 2, 2]]
    TABLA_CONJ = "<p><b>Conjuros de mago (muy excepcional, máximo dos por nivel, de nivel 1 a 5)</b></p><table><tr><th>Nivel</th><th>1</th><th>2</th><th>3</th><th>4</th><th>5</th></tr>" + "".join(f"<tr><td>{i + 1}</td>" + "".join(f"<td>{c[k] if k < len(c) else ''}</td>" for k in range(5)) + "</tr>" for i, c in enumerate(CONJ_DRAC)) + "</table>"
    put("Dracónido", 8, "fue", req(fue=14, car=12),
        "<p><b>Requisitos:</b> FUE 14, CAR 12. <b>Dado de golpe:</b> 1d8. <b>Nivel máximo:</b> 12. Clase de personaje reptiliana: usa las salvaciones del enano, la tabla de ataque del guerrero y la de progresión del mago. Armas y armaduras hechas a medida.</p>"
        "<p><b>Combate contra dragones:</b> +1 al ataque, +2 a nivel 7 y +3 a nivel 12; habla la lengua de los dragones. <b>Arma de aliento</b> (de un solo tipo, elegido al crear al personaje): 1d6 de daño una vez al día; 2d6 a nivel 4 y 3d6 a nivel 8; 2 usos a nivel 2, 3 a nivel 6 y 4 a nivel 12; área mitad que la de un dragón y completa a nivel 10; salvación contra conjuros para mitad de daño; inmune a su propio aliento. Excepcionalmente pueden lanzar hasta dos conjuros de mago por nivel de conjuro (1-5).</p>"
        "<p><em>Usa la tabla de PX del mago (hasta nivel 12).</em></p>" + TABLA_CONJ + fuente("Bestiario (BS1), pp. 13-14"),
        "Cualquiera, a medida", "Cualquiera, a medida", "", pr, 12, 0, 0)
    pr = prog("Ladrón")
    for r, rg in zip(pr, prog("Mago")): r["saves"] = rg["saves"]
    put("Tiefling", 4, "des", req(des=12, int=14),
        "<p><b>Requisitos:</b> DES 12, INT 14. <b>Dado de golpe:</b> 1d4. <b>Nivel máximo:</b> 10. Híbrido de ser infernal y humano. Ataca como el ladrón y salva como el mago. No usa armaduras ni escudos; cualquier arma.</p>"
        "<p>Infravisión 20 m; +4 a las salvaciones contra fuego, frío y electricidad; abisal como idioma adicional. Usa las habilidades de ladrón a un nivel inferior (mínimo 1). Lanza conjuros como un mago y conoce automáticamente un hechizo por nivel de personaje; no puede aprender otros.</p>"
        "<p><em>El suplemento no imprime tabla de PX del tiefling: se usa la del ladrón.</em></p>" + fuente("Bestiario (BS1), p. 28"),
        "Ninguna", "Cualquiera", "", pr, 10, 0, 0, casting="arcane")


# ---------- RASGOS, PODERES PSIÓNICOS, ARTEFACTOS, MISCELÁNEA, PERSONAJES ----------
FEATS = {
 "Kenku": [("Sigilo racial", "Moverse en silencio y esconderse en las sombras con 1-4 en 1d6 si solo lleva armadura de cuero o cuero tachonado; con otra armadura, 1-2 en 1d6.", 1), ("Imitación de sonidos", "Reproduce cualquier sonido o frase que haya oído, aunque no conozca el idioma. Si hay duda, quien lo oye tiene una salvación contra conjuros: con éxito identifica el sonido como falso.", 1), ("Idioma córvido", "Habla común y córvido; con este puede transmitir mensajes a cuervos y aves de la misma familia y dar órdenes a las domesticadas.", 1)],
 "Samurái": [("Arquería", "+1 a las tiradas de ataque con arco; +2 con arco corto desde una montura.", 1), ("Daisho", "Katana y wakizashi del samurái ganan bonificador al ataque y al daño: +1 (nivel 3), +2 (6), +3 (9), +4 (12), +5 (15), +6 (20). Opcionalmente despiertan otros poderes por sus gestas (llamas, luz, detectar alineamiento o trampas, ego del arma).", 3),
             ("Montura", "+2 al ataque siempre que combate a caballo.", 1), ("Dos armas", "Puede luchar con dos armas sin restricciones. Ataque adicional a nivel 10 y tercer ataque a nivel 15.", 1), ("Seguidores", "A nivel 10 atrae 1d6 seguidores: soldados de nivel 1 o 2 (50 % de cada).", 10),
             ("Camino del Guerrero", "Código de honor: dona el 20 % de sus ganancias a su señor y es siempre legal. Si lo quebranta pierde su condición y pasa a ser un guerrero normal.", 1)],
 "Ninja": [("Contener la respiración", "Poder de Chi (nivel 1): contiene la respiración tantos asaltos como su nivel, una vez al día. Solo con equipo ninja.", 1), ("Caminar sobre el agua", "Poder de Chi (nivel 5): camina sobre el agua a 10 metros por asalto durante tantos asaltos como su nivel; la concentración se rompe si es herido o distraído.", 5), ("Asesinar", "Si sorprende a la víctima (moverse en silencio y esconderse en las sombras): +4 al ataque y daño ×2.", 1), ("Caer", "Cada nivel resta 2 metros a la altura de la caída.", 1), ("Escapar", "Tirada de habilidad por Destreza para librarse de ataduras o cadenas.", 1),
           ("Maestro del disfraz", "95 % base de éxito al disfrazarse, −5 % si finge ser de otra raza o sexo; ajuste por INT + SAB de la víctima (+1 % por punto bajo 20, −1 % por punto sobre 24).", 1),
           ("Equipo ninja", "Solo con armaduras y armas ninja puede emplear sus habilidades especiales y poderes de Chi. Ese equipo no se compra ni se vende.", 1), ("Atravesar paredes", "A nivel 12 puede atravesar 30 cm de pared por nivel con máxima concentración; si falla queda aturdido 1d4 asaltos. Solo si no usó otro poder de Chi ese día.", 12)],
 "Místico (monje)": [("Ataques adicionales", "Número de ataques por asalto según el nivel: 1 (niveles 1-4), 2 (5-8), 3 (9-12) y 4 (13-16).", 5), ("Alerta", "Solo es sorprendido con un 1 en 1d6.", 2), ("Hablar animales", "Habilidad adicional del místico a nivel 6 (tabla de habilidades adicionales).", 6), ("Ataque marcial místico", "Sus golpes cuentan como arma de plata (nivel 2), +1 (5), +2 (8), +3 (11), +4 (14) y +5 (16).", 2), ("Barrera mental", "Inmune a sueño, adivinación, detección de alineamiento, encantamientos, retener y ralentizar.", 12),
                     ("Don de lenguas", "Entiende y expresa pensamientos con cualquier criatura que use una lengua estructurada.", 10), ("Parpadeo", "Se vuelve invisible un asalto por nivel (solo lo detectan visión verdadera o deseo).", 14),
                     ("Resistencia", "Mitad de daño de conjuros y armas de aliento si falla la salvación, ninguno si la supera.", 8), ("Sanación", "Una vez al día se cura 1 PG por nivel.", 4),
                     ("Toque místico", "Una vez al día y sin salvación: hechizar persona, inmovilizar persona, hechizar monstruo, palabra poderosa, matar o sanar. Los de nivel o DG igual o mayor son inmunes.", 16)],
 "Dracónido": [("Combate contra dragones", "+1 al ataque contra dragones, +2 a nivel 7 y +3 a nivel 12. Habla la lengua de los dragones.", 1), ("Arma de aliento", "De un solo tipo (elegido al crear al personaje): 1d6 de daño una vez al día; 2d6 a nivel 4 y 3d6 a nivel 8; 2 usos a nivel 2, 3 a nivel 6 y 4 a nivel 12. Área mitad que la de un dragón y completa a nivel 10. Salvación contra conjuros para mitad de daño.", 1),
               ("Inmunidad cromática", "Inmune a su propio aliento y al de un dragón de su color; sufre la mitad de daño de los conjuros de naturaleza similar.", 1)],
 "Tiefling": [("Infravisión", "20 metros.", 1), ("Idioma abisal", "Habla el abisal como idioma adicional.", 1), ("Resistencia infernal", "+4 a las salvaciones contra fuego, frío y electricidad.", 1), ("Habilidades de ladrón", "Usa las habilidades de ladrón a un nivel inferior (mínimo 1).", 1), ("Magia innata", "Conoce automáticamente un hechizo de mago por nivel de personaje; no puede aprender otros de ninguna manera.", 1)],
 "Místico psiónico": [("Puntos de fuerza psiónica", "Reserva de 5 PFP por nivel (5 a nivel 1, 100 a nivel 20), que se recupera con ocho horas de descanso o meditación. Coste: maestría 3 PFP y competencia 1 PFP (metapsiónica 5 y 2). El total de PFP en uso a la vez no puede superar el nivel +3.", 1),
                      ("Combate psiónico", "Cinco modos de ataque (golpe mental, instigación del subconsciente, látigo del ego, explosión psiónica y ruina psíquica) y cinco de defensa (barrera psíquica, escudo mental, mente en blanco, fortaleza del intelecto y torre de la voluntad férrea).", 1)],
}
def extra(g, S, have, SRC, fuente):
    add, p, A, packs, actors = g["add"], g["p"], g["A"], g["packs"], g["actors"]; tbl = g["_tbl"]
    # --- rasgos de clase ---
    for cn, fl in FEATS.items():
        for n, t, lv in fl:
            add(S + "rasgos", A, "feature", f"{n} ({cn})", {"description": p(t), "source": f"Clase: {cn}", "level": lv}, seed=f"{S}rasgos:{cn}:{n}")
    by = {}
    for d in packs[S + "rasgos"]: by.setdefault(d["system"]["source"], []).append(d)
    for c in packs[S + "clases"]:
        c["system"]["features"] = [{"name": f["name"][:-len(" (" + c["name"] + ")")] if f["name"].endswith(" (" + c["name"] + ")") else re.sub(r"\s*\([^)]*\)\s*$", "", f["name"]), "description": f["system"]["description"], "level": f["system"]["level"]} for f in sorted(by.get("Clase: " + c["name"], []), key=lambda x: (x["system"]["level"], x["name"]))]
    # --- elfos oscuros de Xorandor, razas del suplemento ALMDE y reglas opcionales ---
    for n, t in [("Infravisión mejorada", "Ven un mapa de color preciso del calor de cuerpos y objetos, tan bien como un humano a plena luz. Alcance 30 metros. Tardan un asalto en cambiar entre este sistema y la visión normal."),
                 ("Resistencia mágica", "Resistencia mágica innata según el nivel del personaje: 1: 7 %; 2: 10 %; 3: 17 %; 4: 20 %; 5: 27 %; 6: 37 %; 7: 47 %; 8: 57 %; 9: 67 %; 10: 75 %."),
                 ("Inmunidad a los venenos naturales", "Inmunes a los venenos de origen natural salvo los mágicos o especialmente virulentos (los de la obra les afectan con normalidad)."),
                 ("Conjuros diarios", "Pueden lanzar Oscuridad y Fuego feérico una vez al día sin que les afecten el intelecto ni la armadura. Opcional (nobles): Levitar una vez al día."),
                 ("Lenguaje de signos", "Comunicación silenciosa, incluso en total oscuridad, trazando signos con el calor de las manos."),
                 ("Idiomas", "Infracomún y devar."),
                 ("Estilo de magia xorandyr", "Los magos elfos oscuros reducen la resistencia mágica del objetivo de sus hechizos en 25 + su nivel.")]:
        add(S + "rasgos", A, "feature", f"{n} (Elfo oscuro de Xorandor)", {"description": p(t) + fuente("xor"), "source": "Raza: Elfo oscuro de Xorandor", "level": 1}, seed=f"{S}rasgos:xor:{n}")
    for r in J("suplemento_almde.json"):
        t = f"<b>Requisitos:</b> {r['req']}. <b>Armadura:</b> {r['arm']} <b>Armas:</b> {r['armas']} <b>Habilidades:</b> {r['hab']} <b>Idiomas:</b> {r['idi']}. Nivel máximo 36 (suplemento no oficial ALMDE, que separa raza y clase)."
        add(S + "rasgos", A, "feature", f"Raza: {r['name']} (ALMDE)", {"description": p(t), "source": "Suplemento de reglas ALMDE (no oficial)", "level": 1}, seed=f"{S}rasgos:almde:{r['name']}")
    misc = J("suplemento_misc.json")
    for n, t in misc["reglas"]:
        add(S + "rasgos", A, "feature", n, {"description": p(t) + "<p><em>Fuente: Miscelánea de reglas del Compendio.</em></p>", "source": "Regla opcional", "level": 1}, seed=f"{S}rasgos:misc:{n}")
    # --- poderes psiónicos ---
    COST = {"Maestría": 3, "Competencia": 1}
    for c in J("suplemento_psi.json"):
        meta = c["disc"] == "Metapsiónica"; cost = c["cost"] or (f"Coste en PFP: {(5 if meta else 3) if c['kind'] == 'Maestría' else (2 if meta else 1)}")
        txt = f"<p><b>{c['kind']}</b> de {c['disc']}. <b>{cost}.</b> Alcance: {c['range']}. Duración: {c['dur']}. Área: {c['area']}.</p><p>{clean(c['text'])}</p>" + fuente("ps1")
        add(S + "poderes", A, "spell", c["name"], {"description": txt, "level": 0, "school": f"{c['disc']} ({c['kind']})", "castingTime": cost.replace("Coste en PFP: ", "") + " PFP", "range": c["range"], "duration": c["dur"],
            "save": "", "type": "psi", "classes": "Místico psiónico", "formula": "", "prepared": 0, "used": 0}, seed=f"{S}poderes:{c['disc']}:{c['name']}")
    # --- artefactos y objetos especiales ---
    for a in J("suplemento_artefactos.json"):
        if not have("objetos-magicos", a["name"]): g["eq"](S + "objetos-magicos", A, a["name"], clean(a["text"]) + " (Artefacto, Compendio de reglas)")
    for n, t in misc["especiales"]:
        if not have("objetos-magicos", n): g["eq"](S + "objetos-magicos", A, n, t + " (Miscelánea de reglas)")
    # --- tablas de la Miscelánea ---
    for t in misc["tablas"]:
        tbl(S + "tablas", "aventuras", t["name"], t["formula"], t["desc"] + " (Miscelánea de reglas)", [(a, b, x) for a, b, x in t["rows"]])
    # --- actores: Fantasma mejorado, dracoliches, personajes de Xorandor ---
    fm = misc["fantasma"]
    npc_actor(g, S, have, dict(fm, tesoro=fm["tesoro"]), "comp", fuente)
    DL = [("blanco", "-3", "2d6+1d10/2d8+1d10/3d6+1d10", "Aliento de frío (20d6), inmune al frío, resistencia a conjuros", "100.000", "28.000", "4 de nivel 1, 3 de nivel 2 y 3 de nivel 3"),
          ("negro", "-3", "2d6+1d10/2d8+1d10/3d6+1d10", "Aliento de ácido (20d6), inmune al ácido, resistencia a conjuros", "100.000", "28.000", "4 de nivel 1, 4 de nivel 2 y 3 de nivel 3"),
          ("verde", "-4", "3d4+1d10/1d12+1d10/3d6+1d10", "Aliento de veneno (20d6), inmune al veneno, resistencia a conjuros", "120.000", "30.000", "4 de nivel 1, 4 de nivel 2, 3 de nivel 3 y 3 de nivel 4"),
          ("azul", "-4", "3d4+1d10/1d12+1d10/3d6+1d10", "Aliento eléctrico (20d8), inmune a la electricidad, resistencia a conjuros", "120.000", "30.000", "4 de nivel 1, 4 de nivel 2, 4 de nivel 3 y 4 de nivel 4"),
          ("rojo", "-4", "2d8+1d10/2d10+1d10/4d6+1d10", "Aliento de fuego (20d10), inmune al fuego, resistencia a fuego", "130.000", "32.000", "4 de nivel 1, 4 de nivel 2, 4 de nivel 3, 3 de nivel 4 y 3 de nivel 5")]
    for col, ca, dm, esp, tes, px, sp in DL:
        a1, a2, a3 = dm.split("/")
        add_a = g["add_actor"]; hp = 90
        add_a(S + "bestiario", A, f"Dracoliche {col}", {"hd": {"count": 20, "faces": 8, "bonus": 0}, "hp": {"value": 90, "max": 90}, "ac": {"value": int(ca), "alt": f"{19 - int(ca)}"}, "ba": g["CLS_A"]["Guerrero"]["ba"][19],
            "attackBonus": 0, "movement": 10, "movementText": "10 a pie / 50 volando / 20 nadando", "saves": dict(zip(g["SK"], g["gsave"](20))), "saveText": "G20", "saveCat": "F", "morale": 12, "treasure": tes, "alignment": "Caótico",
            "xp": int(px.replace(".", "")), "count": "", "size": "", "intelligence": "", "kind": ""}, [("Garra", a1, ""), ("Garra", a1, ""), ("Cola", a2, ""), ("Mordisco", a3, "")],
            p(f"{esp}. Conjuros: {sp}."), f"Dracoliche {col}", "<p><em>CA descendente; la ascendente equivalente es 19 − CA. Dragón anciano convertido en liche; inmune a venenos, críticos, sueño y efectos de muerte.</em></p>" + fuente("bs1"))
    for n in J("suplemento_xor_npcs.json"):
        npc_actor(g, S, have, n, "xor", fuente, npc=True)
    xorn = {"name": "Xorn", "ca": "2", "dg": "7", "mov": "7 metros", "atq": "2", "dano": "2d8+1 / 2d8+1", "salv": "G7", "moral": "8", "tesoro": "2.100", "al": "Legal", "px": "850",
            "text": "Criaturas del plano elemental de la tierra, de cuerpo pétreo con tres piernas, tres brazos y tres ojos, y una boca enorme con la que trituran las gemas de las que se alimentan. Huelen minerales y gemas a miles de metros cúbicos de roca y pueden «nadar» en la roca tres veces al día a su velocidad normal, 150 metros por uso. Afables, odian los enfrentamientos."}
    npc_actor(g, S, have, xorn, "xor", fuente)

def npc_actor(g, S, have, m, src, fuente, npc=False):
    name = clean(m["name"])
    if have("bestiario", name): return
    p, A = g["p"], g["A"]
    cnt, faces, bon, hp = parse_dg(m.get("dg", "") or "18")
    ca = _int(m.get("ca"), 0 if npc else 9); mv = _int(m.get("mov"), 9) or 9
    sv = clean(m.get("salv", "")); tsl = _int(sv, cnt) or cnt
    px = _num(m.get("px", "")) or 0
    text = clean(m.get("text", "")) if not npc else "\n".join(m.get("text", "").split("\n"))
    if npc:
        text = m["text"].split("Apendices")[0]
        text = "".join(f"<p>{clean(l)}</p>" for l in text.split("\n") if clean(l))
    else: text = p(text)
    extra = ""
    if npc and m.get("prestigio"): extra += f"<p><b>Prestigio:</b> {m['prestigio']}</p>"
    if npc and m.get("rm"): extra += f"<p><b>Resistencia a la magia:</b> {m['rm']}</p>"
    if not m.get("dg") and npc:       # Garon Gerd: perfil de liche de nivel 20 del manual básico
        lich = next((d for d in g["actors"]["aventuras-bestiario"] if d["name"] == "Liche"), None)
        if lich: cnt, faces, bon, hp, ca, mv, px = lich["system"]["hd"]["count"], lich["system"]["hd"]["faces"], lich["system"]["hd"]["bonus"], lich["system"]["hp"]["max"], lich["system"]["ac"]["value"], lich["system"]["movement"], lich["system"]["xp"]
    ata = attacks(m.get("atq", ""), m.get("dano", "")) if m.get("dano") else [("Ataque", "1d6", "")]
    if npc and m.get("atq", "").isdigit() and m.get("dano"):
        ata = [("Ataque", d.strip(), "") for d in re.split(r"\s*/\s*", m["dano"]) if d.strip()]
        ata = [(n_, re.sub(r"\s*\+\s*Veneno", "", d_), "Veneno" if "Veneno" in d_ else "") for n_, d_, _ in ata]
    g["add_actor"](S + "bestiario", A, name, {"hd": {"count": cnt, "faces": faces, "bonus": bon}, "hp": {"value": hp, "max": hp}, "ac": {"value": ca, "alt": f"{19 - ca}"}, "ba": g["CLS_A"]["Guerrero"]["ba"][min(max(cnt, 1), 20) - 1],
        "attackBonus": 0, "movement": mv, "movementText": f"{mv} m", "saves": dict(zip(g["SK"], g["gsave"](min(tsl, 20)))), "saveText": sv or f"G{tsl}", "saveCat": "F", "morale": min(_int(m.get("moral"), 9) or 9, 12),
        "treasure": clean(m.get("tesoro", "")), "alignment": clean(m.get("al", "")), "xp": px or 1, "count": "", "size": "", "intelligence": "", "kind": ""}, ata, text, name,
        "<p><em>CA descendente; la ascendente equivalente es 19 − CA.</em></p>" + extra + fuente(src))


# ---------- MAESTRÍA EN ARMAS (regla opcional del Compendio, cap. 5) ----------
def _tabla(heads, rows):
    h = "".join(f"<th>{x}</th>" for x in heads)
    return f"<table><tr>{h}</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"
ATRAP = [("Hasta nivel 1", "0", "Atrapado", "Atrapado", "Atrapado"), ("Más de 1 hasta 3", "+1", "Atrapado", "Atrapado", "Atrapado"), ("Más de 3 hasta 6", "+2", "Impedido", "Atrapado", "Atrapado"), ("Más de 6 hasta 9", "+3", "Impedido", "Impedido", "Atrapado"),
         ("Más de 9 hasta 12", "+4", "Ralentizado", "Impedido", "Impedido"), ("Más de 12 hasta 16", "+5", "Ralentizado", "Ralentizado", "Impedido"), ("Más de 16 o superior", "+5", "Ralentizado", "Ralentizado", "Ralentizado")]
NOQ = [("Hasta nivel 1", "0", "Noqueado", "Noqueado", "Noqueado"), ("Más de 1 hasta 3", "+1", "Noqueado", "Noqueado", "Noqueado"), ("Más de 3 hasta 6", "+2", "Aturdido", "Noqueado", "Noqueado"), ("Más de 6 hasta 9", "+3", "Aturdido", "Aturdido", "Noqueado"),
       ("Más de 9 hasta 12", "+4", "Pierde la iniciativa", "Aturdido", "Aturdido"), ("Más de 12 hasta 16", "+5", "Pierde la iniciativa", "Pierde la iniciativa", "Aturdido"), ("Más de 16 o superior", "+6", "Pierde la iniciativa", "Pierde la iniciativa", "Pierde la iniciativa")]
HEAD_T = ["Nivel o DG del oponente", "Bonificador a la salvación", "Sin entrenar / básico / entrenado", "Experto / maestro", "Gran maestro"]
QUAL = [
 ("Alcance a distancia", "El arma puede lanzarse a distancia contra enemigos u objetivos. Algunas armas que no se lanzan normalmente solo pueden hacerlo gracias a la creciente habilidad del aventurero."),
 ("Atrapar", "Quien resulte afectado queda atrapado, impedido o ralentizado según sus DG o nivel frente a la maestría del usuario. Al ser golpeado por primera vez tiene derecho a una salvación contra muerte con la penalización indicada y puede repetirla cada asalto. Un oponente atrapado no puede moverse, lanzar conjuros ni atacar; solo funciona contra rivales de tamaño similar. El impedido se mueve a la mitad y el ralentizado pierde la iniciativa.", _tabla(HEAD_T, ATRAP)),
 ("Aturdir", "Permite aturdir a un contrincante de tamaño similar o menor. El aturdido no puede conjurar, se mueve a un tercio, sufre +2 a su CA y −2 a sus salvaciones. Evita el efecto con una salvación contra muerte, repetible cada asalto."),
 ("Bonificador a la armadura", "El portador obtiene el bonificador de la tabla del arma contra el número de ataques indicado (por ejemplo «−2 contra 3»: −2 a la CA contra 3 ataques). Debe decidir contra cuáles lo usa antes de la tirada de ataque. Con dos armas solo obtiene un bonificador, el más ventajoso."),
 ("Cargar", "El arma duplica su daño si se ataca tras una carga de al menos 6 metros y el ataque tiene éxito."),
 ("Desarmar", "En lugar de dañar, puede intentar desarmar al enemigo (declarándolo antes de tirar). Si impacta, la víctima hace una tirada de habilidad de Destreza con el penalizador de la tabla del arma o queda desarmada."),
 ("Desmontar", "Contra un jinete en carga o al recibir una carga, gana la iniciativa y, si golpea, el enemigo recibe el doble de daño. Si está montado debe superar una tirada de Destreza para no ser desmontado."),
 ("Desviar", "El número de la tabla indica los golpes dirigidos contra el portador que puede desviar, evitando todo daño, con una salvación contra muerte por golpe. Debe decidirlo antes de la tirada de ataque del contrincante. Con dos armas no se acumulan."),
 ("Doble daño", "Si el dado natural iguala o supera la cifra indicada (antes de modificadores) y el ataque acierta, causa el doble de daño."),
 ("Enganchar", "Puede enganchar y arrastrar al enemigo en lugar de dañarlo: si acierta, el daño es el mínimo y la víctima hace una salvación contra parálisis (con la cifra de la tabla) para no ser enganchada ni caer."),
 ("Ensartar", "Si el oponente tiene DG o nivel iguales o menores a los de la tabla, el portador puede ensartarlo: suelta el arma, que queda clavada 1d4+4 asaltos causando 1d6 de daño por asalto. Si la víctima gasta un asalto en sacársela recibe doble daño pero se libra."),
 ("Noquear", "El golpeado puede perder la iniciativa, quedar aturdido o noqueado según sus DG o nivel frente a la maestría del usuario. Hace una salvación contra muerte con penalización según esa maestría.", _tabla(HEAD_T, NOQ)),
 ("Pérdida de iniciativa", "Si golpea, la víctima debe superar una salvación contra parálisis o perderá la iniciativa en su siguiente asalto."),
 ("Salvación por veneno", "Si el proyectil de la cerbatana está envenenado, el penalizador de la tabla se aplica a la salvación contra veneno de la víctima: el dardo inocula el veneno a gran profundidad."),
]
def maestria(g, S, fuente):
    add, p, A = g["add"], g["p"], g["A"]; P = S + "maestria"
    def feat(n, html, lv=1): add(P, A, "feature", n, {"description": html + fuente("comp"), "source": "Regla opcional: maestría en armas", "level": lv}, seed=f"{P}:{n}")
    feat("Maestría en armas: reglas", p("Regla opcional. Por defecto todo aventurero domina las armas con las que empieza; con esta opción comienza sin dominar ninguna y gasta <b>opciones en armas</b> según su clase y nivel, ya sea para aprender un arma a nivel básico o para subir el nivel de maestría de un arma que ya conoce. En el nivel 1 solo puede gastarlas en aprender armas a nivel básico. Cada opción se asocia a un tipo de arma concreto (espada corta, no «espadas»); si un arma admite dos usos, como una mano o dos manos, cada uso cuesta una opción."))
    ops = [(1, 4, 2), (3, 5, 3), (6, 6, 4), (9, 7, 5), (11, 8, 6), (15, 9, 7), (19, 10, 7), (23, 11, 8), (27, 12, 8), (30, 13, 9), (33, 14, 9), (36, 15, 10)]
    feat("Maestría en armas: opciones por nivel", p("Opciones en armas disponibles a partir de cada nivel.") + _tabla(["Nivel", "Guerreros", "Todas las demás clases"], ops))
    feat("Maestría en armas: niveles de maestría", p("Opciones gastadas en un arma y nivel de maestría resultante.") + _tabla(["Opciones en el arma", "Nivel de maestría"], [(0, "Sin entrenar"), (1, "Básico"), (2, "Entrenado"), (3, "Experto"), (4, "Maestro"), (5, "Gran maestro")]))
    feat("Maestría en armas: aprendizaje", p("Para avanzar de nivel con un arma se necesita un maestro. Tabla orientativa (el Narrador fija tiempo y coste; también puede pagarse con trabajos o aprenderse por magia, y algunas armas mágicas exigen cierta maestría).") + _tabla(["Nivel a conseguir", "Tiempo", "Coste"], [("Básico (nueva arma)", "1 semana aprox.", "100/150 mo"), ("Entrenado", "2 semanas aprox.", "250/300 mo"), ("Experto", "1 mes", "500/600 mo"), ("Maestro", "2 meses", "800/900 mo"), ("Gran maestro", "4 meses", "1.000/1.500 mo")]))
    feat("Maestría en armas: arma sin entrenar", p("Un arma en la que no se ha gastado ni una opción, ni siquiera a nivel básico, solo causa la mitad del daño al golpear (se redondea hacia arriba). Las armas entrenadas dan más precisión y daño y, según el nivel, habilidades especiales marcadas con «A» (activa) en las tablas. Las armas del ninja se adaptan a discreción del Narrador tomando como ejemplo las de las tablas parecidas."))
    for n, t, *tb in QUAL: feat(f"Cualidad de arma: {n}", p(t) + (tb[0] if tb else ""))
    for t in J("suplemento_maestria.json"):
        feat(f"Maestría: {t['title']}", p("Bonificadores, daño y cualidades por nivel de maestría.") + _tabla(["Nivel de maestría"] + t["heads"], t["rows"]))
