#!/usr/bin/env python3
"""Genera los JSON fuente de los compendios (src/packs/*) a partir de los manuales transcritos. Luego: node tools/build_packs.mjs"""
import json, hashlib, os, re, shutil, string, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "src", "packs"); SYS = "marca-del-este"
ALPH = string.ascii_letters + string.digits
AB = ["fue", "des", "con", "int", "sab", "car"]
def mkid(seed): return "".join(ALPH[b % 62] for b in hashlib.sha1(seed.encode()).digest()[:16])
ICON = {"weapon": "icons/svg/sword.svg", "armor": "icons/svg/shield.svg", "equipment": "icons/svg/item-bag.svg", "consumable": "icons/svg/heal.svg",
        "spell": "icons/svg/explosion.svg", "class": "icons/svg/mystery-man.svg", "species": "icons/svg/statue.svg"}
packs = {}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icon_map import icon_for
def add(pack, rs, typ, name, system, seed=None):
    pid = mkid(seed or f"{pack}:{name}")
    packs.setdefault(pack, []).append({"_id": pid, "name": name, "type": typ, "img": icon_for(typ, name, pack, system.get("type", ""))[0], "system": {"ruleset": rs, **system},
        "effects": [], "folder": None, "sort": 0, "ownership": {"default": 0}, "flags": {},
        "_stats": {"systemId": SYS, "systemVersion": "0.2.0", "coreVersion": "13"}, "_key": f"!items!{pid}"})
def p(t): return f"<p>{t}</p>"
def fmt(n): return f"{n:,}".replace(",", ".")
NOCH = {"enabled": False, "value": 0, "max": 0}
import re as _re
def _count(name):
    """'Antorchas (4)', 'Flechas (10)', 'Púas (12 unidades)', 'Ajo (3 cabezas)' -> nº de unidades del lote (None si no es un lote)."""
    m = _re.search(r"\((\d+)(?:\s+(?:unidades|piezas|cabezas|pintas))?\)\s*$", name)
    return int(m.group(1)) if m and int(m.group(1)) > 1 else None
def cons(pack, rs, name, desc, formula="", w=0, ve=0, cost=0, charges=None, heals=False):
    if charges is None: charges = _count(name)      # los lotes llevan sus usos como cargas
    ch = {"enabled": charges is not None, "value": charges or 0, "max": charges or 0} if charges is not None else NOCH
    add(pack, rs, "consumable", name, {"description": p(desc), "quantity": 1, "weight": w, "ve": ve, "cost": cost, "formula": formula, "heals": heals, "charges": ch})
_AB = r"(FUE|DES|CON|INT|SAB|CAR)"
def _ability_mods(desc):
    """'+2 a la FUE' / 'Mejora la INT del portador en +2' -> modificadores de característica del objeto equipado."""
    out = []
    for m in _re.finditer(r"([+-]\d+) (?:a la |al |a )" + _AB + r"\b", desc or ""): out.append({"ability": m.group(2).lower(), "mode": "add", "value": int(m.group(1))})
    for m in _re.finditer(r"Mejora la " + _AB + r"[^.]*?([+-]\d+)", desc or ""): out.append({"ability": m.group(1).lower(), "mode": "add", "value": int(m.group(2))})
    return out
def eq(pack, rs, name, desc, w=0, ve=0, cost=0, ac=0, sv=0):
    add(pack, rs, "equipment", name, {"description": p(desc), "quantity": 1, "weight": w, "ve": ve, "cost": cost, "equipped": False, "acBonus": ac, "saveBonus": sv, "abilityMods": _ability_mods(desc)})
def spell(pack, rs, name, lvl, typ, classes, rng, dur, eff, formula="", school="", cast="", save=""):
    add(pack, rs, "spell", name, {"description": p(eff), "level": lvl, "school": school, "castingTime": cast, "range": rng, "duration": dur,
        "save": save, "type": typ, "classes": classes, "formula": formula, "prepared": 0, "used": 0})


import magic_data
def magic_pack(pack, rs, game):
    for n, v, d, t, ac, sv, ch in magic_data.catalogo(game):
        if t == "cons":
            cons(pack, rs, n, d, cost=v, charges=ch)
        elif t == "wpn":
            add(pack, rs, "weapon", n, {"description": p(d), "quantity": 1, "weight": 0, "ve": 0, "cost": v, "damage": "1d6", "bonus": ac, "ranged": False, "thrown": False,
                "range": "", "equipped": False, "crit": "", "size": "", "damageType": "", "properties": "Mágica"})
        else:
            eq(pack, rs, n, d, cost=v, ac=ac, sv=sv)
    for n, v, d, t, ac, sv, ch, f, h in magic_data.pociones(game):
        cons(pack, rs, n, d, f, cost=v, heals=h)

# ================= AVENTURAS (Caja Roja): peso en monedas, coste en PO =================
A = "aventuras"
from equipment_data import *
def kgf(t): return kg(t)
def money(t): return oro(t)
def wpn(pack, rs, n, c, dmg, w, ve, ranged, thrown, rng, props, desc, crit="", size="", dtype=""):
    add(pack, rs, "weapon", n, {"description": p(desc or props), "quantity": 1, "weight": w, "ve": ve, "cost": c, "damage": dmg, "bonus": 0, "ranged": ranged, "thrown": thrown,
        "range": rng, "equipped": True, "crit": crit, "size": size, "damageType": dtype, "properties": props})
def arm(pack, rs, n, c, b, w, ve, desc, maxdex=99, slot="body", forbidden=""):
    add(pack, rs, "armor", n, {"description": p(desc), "quantity": 1, "weight": w, "ve": ve, "cost": c, "acBonus": b, "maxDex": maxdex, "checkPenalty": 0, "equipped": False, "onlyFor": "", "forbidden": forbidden, "slot": slot})
TIPO = {"M": "Cuerpo a cuerpo", "A": "Arma de proyectil", "L": "Arma arrojadiza"}
for n, c, dmg, w, t, rg in [r + [""] * (6 - len(r)) for r in A_ARMAS]:
    extra = {"Ballesta de repetición": "Artefacto ingenioso; se carga con virotes.", "Cerbatana": "Daño 1d4 + veneno.", "Daga de plata": "Eficaz contra criaturas vulnerables a la plata.",
             "Espada bastarda": "Arma de calidad; daño 2d4."}.get(n, "")
    wpn("aventuras-armas", A, n, money(c), dmg, kgf(w), 0, t == "A", t == "L", rg, TIPO[t], extra)
for n, c, w, nota in A_MUNICION:
    cons("aventuras-equipo", A, n, f"Munición. {nota}.", w=kgf(w), cost=money(c))
PROH_A = {"Armadura de cuero": "Mago", "Cuero tachonado": "Mago, Ladrón, Asesino", "Armadura de hueso": "Mago, Ladrón, Asesino, Druida", "Armadura de escamas": "Mago, Ladrón, Asesino, Druida"}
for n, c, ca, w in A_ARMADURAS:
    arm("aventuras-armaduras", A, n, money(c), 9 - int(ca), kgf(w), 0, f"CA {ca} [{19 - int(ca)}].", forbidden=PROH_A.get(n, "Mago, Ladrón, Asesino, Druida, Bardo"))
arm("aventuras-armaduras", A, "Escudo", money(A_ESCUDO[1]), 1, kgf(A_ESCUDO[3]), 0, "Reduce la CA en 1 [+1].", slot="shield", forbidden="Mago, Ladrón, Bardo, Explorador")
for n, c, w, d, u in A_EQUIPO:
    (cons if (u == "1" or _re.match(r"(Estacas|Escarpias)\b", n)) else eq)("aventuras-equipo", A, n, d or n, w=kgf(w), cost=money(c))
for n, c, d in A_TRANSPORTE:
    eq("aventuras-transporte", A, n, d or n, cost=money(c))
