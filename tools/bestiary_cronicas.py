# -*- coding: utf-8 -*-
"""Bestiario de Crónicas de la Marca (cap. 11) listo para generate_packs.py.
Fuentes: tools/data/bestiary_cronicas.json (fichas "Número de criaturas: …" leídas del PDF con bestiary_cronicas_pdf.py)
         + las tablas en columnas (animales comunes, arañas, osos, dragones, elementales, gigantes, gólems), transcritas aquí."""
import json, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
JSON = json.load(open(os.path.join(ROOT, "data", "bestiary_cronicas.json"), encoding="utf-8"))

AL = {"LB": "Legal bueno (LB)", "LN": "Legal neutral (LN)", "LM": "Legal maligno (LM)", "NB": "Neutral bueno (NB)", "N": "Neutral (N)", "NM": "Neutral maligno (NM)",
      "CB": "Caótico bueno (CB)", "CN": "Caótico neutral (CN)", "CM": "Caótico maligno (CM)"}
SAVE = {"F": "F", "M": "M", "F y M": "FM", "FM": "FM", "N": "N"}

def num(s, default=0):
    m = re.search(r"\d[\d.]*", (s or "").replace(" ", ""))
    return int(m.group().replace(".", "")) if m else default

def parse_dg(t, name=""):
    t = (t or "").strip()
    m = re.match(r"(\d+)\s*\(d(\d+)\)", t)
    if m: return int(m.group(1)), int(m.group(2))
    m = re.match(r"\(d(\d+)\)", t)
    if m: return 2, int(m.group(1))            # Zombi: el manual omite el número (PX 10 = 2 DG)
    return 0, 8                                  # "1 PG"

def parse_atq(t):
    t = re.sub(r"\s+", " ", t or "")
    out = []
    for piece in re.split(r",\s*(?![^()]*\))| o (?![^()]*\))| y (?![^()]*\))", t):
        piece = piece.strip()
        if not piece: continue
        m = re.match(r"^(\d+)\s+(.*)$", piece)
        n, rest = (m.group(1), m.group(2)) if m else ("", piece)
        m = re.match(r"^(.*?)\s*\((.*)\)\s*$", rest)
        name, par = (m.group(1).strip(), m.group(2).strip()) if m else (rest, "")
        dm = re.match(r"\d+d\d+(?:[+-]\d+)?|^d\d+$", par)
        dmg = ("1" + dm.group(0) if dm.group(0).startswith("d") else dm.group(0)) if dm else "0"
        note = [f"×{n} por asalto"] if n and n != "1" else []
        if par and (not dm or par != dm.group(0)): note.append(par)
        if re.fullmatch(r"arma|ataque con arma", name): name = "Arma"; note.append("daño según el arma")
        out.append((name[:1].upper() + name[1:], dmg, "; ".join(note)))
    return out or [("Ataque", "0", t)]

def P(txt):
    txt = (txt or "").strip()
    return f"<p>{txt}</p>" if txt else ""

# --- el texto extraído mezcla las tablas de grupo con la descripción de la criatura que las precede: se recorta aquí ---
CUT = [(r"\s*La Marca del Este es un escenario.*$", ""), (r"\s*Animales comunes Bajo.*$", ""), (r"\s*Arañas Pequeña Mediana.*$", ""), (r"\s*Dragón Los dragones son.*$", ""),
       (r"\s*Los elementales son criaturas mágicas.*$", ""), (r"\s*Gigantes Los gigantes son.*?entorpezca el movimiento\.", ""), (r"^\s*Colinas Piedra Escarcha.*?Valor PX( [\d.]+)+", ""),
       (r"\s*Gólem Los golems.*$", ""), (r"\s*Oso Todo aventurero.*$", ""), (r"\s*Negro Pardo Polar Cavernas.*$", ""), (r"\s*Tabla de muertos vivientes.*$", ""),
       (r"\s*Elemental Agua Aire.*$", "")]
def clean(desc):
    for pat, rep in CUT: desc = re.sub(pat, rep, desc, flags=re.S)
    return desc.strip()

def entry(name, num_, size, dg, faces, mv, mvt, ca, atq, esp, sal, inte, al, kind, ml, vt, px, desc="", extra="", hp=None, bonus=0):
    hp = hp if hp is not None else (max(1, round(dg * (faces + 1) / 2)) if dg else 1)
    return dict(name=name, num=num_, size=size, dg=dg, faces=faces, mv=mv, mvt=mvt, ca=ca, atq=atq, esp=esp, sal=SAVE.get(sal, "F"), inte=inte, al=AL.get(al, al), kind=kind, ml=ml, vt=vt, px=px, desc=desc, extra=extra, hp=hp)

