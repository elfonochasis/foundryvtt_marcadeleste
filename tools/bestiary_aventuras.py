# -*- coding: utf-8 -*-
"""Bestiario de Aventuras (Caja Roja) listo para generate_packs.py.
Fuentes: tools/data/bestiary_aventuras.json (fichas en línea leídas del PDF con bestiary_aventuras_pdf.py)
         + los grupos con tabla en columnas, transcritos aquí (dragones, elementales, grandes felinos, gigantes, gólems)."""
import json, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
JSON = json.load(open(os.path.join(ROOT, "data", "bestiary_aventuras.json"), encoding="utf-8"))
CLS = json.load(open(os.path.join(ROOT, "data", "classes_aventuras.json"), encoding="utf-8"))
SK = ["veneno", "varitas", "paralisis", "aliento", "conjuros"]
CLASS_OF = {"G": "Guerrero", "M": "Mago", "C": "Clérigo", "ELF": "Elfo"}

def saves_for(ts):
    """'G8' / 'ELF4' / 'M18' -> diccionario de salvaciones con la tabla de esa clase y nivel (Caja Roja)."""
    m = re.match(r"(ELF|G|M|C)\s*(\d+)", ts or "")
    letter, lvl = (m.group(1), int(m.group(2))) if m else ("G", 1)
    rows = CLS[CLASS_OF[letter]]["saves"]
    row = next((r for r in rows if r[0] <= lvl <= r[1]), rows[-1])
    return dict(zip(SK, row[2:7])), f"{letter}{lvl}"

def parse_num(s, default=0):
    m = re.search(r"-?\d+", (s or "").replace(".", ""))
    return int(m.group()) if m else default

def parse_dg(t):
    t = (t or "1").replace(" ", "")
    if t == "1/2": return 0, 0
    m = re.match(r"(\d+)([+-]\d+)?", t)
    return (int(m.group(1)), int(m.group(2) or 0)) if m else (1, 0)

def parse_atq(t):
    """'4 x tentáculos (1d6 cada uno) + especial' -> [(nombre, daño, nota)]. Lo que no encaja se deja en la nota del conjunto."""
    t = re.sub(r"\s+", " ", t or "")
    out = []
    for m in re.finditer(r"(?:(\d+)\s*x\s*)?([A-Za-zÁÉÍÓÚÜáéíóúüñ][A-Za-zÁÉÍÓÚÜáéíóúüñ ]*?)\s*\(([^)]*)\)", t):
        n, name, dmg = m.group(1), m.group(2).strip(), m.group(3).strip()
        if name.lower().startswith(("o ", "y ")): name = name.split(" ", 1)[1]
        name = re.sub(r"^(?:o|y|\+|,)\s+", "", name).strip()
        first = re.match(r"\d+d\d+(?:[+-]\d+)?(?:\s*[x×]\s*\d+)?|\d+", dmg)
        d = first.group().replace(" ", "") if first else "0"
        if not re.fullmatch(r"\d+d\d+(?:[+-]\d+)?", d): d = "0" if not re.fullmatch(r"\d+", d) else d
        note = []
        if n and n != "1": note.append(f"×{n} por asalto")
        if dmg != d: note.append(dmg)
        if d == "0" and dmg not in note: note.append(dmg)
        out.append((name[:1].upper() + name[1:], d, "; ".join(note)))
    return out or [("Ataque", "0", t)]

def money(v):
    v = (v or "").strip()
    return v if not v or not v[0].isdigit() or "mo" in v else v + " mo"

def entry(name, ca, dg, bon, hp, atq, ba, mv, mvt, ts, ml, vt, al, px, desc, extra="", faces=8, stat=""):
    sv, st = saves_for(ts)
    return dict(name=name, ca=ca, dg=dg, bon=bon, hp=hp, atq=atq, ba=ba, mv=mv, mvt=mvt, saves=sv, saveText=st, ml=ml, vt=money(vt), al=al, px=px, desc=desc, extra=extra, faces=faces, stat=stat)

def P(txt):
    txt = (txt or "").strip()
    return "".join(f"<p>{x.strip()}</p>" for x in re.split(r"(?<=[.!?])\s{2,}", txt) if x.strip()) or ""

NOMBRES = {"Lobos comunes": "Lobo común", "Lobos gigantes": "Lobo gigante", "Treant": "Treant", "Tiranosaurio Rex": "Tiranosaurio rex", "Doppelganger": "Doppelgänger"}