cl="Clérigo"; mg="Mago, Elfo"
sp=lambda *a,**k: spell("aventuras-conjuros",A,*a,**k)
sp("Curar Heridas Leves / Causar Heridas Leves",1,"divine",cl,"Toque","Instantáneo","Restaura 1d6+1 PG a una criatura viva. La versión inversa inflige 1d6+1 PG mediante un ataque de toque.","1d6+1")
sp("Detectar el Mal",1,"divine",cl,"36 m","6 turnos (1 hora)","Revela intenciones de mala fe o auras malvadas en objetos o criaturas.")
sp("Detectar Magia",1,"divine",cl,"9 m","2 turnos (20 min)","Percepción divina de auras mágicas en el entorno.")
sp("Luz / Oscuridad",1,"divine",cl,"36 m","12 turnos (2 horas)","Ilumina un área de 9 m de radio como la luz del día. Puede cegar si se lanza directamente a los ojos.")
sp("Purificar Comida y Agua",1,"divine",cl,"3 m","Permanente","Vuelve comestible y potable una ración de comida o agua descompuesta para 12 personas.")
sp("Remover Miedo / Causar Miedo",1,"divine",cl,"Toque","2 turnos","Calma el pánico o infunde huida en una criatura afectada.")
sp("Bendecir / Maldecir",2,"divine",cl,"18 m","6 turnos","Otorga +1 al ataque y a la moral de los aliados en un área de 6 × 6 m.")
sp("Encontrar Trampas",2,"divine",cl,"9 m","2 turnos","Hace brillar en azul cualquier trampa mecánica o mágica dentro del alcance.")
sp("Mantener Persona",2,"divine",cl,"54 m","9 turnos","Paraliza hasta a 4 criaturas humanas o humanoides que fallen una TS contra Parálisis.")
sp("Silencio (radio 5 m)",2,"divine",cl,"54 m","12 turnos","Anula todo sonido en el área; impide el lanzamiento de conjuros arcanos con componentes verbales.")
sp("Curar Enfermedad / Causar Enfermedad",3,"divine",cl,"Toque","Instantáneo","Elimina de forma inmediata cualquier enfermedad de origen natural o mágico.")
sp("Luz Continua",3,"divine",cl,"36 m","Permanente","Crea un foco de luz equivalente a la del sol que anula la ceguera por oscuridad natural.")
sp("Quitar Maldición",3,"divine",cl,"Toque","Permanente","Libera a un personaje u objeto de un efecto o artículo maldito.")
sp("Proyectil Mágico",1,"arcane",mg,"45 m","Instantáneo","Dardo de fuerza mágica que impacta automáticamente infligiendo 1d6+1 PG.","1d6+1")
sp("Sueño",1,"arcane",mg,"72 m","4d4 turnos","Sumerge en un sopor profundo a 2d8 DG de criaturas (de hasta 4+1 DG cada una) sin tirada de salvación.")
sp("Escudo",1,"arcane",mg,"Personal","2 turnos","Otorga al Mago CA 2 contra proyectiles y CA 4 contra ataques cuerpo a cuerpo.")
sp("Cerradura Mágica",1,"arcane",mg,"3 m","Permanente","Sella mágicamente una puerta o cofre; solo Abrir o un mago de nivel superior puede sobrepasarla.")
sp("Leer Magia",1,"arcane",mg,"Personal","1 turno","Permite descifrar pergaminos mágicos y escrituras arcanas desconocidas.")
sp("Abrir",2,"arcane",mg,"9 m","Instantáneo","Desbloquea puertas cerradas con cerrojo, atrancadas o selladas por Cerradura Mágica.")
sp("Invisibilidad",2,"arcane",mg,"Toque","Indefinida (hasta que el objetivo ataque o lance un conjuro)","Vuelve completamente invisible a una persona u objeto.")
sp("Imagen Espejada",2,"arcane",mg,"Personal","6 turnos","Crea 1d4 duplicados ilusorios del mago que absorben ataques dirigidos al lanzador.")
sp("Telaraña",2,"arcane",mg,"9 m","48 turnos","Masa de hebras pegajosas de 3 × 3 × 3 m que atrapa a criaturas en su interior.")
sp("Bola de Fuego",3,"arcane",mg,"72 m","Instantáneo","Esfera de fuego de 6 m de radio: 1d6 PG por nivel del mago (TS de Conjuros para la mitad).","(@details.level)d6")
sp("Rayo Relámpago",3,"arcane",mg,"54 m","Instantáneo","Descarga lineal de 18 m × 1,5 m que inflige 1d6 PG por nivel del mago.","(@details.level)d6")
sp("Disipar Magia",3,"arcane",mg,"36 m","Instantáneo","Neutraliza y anula efectos mágicos activos en un cubo de 6 m de lado.")
M="aventuras-objetos-magicos"
magic_pack(M,A,"aventuras")

# ================= CRÓNICAS: VE y coste en MO =================
C="cronicas"
for n, c, dmg, w, ve, rg, nt in [r + [""] * (7 - len(r)) for r in C_ARMAS]:
    flags = nt.split(":")[0].split(",") if nt else []
    vers = nt.split(":")[1] if ":" in nt else ""
    props = []
    if "1" in flags: props.append(f"Versátil (a dos manos {vers})")
    if "2" in flags: props.append("Dos manos")
    if "a" in flags: props.append("Asta: doble daño si se aguanta firme contra una carga")
    if "m" in flags: props.append("Caballería: doble daño a la carga montado")
    if "*" in flags: props.append("Cargador de seis virotes")
    thrown = n in ("Daga", "Daga de plata", "Dardo", "Hacha de mano", "Jabalina", "Lanza", "Martillo ligero", "Tridente")
    ranged = bool(rg) and not thrown and n != "Látigo"
    wpn("cronicas-armas", C, n, money(c), dmg, kgf(w), int(ve), ranged, thrown, f"{rg} m" if rg else "", "; ".join(props) or "Arma", "")
for n, c, w, ve, nota in C_MUNICION:
    cons("cronicas-equipo", C, n, f"Munición. {nota}.", w=kgf(w), ve=int(ve), cost=money(c))
for n, c, b, w, ve, nota in C_ARMADURAS:
    arm("cronicas-armaduras", C, n, money(c), int(b), kgf(w), int(ve), f"Bonificador +{b} a la CA. {nota}".strip())
for n, c, b, w, ve in C_YELMOS:
    arm("cronicas-armaduras", C, "Yelmo: " + n, money(c), 0, kgf(w), int(ve), f"+{b} a la CA solo contra golpes dirigidos a la cabeza (no se suma a la CA general). El VE solo cuenta si se lleva sin puesto.", slot="helmet")
for n, c, b, at, w, ve in C_ESCUDOS:
    arm("cronicas-armaduras", C, n, money(c), int(b), kgf(w), int(ve), f"+{b} a la CA contra {at} atacante(s) distintos por asalto.", slot="shield")
for n, c, w, ve, cap, d, u in C_EQUIPO:
    (cons if (u == "1" or _re.match(r"(Estacas|Escarpias)\b", n)) else eq)("cronicas-equipo", C, n, d or n, w=kgf(w), ve=int(ve), cost=money(c))
for n, c, w, ve, nota in C_TRANSPORTE:
    eq("cronicas-transporte", C, n, nota or n, w=kgf(w), ve=int(ve), cost=money(c))
spc=lambda *a,**k: spell("cronicas-conjuros",C,*a,**k)
spc("Proyectil Mágico",1,"arcane","Mago, Ilusionista","30 m + 3 m/nivel","Instantáneo","Misil de energía: 1d4+1 PG de daño de fuerza. 1 proyectil adicional a niveles 3, 5, 7 y 9.","1d4+1","Evocación","1 acción estándar","Ninguna (impacto automático)")
spc("Bola de Fuego",3,"arcane","Mago, Ilusionista","120 m","Instantáneo","Explosión de 6 m de radio: 1d6 PG por nivel del mago (máx. 10d6).","(min(@details.level, 10))d6","Evocación","1 acción estándar","INT (ND 12/18 + GD) para la mitad")
spc("Invisibilidad",2,"arcane","Mago, Ilusionista","Toque","10 min/nivel","Indetectable a la vista hasta que ataque o lance un conjuro agresivo.","","Ilusión","1 acción estándar","Ninguna (voluntaria)")
spc("Curar Heridas Leves",1,"divine","Clérigo, Paladín, Druida","Toque","Instantáneo","Canaliza 1d8 + nivel del Clérigo (máx. +5) PG de curación.","1d8 + min(@details.level, 5)","Conjuración (sanación)","1 acción estándar","Voluntad (SAB) para la mitad si se usa contra no muertos")
spc("Luz Divina",1,"divine","Clérigo, Paladín, Druida","Toque","10 min/nivel","El objeto tocado emite luz como una antorcha en un radio de 6 m.","","Evocación","1 acción estándar")
spc("Bendición",2,"divine","Clérigo, Paladín, Druida","15 m","1 min/nivel","+1 a ataque y a salvaciones contra miedo de los aliados en el área.","","Encantamiento","1 acción estándar")
M="cronicas-objetos-magicos"
magic_pack(M,C,"cronicas")

AN={"fue":"FUE","des":"DES","con":"CON","int":"INT","sab":"SAB","car":"CAR"}
# ================= CLASES (tablas del documento v3) =================
def interp(known, maxl):
    """known: {nivel: px}. Devuelve (lista de 20, niveles interpolados). Solo interpola entre niveles conocidos."""
    out, interp_lv = [0]*20, []
    ks = sorted(known)
    for l in range(1, 21):
        if l > maxl: continue
        if l in known: out[l-1] = known[l]; continue
        lo = [k for k in ks if k < l]; hi = [k for k in ks if k > l and k <= maxl]
        if lo and hi:
            a, b = lo[-1], hi[0]
            out[l-1] = round(known[a] + (known[b]-known[a])*(l-a)/(b-a)); interp_lv.append(l)
    return out, interp_lv
def seq(vals, extra=None):
    d = {i+1: v for i, v in enumerate(vals)}
    d.update(extra or {}); return d