def monsters():
    out, seen = [], set()
    for m in JSON:
        if m["name"] == "Hidra": continue
        dg, faces = parse_dg(m.get("DG"), m["name"])
        ex = ""
        if m["name"] == "Zombi": ex = "<p><em>El manual omite el número de DG del zombi (“DG: (d8)”): se han usado 2, que es lo que corresponde a sus 10 PX.</em></p>"
        if m["name"] == "Moho amarillo": ex = "<p><em>DG: 1 PG según el manual.</em></p>"
        mv = m.get("Movimiento", "")
        out.append(entry(m["name"], m.get("Número de criaturas", ""), (m.get("Tamaño", "") or "").capitalize(), dg, faces, num(mv), mv, num(m.get("CA")), parse_atq(m.get("Ataques")),
                         m.get("Especial", ""), m.get("Salvación", "F"), (m.get("Inteligencia", "") or "").capitalize(), m.get("Alineamiento", ""), m.get("Tipo", ""), num(m.get("Moral")),
                         m.get("Valor de tesoro", ""), num(m.get("Valor PX")), clean(m["desc"]), ex, hp=1 if not dg else None))
    # ---- Hidra (5 a 12 cabezas) ----
    h = [x for x in JSON if x["name"] == "Hidra"][0]
    vts = "5/6/6/7/8/8/9/9".split("/"); pxs = [140, 210, 315, 450, 700, 1050, 1300, 1600]
    for k, cab in enumerate(range(5, 13)):
        out.append(entry(f"Hidra de {cab} cabezas", "1", "Grande", cab, 8, 6, "6 metros, 3 metros nadando", 10 + cab, [("Mordisco", "1d10", f"×{cab} por asalto (una por cabeza)")], "infravisión", "F", "Baja", "N", "bestia mágica", 11, vts[k], pxs[k],
                         clean(h["desc"]), "<p><em>Una cabeza por cada DG; pierde una cabeza por cada 8 puntos de daño recibidos. CA = 10 + 1 por cabeza.</em></p>"))
    # ---- Animales comunes (tabla) ----
    AN = [("Águila", "1-2", "35 metros volando", 35, 1, 6, 14, "Garras (1d2)", "1d2", "Visión aguda, visión a grandes distancias"), ("Búho", "1", "20 metros volando", 20, 1, 6, 14, "Garras (1d2)", "1d2", "Visión aguda, oído superior"),
          ("Comadreja", "1-4", "10 metros", 10, 1, 4, 13, "Ninguno relevante", "0", "Olfato superior, movimiento silencioso, esconderse"), ("Cuervo", "1-8", "20 metros volando", 20, 1, 2, 14, "Ninguno relevante", "0", "Visión aguda, capacidad de hablar"),
          ("Gato", "1-4", "10 metros", 10, 1, 4, 14, "Ninguno relevante", "0", "Visión nocturna, movimiento silencioso, oído superior, esconderse"), ("Sapo", "1-6", "10 metros", 10, 1, 4, 16, "Ninguno relevante", "0", "Visión periférica, saltar hasta 2 metros")]
    for n, c, mvt, mv, dg, f, ca, at, dmg, esp in AN:
        mls = {"Águila": 9, "Búho": 7, "Comadreja": 5, "Cuervo": 5, "Gato": 7, "Sapo": 5}[n]
        out.append(entry(n, c, "Pequeño", dg, f, mv, mvt, ca, [(at.split(" (")[0], dmg, "")], esp, "F", "Animal", "N", "animal", mls, "ninguno", 0,
                         "Animal común que los aventureros podrían adoptar como mascota o familiar (el manual sugiere usar estos datos como guía para otros animales comunes)."))
    # ---- Arañas ----
    AR = [("pequeña", "Pequeño", 1, 4, 3, "3 metros", 14, "Mordisco (d2)", "1d2", 7, 1, 9), ("mediana", "Mediano", 3, 8, 10, "10 metros", 15, "Mordisco (d6)", "1d6", 8, 2, 40), ("grande", "Grande", 5, 8, 12, "12 metros / 6 metros escalando", 16, "Mordisco (d8)", "1d8", 8, 2, 160)]
    vene = {"pequeña": "1d2 puntos de daño el primer asalto; el segundo, 1d2 puntos de daño y −1d2 de FUE durante 1d12 horas.", "mediana": "1d6 puntos de daño el primer asalto; el segundo, 1d4 de daño y parálisis durante 2d6 horas.",
            "grande": "1d10 puntos de daño el primer asalto; el segundo, 1d8 de daño y parálisis durante 3d6 horas."}
    for n, sz, dg, f, mv, mvt, ca, at, dmg, ml, vt, px in AR:
        out.append(entry(f"Araña {n}", "2-5", sz, dg, f, mv, mvt, ca, [("Mordisco", dmg, "veneno")], "Veneno", "F", "Animal", "N", "animal", ml, str(vt), px,
                         "Las arañas aguardan pacientes tejiendo redes con las que atrapar a sus víctimas. Suelen habitar lugares sombríos y oscuros y no les agrada el fuego ni la luz intensa. El veneno se inocula con cada ataque con éxito (TS de CON): " + vene[n]))
    # ---- Osos ----
    OS = [("negro", 4, 1, 12, 14, "1d4", "1d6", "Abrazo de oso", 7, 4, 110, "Se distingue por su espeso pelo oscuro. No es agresivo salvo que lo acorralen o amenacen a sus cachorros: entonces ataca hasta la muerte (moral 12)."),
          ("pardo", 5, 1, 12, 14, "1d4", "1d8", "Abrazo de oso", 10, 5, 270, "Habita bosques y montañas. Más agresivo que el negro y muy territorial."),
          ("polar", 6, 1, 12, 14, "1d6", "1d10", "Abrazo de oso", 8, 6, 450, "Piel blanca y enormes zarpas para caminar sobre la nieve; experto nadador. Hay ejemplares de más de 2 m."),
          ("de las cavernas", 7, 1, 12, 15, "2d4", "2d6", "Abrazo de oso, rastrear", 9, 7, 750, "El más feroz: unos 4 m de altura y pelaje marrón oscuro. Vive en cavernas y parajes olvidados; olfato infalible.")]
    for n, dg, _, mv, ca, g, b, esp, ml, vt, px, d in OS:
        out.append(entry(f"Oso {n}", "1-4" if n == "negro" else "1-2", "Grande", dg, 10, mv, "12 metros", ca, [("Garras", g, "×2 por asalto"), ("Mordisco", b, "")], esp, "F", "Básica", "N", "animal", ml, str(vt), px,
                         "Si el oso alcanza a su víctima con las dos garras, la abraza (ataque de presa) y le causa 2d8 puntos de daño adicionales ese asalto y los siguientes; la víctima necesita un ataque de presa con éxito para escapar. " + d))
    # ---- Dragones ----
    DR = [("blanco", 14, 19, "2d6", "2d8", "1d6", "3d6", "Arma de aliento, conjuros, inmunidad al frío, bruma gélida", "Alta", "CM", 8, 7400, "Regiones frías", "10%", "Cono de frío de 24 × 9 m; 14d6"),
          ("negro", 16, 21, "2d6", "2d8", "1d8", "3d6", "Arma de aliento, conjuros, inmunidad al ácido, respirar bajo el agua, crear y corromper agua", "Superior", "CM", 8, 8100, "Lagunas y pantanos", "20%", "Escupitajo ácido de 20 × 1 m; 16d6"),
          ("verde", 16, 22, "3d4", "1d12", "1d6", "3d6", "Arma de aliento, conjuros, inmunidad al veneno, respirar bajo el agua", "Superior", "LM", 9, 9600, "Selvas, bosques", "30%", "Nube de vapor venenoso de 15 × 12 m; 16d6"),
          ("azul", 18, 22, "3d4", "1d12", "1d8", "3d6", "Arma de aliento, conjuros, inmunidad a la electricidad, crear y corromper agua", "Superior", "LM", 9, 13800, "Desiertos, páramos y llanuras", "40%", "Rayo eléctrico de 15 × 2 m; 18d8"),
          ("rojo", 22, 24, "2d8", "2d10", "1d10", "4d6", "Arma de aliento, conjuros, inmunidad al fuego, resistencia a conjuros 3", "Genio", "CM", 10, 20500, "Montañas, colinas", "50%", "Cono de fuego de 30 × 10 m; 22d10"),
          ("dorado", 22, 24, "2d8", "2d10", "1d8", "4d6", "Arma de aliento, conjuros, resistencia a conjuros 5, respirar bajo el agua, polimorfarse", "Genio", "LB", 10, 22000, "Cualquier lugar", "100%", "Cono de plasma de 30 × 10 m; 22d10")]
    for n, dg, ca, g, cola, ala, mor, esp, inte, al, ml, px, hab, com, aliento in DR:
        out.append(entry(f"Dragón {n}", "1", "Grande", dg, 12, 10, "10 metros, 50 metros volando, 20 metros nadando", ca, [("Garras", g, "×2 por asalto"), ("Cola", cola, ""), ("Ala", ala, ""), ("Mordisco", mor, "")], esp, "F y M", inte, al, "dragón", ml, "16", px,
                         "Los dragones adultos tienen 14 DG de base (más si son ancianos). Solo suman la mitad de sus DG al ataque (no el total); sí suman todos los DG en el resto de tiradas. Cada asalto pueden usar su aliento (hasta 3 veces/día) en lugar del resto de ataques; TS de DES para la mitad. "
                         "Son inmunes a conjuros de nivel 1 y 2 y a encantamientos, ilusiones y efectos de sueño o dominación. En letargo reciben +2 al ataque el primer asalto.",
                         f"<p><b>Hábitat:</b> {hab}. <b>Probabilidad de comunicación</b> (en una lengua distinta del dracónico): {com}. <b>Arma de aliento:</b> {aliento} de daño. BA del dragón: la mitad de sus DG ({dg // 2}).</p>"))
    # ---- Elementales ----
    EL = [("agua", "6 metros / 30 volando", 6, ("17", "19", "24"), ("2d6", "4d6", "5d8"), "", "Extinguir fuegos, remolino, zozobrar embarcación", ("40", "950", "7.700"),
           "Incapaz de desplazarse fuera de su elemento. Quien pelee contra él en el agua recibe 1d8 de daño adicional. Puede crear un remolino cada 10 minutos (1 asalto por 2 DG): daño 2d4/2d6/2d8 según tamaño (TS de DES) y TS de FUE para no ser engullido. Puede extinguir cualquier fuego a 3 m (incluso mágico, como disipar magia) y hacer zozobrar embarcaciones."),
          ("aire", "40 metros volando", 40, ("17", "19", "24"), ("2d4", "2d8", "2d10"), "", "Torbellino, regeneración 2, infravisión", ("30", "700", "5.700"),
           "Sus golpes infligen 1d8 de daño adicional a oponentes que vuelen. Puede convertirse en torbellino cada 10 minutos (1 asalto por DG): daño 2d4/2d6/2d8 según tamaño (TS de DES) y TS de FUE para no ser engullido y elevado. Regenera 2 PG por asalto."),
          ("fuego", "15 metros", 15, ("15", "18", "22"), ("1d4", "2d6", "2d8"), " + 2d6 fuego", "Toque abrasador, regeneración 2, infravisión", ("30", "650", "5.100"),
           "Incapaz de cruzar el agua; los ataques basados en agua le causan doble daño. Inflige 2d6 de daño adicional a criaturas sensibles al fuego. Regenera 2 PG por asalto."),
          ("tierra", "6 metros", 6, ("17", "19", "24"), ("2d4", "2d8", "2d10"), "", "Resbalar por la roca, regeneración 2, infravisión", ("22", "575", "4.600"),
           "Quien le combata en tierra recibe 1d8 de daño extra por cada ataque. Sobre suelo rocoso o arenoso se desliza hasta 10 m por asalto. Regenera 2 PG por asalto.")]
    tam = ("pequeño (8 DG)", "mediano (12 DG)", "grande (16 DG)")
    for n, mvt, mv, cas, dmgs, extra_d, esp, pxs, d in EL:
        for k, dg in enumerate((8, 12, 16)):
            out.append(entry(f"Elemental de {n} ({dg} DG)", "1-4", "Especial", dg, 8, mv, mvt, int(cas[k]), [("Golpetazo", dmgs[k], extra_d.strip(" +") and "más " + extra_d.strip(" +") or "")], esp, "F", "Básica", "N", "elemental", 10, ["1", "7", "9"][k],
                             int(pxs[k].replace(".", "")), f"Criatura extraplanar: solo las armas mágicas y los conjuros pueden dañarla. Elemental {tam[k]}. " + d))
    # ---- Gigantes ----
    GI = [("colinas", "1-10", 9, 17, "1d8", "2d8", "Visión en la oscuridad", "Baja", "CM", 8, 7, 400, "Hasta 4 m de altura; vive en bosques y montañas; muy brutos y poco inteligentes."),
          ("piedra", "1-8", 10, 24, "2d8", "2d6+6", "Visión en la oscuridad", "Media", "N", 9, 7, 1050, "Hasta 5 m; piel grisácea; a veces custodia sus cuevas con 1d4 osos."),
          ("escarcha", "2-8", 11, 20, "2d8", "4d6", "Inmunidad al frío, vulnerabilidad al fuego (doble daño), visión en la oscuridad", "Media", "CM", 9, 8, 1850, "6 m; piel blanca, a veces confundido con un yeti; vive en cumbres nevadas con osos polares y lobos."),
          ("fuego", "1-4", 12, 23, "2d8", "5d6", "Inmunidad al fuego, vulnerabilidad al frío (doble daño), visión en la oscuridad", "Media", "LM", 9, 9, 2250, "Hasta 7 m; piel rojiza y barbas negras que crepitan; fortalezas junto a volcanes con hidras o gárgolas."),
          ("nubes", "1-4", 14, 25, "2d8", "6d6", "Levitar, visión en la oscuridad", "Media", "Cualquiera", 10, 9, 5200, "8 m; piel azulada; irascible; construye sobre las cimas con halcones gigantes y lobos."),
          ("tormentas", "1-4", 17, 27, "2d8", "7d6", "Visión en la oscuridad, conjuros, inmunidad a la electricidad, predecir el tiempo, respiración acuática", "Alta", "CB", 10, 10, 11900, "Más de 9 m. Con tormenta cerca lanza un rayo cada cinco asaltos (daño = PG que le queden; TS de DES para la mitad). Inmune a conjuros que entorpezcan el movimiento.")]
    for n, c, dg, ca, pun, arma, esp, inte, al, ml, vt, px, d in GI:
        arm = [("Puñetazos", pun, "×2 por asalto, o"), ("Arma", arma, "o"), ("Lanzar roca", "3d6", "alcance base = DG en metros")]
        if n == "tormentas": arm.insert(2, ("Lanza larga", "5d6", "o"))
        out.append(entry(f"Gigante de las {n}" if n in ("colinas", "nubes", "tormentas") else (f"Gigante de la {n}" if n in ("piedra", "escarcha") else f"Gigante de {n}"), c, "Grande", dg, 8, 15, "15 metros", ca, arm, esp, "F", inte, al, "gigante", ml, str(vt), px,
                         "Todos los gigantes pueden lanzar enormes rocas (3d6 de daño; alcance base igual a sus DG en metros). " + d))
    # ---- Gólems ----
    GO = [("carne", 7, 9, 18, [("Puñetazos", "2d10", "×2 por asalto, o arma")], "Inmunidad a la magia", 5, 315, "Forjado con restos de cadáveres; a veces porta armas."),
          ("arcilla", 9, 9, 22, [("Golpetazo", "3d10", "")], "Inmunidad a la magia", 8, 1000, "De apariencia humana, modelado en arcilla de alfarero."),
          ("piedra", 12, 15, 26, [("Golpetazo", "4d10", "")], "Inmunidad a la magia, ralentizar oponente", 9, 2675, "Una vez cada dos asaltos ralentiza a sus oponentes como el conjuro de nivel 3."),
          ("hierro", 14, 15, 30, [("Golpetazo", "5d10", "")], "Inmunidad a la magia, arma de aliento", 10, 4800, "Estatua metálica amenazadora. Cada 7 asaltos exhala una nube venenosa de 3×3×3 m: TS de CON o inconsciencia 2d6 asaltos, más 2d12 de daño por veneno.")]
    for n, dg, mv, ca, atq, esp, vt, px, d in GO:
        out.append(entry(f"Gólem de {n}", "1-4", "Grande", dg, 10, mv, f"{mv} metros", ca, atq, esp, "F", "Ninguna", "N", "constructo", 12, str(vt), px,
                         "Constructo creado por poderosos conjuradores. Solo le afectan las armas mágicas; es inmune incluso a los conjuros más poderosos y a gases y venenos (el Narrador puede permitir efectos menores de conjuros que afecten a su material, p. ej. perder una acción). " + d))
    return out