def monsters():
    out = []
    for m in JSON:
        n = NOMBRES.get(m["name"], m["name"])
        if n in ("Hidra", "Liche", "Ojo tirano", "Rata común"): continue            # fichas especiales (abajo)
        dg, bon = parse_dg(m["dgText"])
        hp = m["hpAvg"] or max(1, round(dg * 4.5 + bon))
        mv = parse_num(m["mv"]); mvt = re.sub(r"\s+", " ", m["mv"]).strip()
        mvt = re.sub(r"^(\d+)(?=,| |$)", r"\1 m", mvt) if mvt else mvt
        ml = parse_num(m["ml"], 0)
        e = entry(n, m["ca"] if m["ca"] is not None else 9, dg, bon, hp, parse_atq(m["atq"]), parse_num(m["ba"]), mv, mvt, m["ts"], ml, m["vt"], m["al"] or "", parse_num(m["px"]),
                  m["desc"], stat=m["stat"])
        if m["ca"] is None: e["extra"] += "<p><em>El manual no da CA (“-”): se ha usado 9 (sin armadura).</em></p>"
        if "/" in (m["ml"] or "") or "(" in (m["ml"] or ""): e["extra"] += f"<p><em>Moral según el manual: {m['ml']}.</em></p>"
        if dg == 0: e["extra"] += "<p><em>DG ½ en el manual: se usa el PG medio impreso.</em></p>"
        out.append(e)
    # ---- fichas especiales ----
    d = {x["name"]: x for x in JSON}
    r = d["Rata común"]
    out.append(entry("Rata común", 9, 0, 0, 1, parse_atq(r["atq"]), 0, 6, "6 m", "G1", 5, "", "Neutral", 2, r["desc"] or JSON[[x["name"] for x in JSON].index("Rata gigante")]["desc"], stat=r["stat"], extra="<p><em>DG: 1 pg según el manual.</em></p>"))
    h = d["Hidra"]; pxs = [175, 275, 450, 650, 900, 900, 1100, 1100]
    for k, cab in enumerate(range(5, 13)):
        out.append(entry(f"Hidra de {cab} cabezas", 5, cab, 0, cab * 8, [("Mordisco", "1d10", f"×{cab} por asalto")], min(cab - 1, 9), 36, "36 m", f"G{cab}", 11, "1.500 a 9.000 mo", "Caótico", pxs[k], h["desc"], stat=h["stat"],
                         extra="<p><em>El manual da un rango (5 a 12 cabezas, 8 PG por cabeza, BA de +4 a +9, TS de G5 a G12, VT 1.500 a 9.000 mo, PX 175/275/450/650/900/900/1.100/1.100): esta ficha es la variante de " + str(cab) + " cabezas; el BA se ha interpolado (nº de cabezas − 1, máx. +9). Pierde una cabeza por cada 8 PG recibidos.</em></p>"))
    li = d["Liche"]
    out.append(entry("Liche", 0, 9, 12, 44, [("Toque", "1d10", "TS contra parálisis o inmovilizado 1d100 días"), ("Conjuro", "0", "como mago de nivel 21+")], 10, 30, "30 m", "M18", 10, "80.000 mo (+15.000 por nivel superior al 20)", "Caótico", 10500, li["desc"], faces=6, stat=li["stat"],
                     extra="<p><em>Ficha de un liche de nivel 21 (9d6+12 PG, 10.500 PX) según la tabla del manual: nivel 22 = 9d6+13 / 11.750 PX, y así hasta el nivel 34 = 9d6+25 / 26.750 PX (+1 PG y +1.250 PX por nivel).</em></p>"))
    ot = d["Ojo tirano"]
    out.append(entry("Ojo tirano", 0, 11, 0, 52, [a for a in parse_atq(ot["atq"]) if a[0] != "Especial"] + [("Conjuros oculares", "0", "diez tentáculos oculares")], 10, 9, "9 m levitando", "G12", 12, "21.000", "Caótico", 5100, ot["desc"], stat=ot["stat"]))
    # ---- grupos con tabla en columnas ----
    # Dragones: (nombre, CA, DG, PG, ATQ, BA, TS, ML, VT, AL, PX, hábitat, letargo, comunicación, aliento, conjuros 1/2/3)
    DR = [("Blanco", 3, 6, 27, [("Garra", "1d4", "×2"), ("Mordedura", "2d8", "")], 5, "G6", 8, "6.000 mo", "Neutral", 725, "Regiones frías", 50, 10, "24 × 9 m; cono; frío", "3"),
          ("Negro", 2, 7, 31, [("Garra", "2d4+1", "×2"), ("Mordedura", "2d10", "")], 6, "G7", 8, "7.500 mo", "Caótico", 1250, "Lagunas y pantanos", 40, 20, "20 × 1 m; línea; ácido", "4"),
          ("Verde", 1, 8, 36, [("Garra", "1d6", "×2"), ("Mordedura", "3d8", "")], 7, "G8", 9, "9.000 mo", "Caótico", 1750, "Selvas, bosques", 30, 30, "15 × 12 m; nube; vapor de cloro", "3 / 3"),
          ("Azul", 0, 9, 40, [("Garra", "2d6+1", "×2"), ("Mordedura", "3d10", "")], 7, "G9", 9, "13.500 mo", "Neutral", 2300, "Desiertos, llanuras", 20, 40, "30 × 2 m; línea; rayos", "4 / 4"),
          ("Rojo", -1, 10, 45, [("Garra", "1d8", "×2"), ("Mordedura", "4d8", "")], 8, "G11", 10, "16.500 mo", "Caótico", 2300, "Montañas, colinas", 10, 50, "30 × 10 m; cono; fuego", "3 / 3 / 3"),
          ("Dorado", -2, 11, 49, [("Garra", "2d8", "×2"), ("Mordedura", "6d6", "")], 8, "G11", 10, "21.000 mo", "Legal", 2700, "Cualquier lugar", 5, 100, "30 × 10 m; cono; fuego", "4 / 4 / 4")]
    for n, ca, dg, hp, atq, ba, ts, ml, vt, al, px, hab, let, com, ali, sp in DR:
        ex = (f"<p><b>Hábitat:</b> {hab}. <b>Letargo:</b> {let}% (dormido: +2 al primer ataque). <b>Comunicación:</b> {com}%. <b>Aliento</b> (hasta 3 veces/día; daño = PG actuales del dragón; TS de aliento para la mitad): {ali}. "
              f"<b>Conjuros de mago por nivel (1/2/3):</b> {sp}. Los datos son de un dragón de tamaño medio: ±3 DG según edad (TS de {ts} a G19–G20 según la edad).</p>")
        out.append(entry(f"Dragón {n.lower()}", ca, dg, 0, hp, atq, ba, 9, "9 m, 24 volando", ts, ml, vt, al, px,
                         "Los dragones son criaturas ancianas, inteligentes y suspicaces que atesoran riquezas. Su aliento (hasta tres veces al día) causa tanto daño como PG tenga el dragón en ese momento. Tras el aliento tira 1d6: 1-3 garras y mandíbulas; 4-6 vuelve a lanzar el aliento.", extra=ex))
    # Elementales
    EL = [("aire", "40 m, 120 volando", "Quien tenga 2 DG o menos debe superar una TS contra muerte o es desintegrado; +1d8 de daño contra un oponente que vuele."),
          ("tierra", "20 m", "El oponente que luche en tierra recibe 1d8 de daño extra por cada ataque."),
          ("fuego", "40 m", "No cruza agua; el daño que recibe por agua es doble; +1d8 de daño contra criaturas de naturaleza fría o acuática."),
          ("agua", "20 m, 120 nadando", "No se desplaza fuera de su elemento; +1d8 de daño a quien pelee con él en el agua.")]
    for el, mvt, esp in EL:
        for dg, ca, dmg, pg, px in ((8, 2, "1d8", 36, 1200), (12, 0, "2d8", 54, 1900), (16, -2, "3d8", 72, 2300)):
            out.append(entry(f"Elemental de {el} ({dg} DG)", ca, dg, 0, pg, [("Golpetazo", dmg, "")], 7, parse_num(mvt), mvt, "G10", 10, "Ninguno", "Neutral", px,
                             f"Criatura extraplanaria de {el}: solo las armas mágicas y los conjuros pueden dañarla. {esp}"))
    # Grandes felinos
    FE = [("León", 6, 5, 0, 22, "1d6", "1d10", 4, 15, "G3", 9, "1.500 mo", 175, "Cazador por excelencia; se agrupa en manadas y detecta bien a los intrusos."),
          ("León montañés", 6, 3, 2, 15, "1d6", "1d8", 3, 15, "G4", 8, "800 mo", 50, "De costumbres como el león, pero más atrevido: puede encontrarse en mazmorras y cuevas subterráneas."),
          ("Pantera", 4, 4, 0, 18, "1d6", "1d8", 3, 20, "G2", 8, "1.100 mo", 75, "El felino más ágil. Habita junglas y sabanas y trepa a los árboles."),
          ("Tigre", 6, 6, 0, 27, "1d6", "2d6", 5, 15, "G3", 9, "2.000 mo", 275, "Su piel a rayas lo camufla: sorprende a sus presas con 1-4 en 1d6."),
          ("Dientes de sable", 6, 8, 0, 36, "1d8", "2d8", 6, 15, "G5", 10, "3.000 mo", 650, "El felino más grande. Escaso en número; habita tundras frías y páramos.")]
    for n, ca, dg, bon, hp, z, b, ba, mv, ts, ml, vt, px, d_ in FE:
        out.append(entry(n, ca, dg, bon, hp, [("Zarpa", z, "×2 por asalto"), ("Mordedura", b, "")], ba, mv, f"{mv} m", ts, ml, vt, "Neutral", px, d_))
    # Gigantes
    GI = [("de las colinas", 4, 8, 0, 36, "2d6", 7, "G8", 8, "6.000 mo", "Caótico", 650, "Mide hasta 4 m; vive en bosques y montañas, viste pieles y usa troncos como mazas y lanzas."),
          ("de piedra", 4, 9, 0, 40, "3d6", 7, "G9", 9, "9.000 mo", "Neutral", 900, "Hasta 5 m; piel grisácea; a veces custodia sus cuevas con 1d4 osos. Usa estalactitas como garrotes."),
          ("de la escarcha", 4, 10, 1, 46, "4d6", 8, "G10", 9, "11.000 mo", "Caótico", 1600, "Hasta 6 m; piel blanca y pieles de oso blanco; guardias de osos polares y lobos. Inmune al frío."),
          ("de fuego", 4, 11, 2, 51, "5d6", 9, "G11", 9, "14.000 mo", "Caótico", 1900, "Hasta 7 m; piel rojiza y barbas negras que crepitan; fortalezas junto a volcanes, guardias de hidras o gárgolas. Inmune al fuego."),
          ("de las nubes", 4, 13, 0, 57, "6d6", 9, "G12", 10, "24.000 mo", "Neutral", 2300, "Hasta 8 m; piel azulada, irascible; vive sobre las cimas con halcones gigantes y lobos."),
          ("de las tormentas", 2, 15, 0, 67, "8d6", 10, "G15", 10, "42.000 mo", "Legal", 3250, "Más de 9 m; piel de aleación de bronce. Con tormenta cerca lanza un rayo cada cinco asaltos (daño = sus PG restantes; TS contra conjuros para la mitad). Inmune a los rayos.")]
    for n, ca, dg, bon, hp, d6, ba, ts, ml, vt, al, px, d_ in GI:
        out.append(entry(f"Gigante {n}", ca, dg, bon, hp, [("Arma", d6, "especial (rayo)" if "tormentas" in n else ""), ("Roca arrojada", "3d6", "")], ba, 40, "40 m", ts, ml, vt, al, px,
                         "Los gigantes son humanoides colosales, bárbaros que desprecian a otras razas. Lanzan enormes rocas (3d6 PG). " + d_))
    # Gólems
    GO = [("de madera", 7, 2, 2, 12, [("Puño", "1d8", "")], 2, 40, "G2", 35, "Torpe: −1 a la iniciativa. Inmune al frío; −2 a las TS contra fuego; su atacante suma +1 al daño."),
          ("de carne", 2, 6, 0, 36, [("Golpetazo", "1d6", "×2; o arma")], 4, 40, "G4", 500, "Cuatro brazos: combate contra dos enemigos a la vez."),
          ("de ámbar", 6, 10, 0, 45, [("Garra", "2d6", "×2"), ("Mordisco", "2d10", "")], 8, 60, "G5", 1600, "Rastrea pistas y detecta criaturas invisibles a 20 m."),
          ("de bronce", 0, 20, 0, 90, [("Puño", "3d10", "+ especial")], 13, 80, "G10", 4300, "Su sangre es fuego líquido: +1d10 de daño por el calor a quien reciba su ataque (salvo resistencia al fuego); quien lo hiera con arma cortante hace TS de aliento o sufre 2d6. Inmune al fuego.")]
    for n, ca, dg, bon, hp, atq, ba, mv, ts, px, esp in GO:
        out.append(entry(f"Gólem {n}", ca, dg, bon, hp, atq, ba, mv, f"{mv} m", ts, 12, "Ninguno", "Neutral", px,
                         "Constructo creado por poderosos conjuradores. Solo le afectan las armas mágicas y los conjuros; inmune a dormir, hechizar monstruo y a gases y venenos. " + esp))
    return out