SAVE_T={"guerrero":[[3,12,13,14,15,16],[6,10,11,12,13,14],[9,8,9,10,9,12],[12,6,7,8,7,10],[15,4,5,6,5,8],[18,4,4,5,4,7],[99,3,3,4,4,6]],
 "clerigo":[[4,11,12,14,16,15],[8,9,10,12,14,12],[12,7,8,10,12,9],[16,3,4,8,8,6],[99,2,4,6,6,5]],
 "ladron":[[4,13,14,13,16,15],[8,11,12,11,14,13],[12,9,10,9,12,11],[16,7,8,7,10,9],[99,5,6,5,8,7]],
 "mago":[[5,13,13,13,16,14],[10,11,11,11,14,12],[15,9,9,9,12,8],[18,7,5,6,8,6],[99,6,4,5,7,4]],
 "elfo":[[3,12,13,13,15,15],[6,10,11,11,13,13],[9,8,9,9,9,11],[99,6,7,7,7,9]],
 "enano":[[3,8,9,10,13,12],[6,6,7,8,10,10],[9,4,5,6,7,8],[99,2,3,4,4,6]],
 "barbaro":[[4,8,10,12,15,14],[8,6,8,10,12,12],[12,4,6,8,10,10],[16,2,4,6,8,8],[99,1,2,4,6,7]],
 "elfooscuro":[[3,12,13,13,15,15],[6,10,11,11,13,13],[9,8,9,9,9,11],[99,6,7,7,7,9]]}
THAC0_T={"war":[[3,19],[6,17],[9,15],[12,13],[15,11],[18,9],[99,7]],"cle":[[4,19],[8,17],[12,15],[16,13],[99,11]],"mag":[[5,19],[10,17],[15,15],[99,13]]}
# Espacios por nivel (Caja Roja). Mago y Clérigo completos a nivel 20.
MAGO_S=[[1],[2],[2,1],[2,2],[2,2,1],[2,2,2],[3,2,2,1],[3,3,2,2],[3,3,3,2,1],[3,3,3,3,2],[4,3,3,3,2,1],[4,4,3,3,3,2],[4,4,4,3,3,2,1],[4,4,4,4,3,3,2],
 [5,4,4,4,4,3,2,1],[5,5,4,4,4,4,3,2],[5,5,5,4,4,4,4,3,1],[5,5,5,5,4,4,4,4,2],[6,5,5,5,5,4,4,4,3],[6,6,5,5,5,5,4,4,4]]
CLER_S=[[1],[2],[2,1],[3,2],[3,2,1],[3,3,2],[4,3,2,1],[4,3,3,2],[4,4,3,2,1],[5,4,3,3,2],[5,4,4,3,2,1],[5,5,4,3,3,2],[6,5,4,4,3,2],[6,5,5,4,3,3],
 [7,6,5,4,4,3,1],[7,6,6,5,4,3,2],[8,7,6,5,4,4,2],[8,7,7,5,5,4,3],[9,8,7,6,5,4,3],[9,8,8,6,5,5,3]]
DRU_S=[[1],[2],[3,1],[3,2],[3,3,1],[4,3,2],[4,4,3,1],[4,4,3,2],[5,4,3,3,1],[5,4,4,3,2]]  # documento v4 (7.3)
# Espacios por nivel (Crónicas): (trucos, [niv1..])
C_MAGO=[(4,[2]),(4,[3]),(4,[3,1]),(4,[3,2]),(5,[4,2,1]),(5,[4,3,2]),(5,[4,3,2,1]),(5,[4,3,3,2]),(5,[5,4,3,2,1]),(6,[5,4,3,3,2]),(6,[5,4,4,3,2,1]),(6,[5,4,4,3,3,2]),
 (6,[5,5,4,4,3,2,1]),(6,[6,5,4,4,3,3,2]),(6,[6,5,5,4,4,3,2,1]),(7,[6,5,5,4,4,3,3,2]),(7,[6,5,5,5,4,4,3,2,1]),(7,[6,6,5,5,4,4,3,3,2]),(7,[6,6,5,5,5,4,4,3,2]),(7,[7,6,6,5,5,4,4,3,3])]
C_CLER=[(3,[2]),(4,[3]),(4,[3,1]),(4,[3,2]),(4,[4,2,1]),(4,[4,3,2]),(5,[4,3,2,1]),(5,[4,3,3,2]),(5,[5,4,3,2,1]),(5,[5,4,3,3,2]),(6,[5,4,4,3,2,1]),(6,[5,4,4,3,3,2]),
 (6,[5,5,4,4,3,2,1]),(6,[6,5,4,4,3,3,2]),(6,[6,5,5,4,4,3,2]),(7,[6,5,5,4,4,3,3]),(7,[6,5,5,5,4,4,3]),(7,[6,6,5,5,4,4,3]),(7,[6,6,5,5,5,4,4]),(7,[7,6,6,5,5,4,4])]
BA_T={"war":list(range(1,13)),"cle":[0,1,1,2,2,3,3,4,4,5,5,6],"lad":[0,0,1,1,2,2,3,3,4,4,5,5],"mag":[0,0,0,0,1,1,1,2,2,3,3,3]}
def lookup(t,l): return next((r for r in t if l<=r[0]),t[-1])
def pad(a): return list(a)+[0]*(9-len(a))
def slots_for(k,l):
    if k=="mago": return pad(MAGO_S[l-1])
    if k=="elfo": return pad(MAGO_S[min(l,10)-1])
    if k=="clerigo": return pad(CLER_S[l-1])
    if k=="druida": return pad(DRU_S[l-1]) if l<=10 else []
    return []
REQ0={k:0 for k in AB}
def req(**k): return {**REQ0,**k}
def prog0(): return [{"level":l,"xp":0,"ba":0,"thac0":0,"saves":[],"slots":[],"cantrips":0,"features":""} for l in range(1,21)]
ARM_OK={"cuero":lambda c:c!="Mago","cota":lambda c:c in("Guerrero","Clérigo","Elfo","Enano"),"placas":lambda c:c in("Guerrero","Clérigo","Enano","Paladín")}
LAB={"cuero":"Cuero","cota":"Cota de mallas","placas":"Placas"}
# PX Caja Roja: niveles conocidos del manual
XP_A={
 "Guerrero":seq([0,2000,4000,8000,16000,32500,65000,120000,240000,360000,480000,600000,720000,840000,950000],{20:1500000}),
 "Bárbaro":seq([0,2500,4600,9000,18000,36500,72000,150000,280000,401500,550000,680000,720000,1100000,1300000]),
 "Paladín":seq([0,2500,5000,10000,20000,45000,90000,170000,350000,550000,800000,1000000,1200000,1400000,1650000],{20:3000000}),
 "Semiorco":seq([0,2501,5001,10001,20001,40001,80001,160001,300001,460001,610001,760001]),
 "Enano":seq([0,2200,4400,8800,17000,35000,70000,140000,270000,400000,530000,660000]),
 "Clérigo":seq([0,1500,3500,6500,12500,25000,50000,100000,200000,300000],{12:500000,14:700000,20:1300000}),
 "Mago":seq([0,2500,5000,10000,20000,40000,80000,160000,300000,450000],{12:750000,14:1100000,20:1950000}),
 "Ladrón":seq([0,1200,2500,5000,10000,20000,40000,80000,160000,280000],{12:520000,14:760000,20:1500000}),
 "Druida":seq([0,2065,4125,7751,12501,20001,40001,60001,90001,150001],{12:300001,14:1500001}),
 "Asesino":seq([0,1501,3001,6001,12001,24001,48001,96001,192001,332001],{12:612001,14:902001}),
 "Bardo":seq([0,2501,5001,10001,20001,40001,80001,160001,310001,460001],{12:760001,14:1060001,20:1960001}),
 "Elfo":seq([0,4000,8000,16000,32000,65000,130000,200000,400000,600000]),
 "Elfo Oscuro":seq([0,4065,8125,16251,32501,65001,130001,200001,400001,600001]),
 "Semielfo":seq([0,2035,4065,8125,16251,32501,65001,130001,260001,400001],{15:960001}),
 "Halfling":seq([0,2000,4000,8000,16000,32000,65000,120000]),
 "Gnomo":seq([0,2001,4001,8001,17501,35001,70001,140001,280001,400001])}
XP_A["Explorador"]=dict(XP_A["Guerrero"])  # documento v4: Guerrero y Explorador comparten columna
# nombre: (dado, nivel máx, PG fijos desde nivel, PG fijos por nivel)
HD_A={"Clérigo":(6,20,10,1),"Elfo":(6,10,10,2),"Enano":(8,12,10,3),"Explorador":(8,20,10,2),"Guerrero":(8,20,10,2),"Halfling":(6,8,0,0),
 "Ladrón":(4,20,10,2),"Mago":(4,20,10,1),"Paladín":(8,20,10,3),"Asesino":(4,15,11,2),"Bárbaro":(8,15,10,2),"Bardo":(6,20,10,2),
 "Druida":(6,14,11,2),"Elfo Oscuro":(6,10,10,2),"Gnomo":(6,8,0,0),"Semielfo":(6,15,10,2),"Semiorco":(8,12,10,3)}
REQ_A={"Clérigo":req(sab=10),"Elfo":req(int=9,fue=9),"Enano":req(con=9),"Explorador":req(fue=12,con=12,sab=12),"Guerrero":REQ0,"Halfling":req(des=9,con=9),
 "Ladrón":req(des=10),"Mago":req(int=12),"Paladín":req(fue=12,sab=12,car=12),"Asesino":req(des=12,int=12),"Bárbaro":req(fue=12,con=12),
 "Bardo":req(fue=12,int=12,car=15),"Druida":req(sab=12,car=15),"Elfo Oscuro":req(int=9,fue=9),"Gnomo":req(int=9,con=9),"Semielfo":req(fue=9,int=9),"Semiorco":req(fue=12,con=12)}
PRIM_A={"Clérigo":"sab","Elfo":"int","Enano":"fue","Explorador":"fue","Guerrero":"fue","Halfling":"des","Ladrón":"des","Mago":"int","Paladín":"fue","Asesino":"des",
 "Bárbaro":"fue","Bardo":"car","Druida":"sab","Elfo Oscuro":"int","Gnomo":"int","Semielfo":"fue","Semiorco":"fue"}
ARM_NOTE={}
EXTRA_A={"Druida":"Recibe +2 a las salvaciones contra ataques de fuego o electricidad.","Elfo":"Inmune a la parálisis de los necrófagos.",
 "Semielfo":"Recibe +4 a las salvaciones contra parálisis."}
A_WEAPONS = {"Clérigo": "Solo armas contundentes (martillos, mazas, hondas…); las de filo cortante están prohibidas", "Elfo": "Cualquiera (prefiere arcos largos y armas ligeras)",
  "Enano": "Cualquiera adecuada a su tamaño; sin armas grandes de dos manos ni arcos largos", "Explorador": "Cualquiera (prefiere arcos largos y espadas ligeras)", "Guerrero": "Cualquiera",
  "Halfling": "Sin armas grandes de dos manos; las de tamaño medio (espada larga) a dos manos", "Ladrón": "Cualquiera", "Mago": "Solo armas pequeñas (dagas, cuchillos, bastones, ballestas ligeras, arcos cortos)",
  "Paladín": "Sin restricciones", "Bárbaro": "Todas salvo ballestas (prefiere espadas y hachas)", "Druida": "Cualquiera (prefiere bastones, cimitarras, hoces, hondas y dagas)", "Semiorco": "Cualquiera"}
A_ALIGN = {"Druida": "Neutral", "Clérigo": "El de su deidad (o de todas las de un mismo alineamiento)"}
# Aventuras: tablas (PX, BA, TS, conjuros, PG) leídas del PDF -> tools/data/classes_aventuras.json (tools/classes_aventuras_pdf.py)
CLS_A = json.load(open(os.path.join(ROOT, "tools", "data", "classes_aventuras.json"), encoding="utf-8"))
# nombre: (DG, requisitos, característica principal, lista de conjuros, tipo, nota, armaduras/armas según el manual)
META_A = {
 "Clérigo": (6, req(sab=10), "sab", "clerigo", "divine", "Sacerdote guerrero. Expulsa no muertos.", "Cualquier armadura; solo armas contundentes (la prohibición de filo cortante del juego original se ha mantenido)."),
 "Elfo": (6, req(int=12, des=13), "int", "mago", "arcane", "Combina las habilidades de mago y guerrero (clase y raza). Usa la tabla de conjuros del mago hasta nivel 5 de conjuro.", "Cualquier arma o armadura (los conjuros se lanzan sin armadura pesada por costumbre)."),
 "Enano": (8, req(con=9), "fue", None, "", "Guerrero enano (clase y raza).", "No pueden usar armas grandes de dos manos ni arcos largos."),
 "Explorador": (8, req(fue=12, des=9, sab=12), "fue", None, "", "Guerrero especializado en la naturaleza.", "Cualquier armadura pero no escudo (el Narrador no debería permitir armadura completa o de placas); cualquier arma."),
 "Guerrero": (8, REQ0, "fue", None, "", "Combatiente por excelencia.", "Cualquier arma y armadura."),
 "Halfling": (6, req(des=9, con=9), "des", None, "", "Mediano: ladrón/guerrero (clase y raza).", "Sin armas grandes de dos manos; las medianas (espada larga) a dos manos. Armadura adecuada a su tamaño."),
 "Ladrón": (4, req(des=10), "des", None, "", "Especialista en sigilo, trampas y cerraduras.", "Armadura no más pesada que cuero, sin escudos; cualquier arma."),
 "Mago": (4, req(int=12), "int", "mago", "arcane", "Lanzador de conjuros arcanos.", "Sin armadura ni escudo; solo armas pequeñas."),
 "Paladín": (8, req(fue=12, sab=12, car=12), "fue", "clerigo", "divine", "Guerrero sagrado. Lanza conjuros de clérigo desde el nivel 9; imposición de manos, expulsión de no muertos, detectar el mal y aura de protección. Dona el 20 % del tesoro a la caridad.", "Sin restricciones de armas ni armaduras."),
 "Asesino": (4, req(fue=12, des=12, int=12), "des", None, "", "Clase avanzada: maestros del disfraz y la infiltración.", "Armadura no más pesada que cuero (puede usar escudos); cualquier arma."),
 "Bárbaro": (8, req(fue=14, con=14, des=12), "fue", None, "", "Clase avanzada.", "Cualquier arma; prefieren escudos y armaduras ligeras (cuero tachonado, corazas ligeras); las armaduras completas o cotas de mallas pesadas penalizan su estilo."),
 "Bardo": (6, req(fue=12, int=12, car=15), "car", None, "", "Clase avanzada.", "Cualquier arma; armaduras hasta la cota de escamas; sin escudos."),
 "Druida": (6, req(sab=12, car=15), "sab", "druida", "divine", "Clase avanzada.", "Solo armaduras de cuero y cuero tachonado; escudos solo de madera; cualquier arma (prefieren bastones, cimitarras, hoces, hondas y dagas)."),
 "Elfo Oscuro": (6, req(fue=9, des=9, int=10, car=10), "int", "mago", "arcane", "Clase avanzada. Lanza conjuros de mago/elfo hasta el nivel 3 de conjuro.", ""),
 "Gnomo": (6, req(con=9, des=9), "con", None, "", "Clase avanzada.", "Sin armas grandes de dos manos ni arcos largos; cualquier armadura adecuada a su tamaño."),
 "Semielfo": (6, req(des=10, int=10, car=10), "des", None, "", "Clase avanzada.", "Pueden portar escudos; no usan armas pesadas."),
 "Semiorco": (8, req(fue=12, con=12), "fue", None, "", "Clase avanzada.", ""),
}
for name, (hd, rq, prim, slk, casting, note, armtxt) in META_A.items():
    c = CLS_A[name]; maxl = c["maxLevel"]; fromlv, fixed = c["hpFixedFrom"], c["hpFixed"]
    pr = prog0()
    for r in pr:
        l = r["level"]
        if l > maxl: continue
        r["xp"] = c["xp"][l-1]; r["ba"] = c["ba"][l-1]; r["thac0"] = 19 - c["ba"][l-1]
        sv = next((x for x in c["saves"] if x[0] <= l <= x[1]), c["saves"][-1]); r["saves"] = sv[2:7]
        sl = next((x for x in c["slots"] if x[0] == l), None)
        if sl: r["slots"] = pad(sl[1:])
    rs = ", ".join(f"{AN[k]} {v}" for k, v in rq.items() if v) or "Ninguno"
    d = f"<p>{note}</p><p><b>Requisitos:</b> {rs}. <b>Dado de golpe:</b> 1d{hd}. <b>Nivel máximo:</b> {maxl}.</p>"
    if armtxt: d += f"<p><b>Armas y armaduras:</b> {armtxt}</p>"
    if fixed: d += f"<p><b>PG a nivel alto:</b> desde el nivel {fromlv} no se tira dado ni se suma CON: +{fixed} PG fijos por nivel acumulativos según la tabla ({', '.join('+' + str(x) for x in c['dgIncs'][:4])}…).</p>"
    else: d += "<p><b>PG:</b> un dado de golpe por nivel hasta el nivel máximo.</p>"
    if name in EXTRA_A: d += f"<p>{EXTRA_A[name]}</p>"
    if name == "Guerrero": d += "<p><em>Regla opcional del manual: elevar el dado de golpe del guerrero a 1d10.</em></p>"
    if name == "Druida": d += "<p><em>La tabla de PX del manual salta de 300.001 (nivel 12) a 750.001 (nivel 13) y 1.500.001 (nivel 14), tal como está impresa.</em></p>"
    if name == "Mago": d += "<p><em>El manual imprime «6+» en el BA del nivel 18: se interpreta como +6.</em></p>"
    ar = ARM_NOTE.get(name, "")
    add("aventuras-clases", A, "class", name, {"description": d, "hitDie": hd, "primaryAbility": prim, "requirements": rq, "casting": casting, "armorText": armtxt, "weaponText": A_WEAPONS.get(name, ""), "alignmentText": A_ALIGN.get(name, ""),
      "xpIncrement": 0, "maxLevel": maxl, "hpFixedFrom": fromlv, "hpFixed": fixed, "progression": pr, "secondary": False})

# ---- Crónicas ----
XP_C={"war":[0,2001,4001,8501,17001,34001,68001,136001,272001,500001,750001,1000001],"cle":[0,2251,5001,9001,18001,35001,70001,140001,300001,425001,650001,900001],
 "lad":[0,1251,2501,6001,12001,24001,48001,80001,120001,175001,325001,450001],"mag":[0,2601,5201,10401,20801,42501,85001,170001,340001,500001,750001,1000001],
 "bardo":[0,1501,3251,7501,15001,30001,60001,120001,240001,450001,625001,800001],"mistico":[0,1751,4001,8501,20001,40001,80001,160001,325001,550001,750001,1250001],
 "pal":[0,2701,5501,12001,24001,48001,95001,180001,360001,700001,1000001,1300001]}
INC_C={"war":250000,"cle":250000,"lad":125000,"mag":250000,"pal":300000,"bardo":175000,"mistico":250000}
def xp_c(g,l): return XP_C[g][l-1] if l<=12 else XP_C[g][11]+(l-12)*INC_C[g]
# Crónicas: tablas de PX/BA/DG (tools/data/classes_cronicas_raw.json) y de conjuros (spell_tables_cronicas_raw.json) leídas del PDF
RAW_C = json.load(open(os.path.join(ROOT, "tools", "data", "classes_cronicas_raw.json"), encoding="utf-8"))
SPT_C = json.load(open(os.path.join(ROOT, "tools", "data", "spell_tables_cronicas_raw.json"), encoding="utf-8"))
def num_c(s_): return int(s_.replace(".", "").replace("+", ""))
# nombre: (característica principal, alineamiento, armas, armaduras, tabla de conjuros, tipo)
META_C = {
 "Asesino": ("des", "Cualquiera no bueno", "Cualquiera", "Armadura de cuero acolchado, endurecido o tachonado", None, ""),
 "Bárbaro": ("con", "Cualquiera", "Cualquiera", "Cualquiera", None, ""),
 "Bardo": ("car", "Cualquiera", "Arcos, bastón, cachiporra, cerbatana, cimitarra, daga, dardos, espada corta, espada larga, hacha de mano, jabalina, lanza, martillos", "Armaduras de cuero, armadura de anillas, camisote de mallas, cota de escamas, armadura laminada y peto de coraza", None, ""),
 "Caballero": ("car", "Cualquiera", "Cualquiera salvo las prohibidas por su código de conducta", "Cualquiera", None, ""),
 "Clérigo": ("sab", "Cualquiera", "Bastón, cachiporra, garrote, honda, lucero del alba, martillo de guerra, martillo ligero, maza", "Cualquiera", "clerigo", "divine"),
 "Druida": ("sab", "Cualquiera neutral", "Arcos, bastón, cimitarra, daga, espada corta, espada larga, garrote, guadaña, hacha de mano, honda, hoz, martillos, maza, lanza", "Solo armaduras de cuero", "clerigo", "divine"),
 "Explorador": ("fue", "Cualquiera", "Cualquiera", "Armaduras de cuero, armadura de anillas, armadura de varillas, cota de escamas, cota de mallas y peto de coraza", None, ""),
 "Guerrero": ("fue", "Cualquiera", "Cualquiera", "Cualquiera", None, ""),
 "Ilusionista": ("int", "Cualquiera", "Bastón, daga, dardo y garrote", "Ninguna", "ilusionista", "arcane"),
 "Ladrón": ("des", "Cualquiera", "Cualquiera", "Armadura de cuero acolchado, endurecido o tachonado", None, ""),
 "Mago": ("int", "Cualquiera", "Bastón, daga, dardo y garrote", "Ninguna", "mago", "arcane"),
 "Místico": ("con", "Cualquiera", "Cualquiera salvo arcos, ballestas y armas muy pesadas a dos manos (espada bastarda, espada a dos manos, hacha de batalla, lanza de caballería, martillo de guerra, tridente y pica)", "Ninguna", None, ""),
 "Paladín": ("car", "Legal bueno", "Cualquiera", "Cualquiera", None, ""),
}

# ---- Crónicas: armaduras prohibidas por clase (texto "Armaduras" de cada clase en el manual) ----
def _allowed(armor_text, name, slot):
    t = armor_text.lower(); n = name.lower()
    if t.startswith("cualquiera"): return True
    if t.startswith("ninguna"): return False
    if slot != "body": return None                       # el manual no restringe escudos ni yelmos salvo "Ninguna"
    keys = [("cuero", "cuero"), ("anillas", "anillas"), ("varillas", "varillas"), ("escamas", "escamas"), ("camisote", "camisote"), ("laminada", "laminada"), ("peto", "peto"), ("cota de mallas", "cota de mallas")]
    return any(k in t and w in n for k, w in keys)
for _d in packs["cronicas-armaduras"]:
    _bad = []
    for _cls, _m in META_C.items():
        _ok = _allowed(_m[3], _d["name"], _d["system"].get("slot", "body"))
        if _ok is False: _bad.append(_cls)
    _d["system"]["forbidden"] = ", ".join(_bad)
MISTICO_T = [("1", 11, "1d4", "—", 12), ("2", 12, "1d6", "—", 12), ("3", 12, "1d6", "—", 14), ("4", 13, "1d8", "—", 14), ("5", 13, "1d8", "—", 14), ("6", 13, "1d8", "1d4", 16),
 ("7", 14, "1d10", "1d4", 16), ("8", 14, "1d10", "1d4", 16), ("9", 14, "1d10", "1d6", 16), ("10", 14, "1d10", "1d6", 18), ("11", 15, "1d10", "1d6", 18), ("12", 15, "1d10", "1d6", 18), ("13+", 15, "1d10", "1d6", 18)]
for name, (cp, ali, wtxt, atxt, tab, casting) in META_C.items():
    rows = RAW_C[name]; hd = int(rows[0][3].split("d")[1]); inc = num_c(rows[12][0])
    xp = [num_c(r[0]) for r in rows[:12]]; ba = [num_c(r[2]) for r in rows[:12]]
    fixed_from = next((i + 1 for i, r in enumerate(rows[:12]) if i > 0 and "d" not in r[3]), 13); fixed = num_c(rows[fixed_from - 1][3]) if fixed_from <= 12 else 0
    pr = prog0()
    for r in pr:
        l = r["level"]; r["ba"] = ba[min(l, 12) - 1]; r["xp"] = xp[l - 1] if l <= 12 else xp[11] + (l - 12) * inc
        if tab:
            t = next((x for x in SPT_C[tab] if int(x[0]) == l), None)
            if t: r["cantrips"], r["slots"] = int(t[1]), pad([int(x) for x in t[2:]])
    d = (f"<p><b>Característica primaria:</b> {AN[cp]}. <b>Dado de golpe:</b> 1d{hd}. <b>Alineamiento:</b> {ali}.</p>"
         f"<p><b>Armas:</b> {wtxt}.</p><p><b>Armaduras:</b> {atxt}.</p>"
         f"<p><b>PG:</b> 1d{hd} por nivel hasta el nivel {fixed_from - 1}; niveles {fixed_from}-12: +{fixed} PG fijos; a partir del 13 no aumentan dados ni PG ni BA. <b>PX:</b> +{fmt(inc)} por nivel desde el nivel 13.</p>")
    if casting: d += "<p>Conjuros por nivel según la tabla de la clase (los de nivel 0 son trucos).</p>"
    if name == "Místico":
        for r in pr: r["ac"] = MISTICO_T[min(r["level"], 13) - 1][1]   # CA sin armadura por nivel
        d += ("<p><b>Combate sin armas</b></p><table><tr><th>Nivel</th><th>CA</th><th>Ataque principal</th><th>Ataque secundario</th><th>Movimiento</th></tr>"
              + "".join(f"<tr><td>{a_}</td><td>{b_}</td><td>{c_}</td><td>{e_}</td><td>{f_} m</td></tr>" for a_, b_, c_, e_, f_ in MISTICO_T) + "</table>")
    if name == "Paladín": d += "<p><em>Sin tabla de conjuros: sus poderes son facultades de clase (aura divina de protección, imposición de manos, castigar el mal y expulsión de muertos vivientes).</em></p>"
    add("cronicas-clases", C, "class", name, {"description": d, "hitDie": hd, "primaryAbility": cp, "requirements": REQ0, "casting": casting, "armorText": atxt, "weaponText": wtxt, "alignmentText": ali,
      "xpIncrement": inc, "maxLevel": 0, "hpFixedFrom": fixed_from, "hpFixed": fixed, "progression": pr, "secondary": False, "acTable": name == "Místico"})

from species_data import SP
for n,mods,mv,size,lang,vida,pred,feats,sit,acn in SP:
    d=f"<p><b>Velocidad:</b> {mv} m. <b>Tamaño:</b> {size}.</p><p><b>Idiomas iniciales:</b> {lang}.</p><p><b>Esperanza de vida:</b> {vida}</p><p><b>Clases predilectas:</b> {pred}</p>"
    add("cronicas-especies",C,"species",n,{"description":d,"abilityMods":{**REQ0,**mods},"size":size,"movement":mv,"languages":lang,
      "features":[{"name":a_,"description":b_} for a_,b_ in feats],"acNoArmor":acn,"situational":[{"label":l,"value":v,"applies":ap} for l,v,ap in sit]})

# ================= CONJUROS: fichas extraídas de los PDF oficiales (tools/spells_from_pdf.py) =================
import re, unicodedata
from spell_formula import formula as spell_formula
from bestiary_data import OSR, ELEM_A, ELEM_A_SIZES, D20, GIG, GOL, ELEM_C
SMALL = {"de","del","la","las","los","el","y","en","a","o","con","contra","por","un","u","al","sin","e","ni"}
def title(n):
    n = re.sub(r"\s*/\s*", " / ", n.strip())
    def w(tok, first):
        if re.fullmatch(r"[IVX]+", tok) or (tok.isupper() and len(tok) > 1) or tok.startswith("("): return tok
        t = tok.lower(); return t if (t in SMALL and not first) else t[:1].upper() + t[1:]
    out = []
    for part in re.split(r"( / )", n):
        out.append(part if part == " / " else " ".join(w(t, i == 0) for i, t in enumerate(part.split(" "))))
    return "".join(out)
CLASS_LABEL = {"mago": "Mago", "ilusionista": "Ilusionista", "clerigo": "Clérigo", "druida": "Druida"}
def sentence(t): return (t[:1].upper() + t[1:]) if t else t
def pdf_spells(game):
    data = json.load(open(os.path.join(ROOT, "tools", "data", f"spells_{'aventuras' if game == 'A' else 'cronicas'}.json"), encoding="utf-8"))
    recs = []
    for r in data:
        if game == "A": recs.append({"name": r["name"], "cls": r["cls"], "level": r["level"], "range": r["range"], "duration": r["duration"], "body": r["body"], "stats": {}})
        else:
            for cls, lvl in r["levels"]: recs.append({"name": r["name"], "cls": cls, "level": lvl, "range": r["stats"].get("Alcance", ""), "duration": r["stats"].get("Duración", ""), "body": r["body"], "stats": r["stats"]})
    return recs
def build_spells(game, pack, rs):
    packs[pack] = []; merged = {}
    for r in pdf_spells(game):
        nm = title(r["name"]); typ = "arcane" if r["cls"] in ("mago", "ilusionista") else "divine"
        key = (re.sub(r"\s+", " ", nm.lower()), r["level"], typ)
        m = merged.setdefault(key, {"name": nm, "r": r, "classes": []}); lab = CLASS_LABEL[r["cls"]]
        if game == "A" and r["cls"] == "mago": lab = "Mago, Elfo"
        if lab not in m["classes"]: m["classes"].append(lab)
    from collections import Counter
    cnt = Counter(k[0] for k in merged)        # mismo nombre con distinto nivel/tradición -> se distingue por clases
    for (n, lvl, typ), m in sorted(merged.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        r = m["r"]; st = r["stats"]; classes = ", ".join(m["classes"])
        shown = f"{m['name']} ({classes})" if cnt[n] > 1 else m["name"]
        extra = []
        if st.get("Componentes"): extra.append(f"<b>Componentes:</b> {st['Componentes']}.")
        if st.get("RC"): extra.append(f"<b>Resistencia a conjuros:</b> {st['RC']}.")
        body = f"<p>{r['body']}</p>" + (f"<p>{' '.join(extra)}</p>" if extra else "")
        tl = st.get("TL", ""); cast = (f"{tl} asalto" + ("s" if tl not in ("1", "") and tl.isdigit() else "")) if tl.isdigit() else tl
        save = sentence(st["TS"]) if st.get("TS") else ("TS contra conjuros (ver texto)" if re.search(r"tirada de salvaci[oó]n", r["body"], re.I) else "")
        sysd = {"description": body, "level": lvl, "school": "", "castingTime": cast, "range": sentence(r["range"]), "duration": sentence(r["duration"]), "save": save, "type": typ,
                "classes": classes, "formula": spell_formula(r["body"]), "prepared": 0, "used": 0}
        add(pack, rs, "spell", shown, sysd, seed=f"{pack}:{m['name']}:{lvl}:{typ}")
    return len(packs[pack])
print("conjuros desde PDF:", {"aventuras": build_spells("A", "aventuras-conjuros", A), "cronicas": build_spells("C", "cronicas-conjuros", C)})

# ================= BESTIARIOS (actores) =================
actors = {}
# Efectos que acompañan al daño de un ataque («1d6 + veneno», «1d10 + parálisis»): (patrón, nombre, tipo de daño, salvación en Aventuras, en Crónicas)
EFECTOS = [(r"veneno(?! paraliz)", "Veneno", "Veneno", "veneno", "con"), (r"par[aá]lisis|paraliz", "Parálisis", "", "paralisis", "con"),
           (r"fuego|llamas", "Fuego", "Fuego", "", ""), (r"[aá]cido", "Ácido", "Ácido", "", ""), (r"\bfr[ií]o|hielo", "Frío", "Frío", "", ""), (r"electricidad|rayo", "Electricidad", "Electricidad", "", "")]
def efectos_de(rs, dmg, props):
    """Lee la nota de un ataque y devuelve los efectos añadidos (sistema.extras). Solo reconoce lo que el manual nombra."""
    txt = re.sub(r"<[^>]+>", "", props or "")
    rest = txt.replace(dmg, "", 1) if dmg and dmg != "0" else txt
    extra_dice = re.findall(r"\b\d+d\d+(?:[+-]\d+)?", rest)
    out = []
    for pat, label, typ, s_osr, s_d20 in EFECTOS:
        if not re.search(pat, txt, re.I): continue
        save = s_osr if rs == A else s_d20
        out.append({"label": label, "damage": "", "type": typ, "save": save, "onSave": "negates" if save else "", "effect": ""})
    if out and extra_dice: out[0]["damage"] = extra_dice[0]
    return out

def add_actor(pack, rs, name, system, attacks, desc_special, img_name, notes=""):
    aid = mkid(f"{pack}:{name}"); items = []
    for i, (an, dmg, props) in enumerate(attacks):
        iid = mkid(f"{pack}:{name}:atq:{i}:{an}")
        items.append({"_id": iid, "name": an, "type": "weapon", "img": icon_for("weapon", an, "", "")[0], "system": {"ruleset": rs, "description": p(props or an), "quantity": 1, "weight": 0, "ve": 0, "cost": 0,
            "damage": dmg, "bonus": 0, "ranged": False, "thrown": False, "range": "", "equipped": True, "crit": "", "size": "", "damageType": "", "properties": props, "extras": efectos_de(rs, dmg, props)},
            "effects": [], "folder": None, "sort": (i + 1) * 100000, "ownership": {"default": 0}, "flags": {}, "_stats": {"systemId": SYS, "systemVersion": "0.7.0", "coreVersion": "13"}, "_key": f"!actors.items!{aid}.{iid}"})
    system = {"ruleset": rs, **system, "special": desc_special, "notes": notes}
    actors.setdefault(pack, []).append({"_id": aid, "name": name, "type": "npc", "img": icon_for("monster", img_name, "", "")[0], "system": system, "items": items, "effects": [], "folder": None, "sort": 0,
        "prototypeToken": {"name": name, "actorLink": False, "disposition": -1, "displayName": 20, "displayBars": 20, "bar1": {"attribute": "hp"}}, "ownership": {"default": 0}, "flags": {},
        "_stats": {"systemId": SYS, "systemVersion": "0.7.0", "coreVersion": "13"}, "_key": f"!actors!{aid}"})
GS = [[12,13,14,15,16],[10,11,12,13,14],[8,9,10,9,12],[6,7,8,7,10],[4,5,6,5,8],[4,4,5,4,7],[3,3,4,4,6]]
def gsave(l): return GS[0 if l<=3 else 1 if l<=6 else 2 if l<=9 else 3 if l<=12 else 4 if l<=15 else 5 if l<=18 else 6]
SK = ["veneno","varitas","paralisis","aliento","conjuros"]
def fmtb(b): return f"+{b}" if b > 0 else (str(b) if b else "")
NOTE_A = "<p><em>Fuente: bestiario de Aventuras en la Marca del Este (Caja Roja). La CA se muestra descendente; la CA ascendente equivalente es 19 − CA.</em></p>"
def osr_actor(name, ca, dg, bon, hp, atq, ba, mv, mvt, tsl, ml, vt, al, px, esp, extra=""):
    sv = dict(zip(SK, gsave(tsl)))
    notes = NOTE_A + extra
    add_actor("aventuras-bestiario", A, name, {"hd": {"count": dg, "faces": 8, "bonus": bon}, "hp": {"value": hp, "max": hp}, "ac": {"value": ca, "alt": f"{19-ca}"}, "ba": ba, "attackBonus": 0,
        "movement": mv, "movementText": mvt or "—", "saves": sv, "saveText": f"G{tsl}", "saveCat": "F", "morale": ml, "treasure": vt, "alignment": al, "xp": px,
        "count": "", "size": "", "intelligence": "", "kind": ""}, atq, p(esp), name, notes)
import bestiary_aventuras
for e in bestiary_aventuras.monsters():
    notes = NOTE_A + e["extra"] + (f"<p><b>Ficha del manual:</b> {e['stat']}</p>" if e["stat"] else "")
    add_actor("aventuras-bestiario", A, e["name"], {"hd": {"count": e["dg"], "faces": e["faces"], "bonus": e["bon"]}, "hp": {"value": e["hp"], "max": e["hp"]}, "ac": {"value": e["ca"], "alt": f"{19-e['ca']}"},
        "ba": e["ba"], "attackBonus": 0, "movement": e["mv"], "movementText": e["mvt"] or "—", "saves": e["saves"], "saveText": e["saveText"], "saveCat": "F", "morale": min(e["ml"], 12), "treasure": e["vt"],
        "alignment": e["al"], "xp": e["px"], "count": "", "size": "", "intelligence": "", "kind": ""}, e["atq"], bestiary_aventuras.P(e["desc"]), e["name"], notes)
NOTE_C = "<p><em>Fuente: bestiario de Crónicas de la Marca del Este. BA = nº de DG; las salvaciones suman los DG.</em></p>"
def d20_actor(name, num, size, dg, faces, mv, mvt, ca, atq, esp, sv, inte, al, kind, ml, vt, px, extra=""):
    hp = max(1, round(dg * (faces + 1) / 2))
    add_actor("cronicas-bestiario", C, name, {"hd": {"count": dg, "faces": faces, "bonus": 0}, "hp": {"value": hp, "max": hp}, "ac": {"value": ca, "alt": ""}, "ba": dg, "attackBonus": 0,
        "movement": mv, "movementText": mvt or "—", "saveText": {"F":"Físicas","M":"Mentales","FM":"Físicas y mentales","N":"Ninguna"}[sv] if sv else "", "saveCat": sv or "N", "morale": ml, "treasure": vt, "alignment": al, "xp": px,
        "count": num, "size": size, "intelligence": inte, "kind": kind}, atq, p(esp), name, NOTE_C + extra)
import bestiary_cronicas
for e in bestiary_cronicas.monsters():
    notes = NOTE_C + e["extra"]
    special = (f"<p><b>Especial:</b> {e['esp']}</p>" if e["esp"] and e["esp"].lower() not in ("nada", "ninguno") else "") + bestiary_cronicas.P(e["desc"])
    add_actor("cronicas-bestiario", C, e["name"], {"hd": {"count": e["dg"], "faces": e["faces"], "bonus": 0}, "hp": {"value": e["hp"], "max": e["hp"]}, "ac": {"value": e["ca"], "alt": ""}, "ba": e["dg"], "attackBonus": 0,
        "movement": e["mv"], "movementText": e["mvt"] or "—", "saveText": {"F": "Físicas", "M": "Mentales", "FM": "Físicas y mentales", "N": "Ninguna"}[e["sal"]], "saveCat": e["sal"], "morale": min(e["ml"], 12), "treasure": e["vt"],
        "alignment": e["al"], "xp": e["px"], "count": e["num"], "size": e["size"], "intelligence": e["inte"], "kind": e["kind"]}, e["atq"], special, e["name"], notes)


# ================= RASGOS Y HABILIDADES (clases y especies) =================
import class_features_manual
CF = json.load(open(os.path.join(ROOT, "tools", "data", "class_features.json"), encoding="utf-8"))
def _norm(x): return re.sub(r"\s+", " ", x.lower().strip())
FLEVEL = {  # (juego, clase, habilidad) -> nivel en que se obtiene (según el texto del manual); el resto, nivel 1
 ("cronicas","Bárbaro","Aguante"):6, ("cronicas","Bárbaro","Furia desatada"):4, ("cronicas","Bárbaro","Llamada ancestral"):10,
 ("cronicas","Bardo","Fascinar"):4, ("cronicas","Bardo","Infundir valor"):9,
 ("cronicas","Caballero","Arrojo"):3, ("cronicas","Caballero","Desmoralizar"):5, ("cronicas","Caballero","Dominio del campo de batalla"):8, ("cronicas","Caballero","Llamada a las armas"):10,
 ("cronicas","Druida","Forma salvaje"):6, ("cronicas","Druida","Resistencia a los elementos"):2, ("cronicas","Druida","Zancada de la floresta"):3,
 ("cronicas","Explorador","Enemigo usual"):6, ("cronicas","Guerrero","Ataque extra"):10, ("cronicas","Guerrero","Maestría en combate"):4, ("cronicas","Ladrón","Ataque furtivo"):4,
 ("cronicas","Místico","Caída ralentizada"):4, ("cronicas","Místico","Curación rápida"):7, ("cronicas","Místico","Enlentecimiento vital"):6, ("cronicas","Místico","Esquivar proyectiles"):2,
 ("cronicas","Místico","Impacto letal"):10, ("cronicas","Místico","Mente preclara"):9, ("cronicas","Místico","Puño de hierro"):3,
 ("cronicas","Paladín","Aura de coraje"):6, ("cronicas","Paladín","Castigar el mal"):9, ("cronicas","Paladín","Curación divina"):12, ("cronicas","Paladín","Expulsar muertos vivientes"):3, ("cronicas","Paladín","Montura divina"):4,
 ("aventuras","Gnomo","Ilusionista"):5, ("aventuras","Gnomo","Familiar"):8, ("aventuras","Asesino","Entrada en el gremio de asesinos"):13,
 ("aventuras","Explorador","Compañero animal"):8, ("aventuras","Guerrero","Ataques adicionales"):5,
 ("aventuras","Paladín","Expulsar muertos vivientes"):3, ("aventuras","Paladín","Conjuros de clérigo"):9,
 ("aventuras","Bárbaro","Doble ataque"):8, ("aventuras","Druida","Identificar naturaleza"):3, ("aventuras","Druida","Forma animal"):7,
 ("aventuras","Druida","Inmunidad a encantamientos de la naturaleza"):8, ("aventuras","Druida","Aprendices"):9,
 ("aventuras","Semiorco","Furia incontrolada"):5, ("aventuras","Semiorco","Ataque extra"):9,
}
def flevel(game, cls, name):
    base = re.sub(r"\s*\([A-ZÁÉÍÓÚ]{3}\)$", "", name)
    return FLEVEL.get((game, cls, base), 1)
def feature_pack(game, rs):
    pack = f"{game}-rasgos"; packs[pack] = []
    cls_names = [d["name"] for d in packs[f"{game}-clases"]]
    def hh(paras): return "".join(f"<p>{t}</p>" for t in paras)
    pdf = {_norm(k): v for k, v in CF[game].items()}
    for cn in cls_names:
        feats = []
        manual = class_features_manual.A_MANUAL.get(cn) if game == "aventuras" else None
        pf = {_norm(f["name"]): f for f in pdf.get(_norm(cn), [])}
        if manual:
            for n, txt in manual:
                feats.append((n, f"<p>{txt}</p>" if txt else hh(pf[_norm(n)]["paras"])))
            if cn in ("Semiorco",): pass
        else:
            for f in pdf.get(_norm(cn), []):
                if re.match(r"(Reglas opcionales|Progresión de conjuros)", f["name"]): continue
                feats.append((f["name"], hh(f["paras"])))
        if game == "aventuras":
            for n, txt in class_features_manual.A_EXTRA.get(cn, []):
                if _norm(n) not in {_norm(x[0]) for x in feats}: feats.append((n, f"<p>{txt}</p>"))
        for n, d in feats:
            nm = f"{n} ({cn})"
            add(pack, rs, "feature", nm, {"description": d, "source": f"Clase: {cn}", "level": flevel(game, cn, n)}, seed=f"{pack}:clase:{cn}:{n}")
    if game == "cronicas":
        for sp in packs["cronicas-especies"]:
            for f in sp["system"].get("features", []):
                add(pack, rs, "feature", f"{f['name']} ({sp['name']})", {"description": f"<p>{f['description']}</p>", "source": f"Especie: {sp['name']}", "level": 1}, seed=f"{pack}:especie:{sp['name']}:{f['name']}")
    return len(packs[pack])
print("rasgos:", {"aventuras": feature_pack("aventuras", A), "cronicas": feature_pack("cronicas", C)})
# Las clases y especies llevan también sus rasgos dentro (así una copia personalizada es autosuficiente)
for _g in ("aventuras", "cronicas"):
    _by = {}
    for _d in packs[f"{_g}-rasgos"]: _by.setdefault(_d["system"]["source"], []).append(_d)
    for _kind, _pk, _pre in (("class", f"{_g}-clases", "Clase: "), ("species", f"{_g}-especies", "Especie: ")):
        for _d in packs.get(_pk, []):
            _d["system"]["features"] = [{"name": re.sub(r"\s*\([^)]*\)\s*$", "", f["name"]), "description": f["system"]["description"], "level": f["system"]["level"]}
                                      for f in sorted(_by.get(_pre + _d["name"], []), key=lambda x: (x["system"]["level"], x["name"]))]

LAB2={"suplemento-conjuros":"Suplemento: Conjuros","suplemento-poderes":"Suplemento: Poderes psiónicos","suplemento-rasgos":"Suplemento: Rasgos y habilidades","suplemento-maestria":"Suplemento: Maestría en armas","suplemento-clases":"Suplemento: Clases","suplemento-bestiario":"Suplemento: Bestiario","suplemento-armas":"Suplemento: Armas","suplemento-armaduras":"Suplemento: Armaduras","suplemento-equipo":"Suplemento: Equipo","suplemento-objetos-magicos":"Suplemento: Objetos mágicos","suplemento-tablas":"Suplemento: Tablas aleatorias","suplemento-escenas":"Suplemento: Escenas","suplemento-diarios":"Suplemento: Diarios","suplemento-lore":"Suplemento: Lore de Valion","macros":"Macros","bestiario":"Bestiario","armas":"Armas","armaduras":"Armaduras","equipo":"Equipo","transporte":"Transporte y servicios","conjuros":"Conjuros","objetos-magicos":"Objetos mágicos","clases":"Clases","especies":"Especies","tablas":"Tablas aleatorias","rasgos":"Rasgos y habilidades"}
# ================= TABLAS ALEATORIAS (RollTable) =================
import tables_data
tables = {}
def _tbl(pack, game, name, formula, desc, rows, linked=None):
    tid = mkid(f"{pack}:{name}")
    mf = {"aventuras": "Aventuras en la Marca del Este (Caja Roja)", "estelar": "Aventuras en la Marca Estelar"}.get(game, "Crónicas de la Marca")
    results = []
    for i, (lo, hi, text) in enumerate(rows):
        rid = mkid(f"{pack}:{name}:{i}")
        r = {"_id": rid, "type": "text", "name": text, "text": text, "img": "icons/svg/d20-black.svg", "description": "", "documentUuid": None, "weight": hi - lo + 1, "range": [lo, hi],
             "drawn": False, "flags": {}, "_stats": {"systemId": SYS, "systemVersion": "0.9.0", "coreVersion": "13"}, "_key": f"!tables.results!{tid}.{rid}"}
        if linked:
            ipack, iname, img = linked[i]
            r.update({"type": "document", "documentUuid": f"Compendium.{SYS}.{ipack}.Item.{mkid(ipack + ':' + iname)}", "img": img})
        results.append(r)
    tables.setdefault(pack, []).append({"_id": tid, "name": name, "img": "icons/svg/d20-grey.svg", "description": f"<p>{desc}</p><p><em>Fuente: {mf}.</em></p>", "results": results,
        "formula": formula, "replacement": True, "displayRoll": True, "folder": None, "sort": 0, "ownership": {"default": 0}, "flags": {},
        "_stats": {"systemId": SYS, "systemVersion": "0.9.0", "coreVersion": "13"}, "_key": f"!tables!{tid}"})
for game, rs in (("aventuras", "aventuras"), ("cronicas", "cronicas")):
    tp = f"{game}-tablas"
    for t in tables_data.tablas(game):
        _tbl(tp, game, t["name"], t["formula"], t["desc"], t["rows"])
    ip = f"{game}-objetos-magicos"
    def sel(pred, title, desc):
        its = [i for i in packs[ip] if pred(i["name"])]
        n = len(its)
        _tbl(tp, game, title, f"1d{n}", desc, [(k + 1, k + 1, it["name"]) for k, it in enumerate(its)], [(ip, it["name"], it["img"]) for it in its])
    sel(lambda n: n.startswith("Arma "), "Armas mágicas (aleatoria)", "Arma mágica al azar del compendio (una entrada por tipo; todas con la misma probabilidad).")
    sel(lambda n: n.startswith("Armadura +") or n.startswith("Escudo +"), "Armaduras y escudos mágicos (aleatoria)", "Armadura o escudo mágico al azar del compendio.")
    sel(lambda n: n.startswith("Anillo"), "Anillos mágicos (aleatoria)", "Anillo mágico al azar del compendio.")
    sel(lambda n: n.startswith("Varita"), "Varitas mágicas (aleatoria)", "Varita mágica al azar del compendio.")
    sel(lambda n: n.startswith("Cetro") or n.startswith("Bastón"), "Cetros y bastones (aleatoria)", "Cetro o bastón mágico al azar del compendio.")
    mar = {r[0] for r in magic_data.maravillosos(game)}
    sel(lambda n: n in mar, "Objetos maravillosos (aleatoria)", "Objeto maravilloso al azar del compendio.")
    sel(lambda n: n.startswith("Poción"), "Pociones (aleatoria)", "Poción al azar del compendio.")
    sel(lambda n: n.startswith("Pergamino"), "Pergaminos (aleatoria)", "Pergamino al azar del compendio (tipo según el nivel del conjuro inscrito).")

# ================= LA MARCA ESTELAR =================
import estelar_packs
estelar_packs.build(add, add_actor, p, packs, actors)
import estelar_tablas
_rg = {i["name"]: i for i in packs["estelar-rasgos"]}
for _n, _f, _d, _rows, _lk in estelar_tablas.tablas():
    _tbl("estelar-tablas", "estelar", _n, _f, _d, _rows, [("estelar-rasgos", t, _rg[t]["img"]) for _, _, t in _rows] if _lk else None)
for _n, _tr, _pa, _ac, _vm, _ca, _kg, _pe in estelar_tablas.VEHICULOS:
    add("estelar-transporte", "estelar", "equipment", _n, {"description": p(f"<b>Tripulación:</b> {_tr} · <b>Pasajeros:</b> {_pa} · <b>Aceleración:</b> {_ac} UA/día · <b>Velocidad máxima:</b> {_vm} UA/día · <b>Carga:</b> {fmt(_kg)} kg · <b>CA:</b> {_ca} · <b>Puntos estructurales:</b> {_pe}")
        + p("1 punto estructural equivale a 5 puntos de vida normales; a 0 PE el vehículo queda destruido."), "quantity": 1, "weight": 0, "ve": 0, "cost": "", "equipped": False, "acBonus": 0, "saveBonus": 0})
for _n, _t in estelar_tablas.ARMAS_VEHICULO:
    add("estelar-transporte", "estelar", "equipment", _n, {"description": p(_t), "quantity": 1, "weight": 0, "ve": 0, "cost": "", "equipped": False, "acBonus": 0, "saveBonus": 0})

import suplemento_packs
import gen_mastery_js; gen_mastery_js.write()   # module/mastery-data.mjs
suplemento_packs.build(globals())
scenes = {}; journals = {}
import suplemento_mapa
suplemento_mapa.build(globals())
import supl_inventor
supl_inventor.build(globals())
import supl_modulos
supl_modulos.build(globals())
import supl_cajaverde
supl_cajaverde.build(globals())
import supl_lore
supl_lore.build(globals())
macros = {}
import macros_packs
macros_packs.build(globals())

if os.path.isdir(OUT): shutil.rmtree(OUT)
for pack,docs in packs.items():
    os.makedirs(os.path.join(OUT,pack))
    for doc in docs:
        json.dump(doc,open(os.path.join(OUT,pack,f"{doc['name'].replace('/','-').replace(' ','_')}.{doc['_id']}.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
for pack,docs in actors.items():
    os.makedirs(os.path.join(OUT,pack))
    for doc in docs:
        json.dump(doc,open(os.path.join(OUT,pack,f"{doc['name'].replace('/','-').replace(' ','_').replace('(','').replace(')','')}.{doc['_id']}.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
for pack,docs in tables.items():
    os.makedirs(os.path.join(OUT,pack))
    for doc in docs:
        json.dump(doc,open(os.path.join(OUT,pack,f"{doc['name'].replace('/','-').replace(' ','_').replace('(','').replace(')','').replace(':','').replace('%','')}.{doc['_id']}.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
for _dd in (scenes, journals, macros):
    for pack,docs in _dd.items():
        os.makedirs(os.path.join(OUT,pack))
        for doc in docs:
            json.dump(doc,open(os.path.join(OUT,pack,f"{doc['name'].replace('/','-').replace(' ','_').replace(':','')}.{doc['_id']}.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump([{"name":k,"label":LAB2[k.split("-",1)[1]],"type":"Actor" if k in actors else "RollTable" if k in tables else "Scene" if k in scenes else "Macro" if k in macros else "JournalEntry" if k in journals else "Item","path":f"packs/{k}","system":SYS} for k in sorted(list(packs)+list(actors)+list(tables)+list(scenes)+list(journals)+list(macros))],
          open(os.path.join(ROOT,"tools","packs-manifest.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print({k:len(v) for k,v in {**packs,**actors,**tables,**scenes,**journals,**macros}.items()})
# system.json: lista de compendios y carpetas por juego (Foundry v13 «packFolders»)
_sj = os.path.join(ROOT, "system.json"); _sys = json.load(open(_sj, encoding="utf-8"))
_man = json.load(open(os.path.join(ROOT, "tools", "packs-manifest.json"), encoding="utf-8"))
_sys["packs"] = _man
_GAMES = [("aventuras", "Aventuras en la Marca del Este", "#8a2a22"), ("cronicas", "Crónicas de la Marca", "#3f5f7a"), ("estelar", "La Marca Estelar", "#18a9a0")]
_sys["packFolders"] = [{"name": n, "sorting": "m", "color": c, "packs": [m["name"] for m in _man if m["name"].startswith(g + "-")]} for g, n, c in _GAMES]
open(_sj, "w", encoding="utf-8").write(json.dumps(_sys, ensure_ascii=False, indent=2) + "\n")

# nombres de fichero seguros en Windows (el repositorio se clona en cualquier sistema)
import re as _re2
for _d in os.listdir(OUT):
    _dp = os.path.join(OUT, _d)
    if not os.path.isdir(_dp): continue
    for _f in os.listdir(_dp):
        _n = _re2.sub(r'[:*?"<>|]', "", _f)
        if _n != _f: os.replace(os.path.join(_dp, _f), os.path.join(_dp, _n))
