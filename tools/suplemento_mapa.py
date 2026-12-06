"""Compendios «Suplemento» con el mapamundi de Valion (escena de hexágonos) y los diarios del mundo.

Fuente: «Mapamundi de Valion» (88×60 cm, hexágonos a todo color) y «Anexos del Mapamundi» (tablas de movimiento, calendario, leyenda, heráldica).
Escena:  aventuras-suplemento-escenas  · Diarios: aventuras-suplemento-diarios
"""
from suplemento_packs import norm  # noqa: F401  (misma carpeta)

IMG_W, IMG_H = 10394, 7087          # TIF original (300 ppp)
ESC = 1.1                            # factor de escena (Foundry exige cuadrícula >= 50 px)
H_ALTO = 290.44 / 6                  # alto del hexágono mediano (Hp) en el TIF: 48,41 px
SHIFT = (23.3, 1.0)                  # desfase del retículo Hp respecto a la esquina del TIF (medido)
H_KM = 20.78                         # distancia entre lados opuestos de un Hp (área 374 km²)


def _stats(): return {"systemId": "marca-del-este", "systemVersion": "0.15.0", "coreVersion": "13"}


def _tabla(cab, filas, cls=""):
    h = "".join(f"<th>{c}</th>" for c in cab)
    r = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>" for f in filas)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{r}</tbody></table>"


def escena(mkid):
    sid = mkid("aventuras-suplemento-escenas:Valion")
    w, h = round(IMG_W * ESC), round(IMG_H * ESC)
    return {"_id": sid, "name": "Mapamundi de Valion", "active": False, "navigation": False, "navOrder": 0, "navName": "Valion",
        "thumb": "systems/marca-del-este/assets/maps/valion-miniatura.webp",
        "background": {"src": "systems/marca-del-este/assets/maps/valion.webp", "anchorX": 0, "anchorY": 0, "offsetX": round(-SHIFT[0] * ESC, 2), "offsetY": round(-SHIFT[1] * ESC, 2),
                       "fit": "fill", "scaleX": 1, "scaleY": 1, "rotation": 0, "tint": "#ffffff", "alphaThreshold": 0},
        "foreground": None, "foregroundElevation": 20, "fog": {"exploration": False, "overlay": None, "colors": {"explored": None, "unexplored": None}},
        "width": w, "height": h, "padding": 0, "initial": {"x": w // 2, "y": h // 2, "scale": 0.1}, "backgroundColor": "#0b2a45",
        "grid": {"type": 4, "size": round(H_ALTO * ESC, 2), "style": "solidLines", "thickness": 1, "color": "#000000", "alpha": 0, "distance": H_KM, "units": "km"},
        "tokenVision": False, "environment": {"darknessLevel": 0, "darknessLevelLock": False, "globalLight": {"enabled": True, "alpha": 0.5, "bright": False, "color": None, "coloration": 1,
            "luminosity": 0, "saturation": 0, "contrast": 0, "shadows": 0, "darkness": {"min": 0, "max": 1}}, "cycle": False, "base": {"hue": 0, "intensity": 0, "luminosity": 0, "saturation": 0, "shadows": 0},
            "dark": {"hue": 0.7138888888888889, "intensity": 0, "luminosity": -0.25, "saturation": 0, "shadows": 0}},
        "drawings": [], "tokens": [], "lights": [], "notes": [], "sounds": [], "regions": [], "templates": [], "tiles": [], "walls": [],
        "playlist": None, "playlistSound": None, "journal": None, "journalEntryPage": None, "weather": "", "folder": None, "sort": 0,
        "ownership": {"default": 0}, "flags": {}, "_stats": _stats(), "_key": f"!scenes!{sid}"}


def _diario(mkid, nombre, paginas, orden):
    jid = mkid(f"aventuras-suplemento-diarios:{nombre}")
    pgs = []
    for i, (t, html) in enumerate(paginas):
        pid = mkid(f"aventuras-suplemento-diarios:{nombre}:{t}")
        pgs.append({"_id": pid, "name": t, "type": "text", "title": {"show": True, "level": 1}, "text": {"format": 1, "content": html}, "image": {}, "video": {"controls": True, "volume": 0.5},
                    "src": None, "system": {}, "sort": (i + 1) * 100000, "ownership": {"default": -1}, "flags": {}, "_stats": _stats(), "_key": f"!journal.pages!{jid}.{pid}"})
    return {"_id": jid, "name": nombre, "pages": pgs, "folder": None, "sort": orden * 100000, "ownership": {"default": 0}, "flags": {}, "categories": [],
            "_stats": _stats(), "_key": f"!journal!{jid}"}


MESES = [("Sibitum", "Trono de los Dioses"), ("Elunum", "Alumbrado de los Braseros"), ("Magratum", "El Arado y la Yunta"), ("Sunumum", "Ofrenda de las Primicias"),
         ("Tirum", "El Despertar"), ("Elulum", "Preparación del campo"), ("Kinunum", "Monte Sagrado"), ("Tamhirum", "Festival"), ("Nabrum", "Aparecen las nubes"),
         ("Mamitum", "Cosecha"), ("Kissum", "Madurez del Ternero"), ("Eburum", "Fiesta de Valion")]

ESCUDOS = [("La Marca del Este", "Calavera blanca sobre campo negro."), ("Esmeril", "Cabeza de unicornio blanca; campo partido en azul y verde."),
           ("La Marca del Oeste", "Árbol negro; campo partido en blanco y gris."), ("Visirtán", "Estrella blanca de cuatro puntas sobre campo verde."),
           ("Endo", "Fénix anaranjado sobre campo negro."), ("Neferu", "Sol sobre una pirámide, en amarillo y naranja."),
           ("Tierras Nómadas", "Caballo verde sobre campo blanco, con terreno verde en la punta."), ("Salmanasar", "Cabeza de Medusa sobre campo azul, con olas blancas en la punta."),
           ("Kang", "Dragón negro sobre campo rojo."), ("Ungoloz", "Águila negra con corona de laurel sobre campo rojo oscuro."),
           ("Reinos Enanos", "Espadas cruzadas sobre un yunque negro; campo gris y blanco.")]

LEYENDA = [
 ("Caminos", "Calzada, camino, senda, vado y ruta marítima."),
 ("Terreno", "Arrecife, costa, aguas costeras, alta mar, remolino, río, lago, iceberg, playa, pantano, desierto, pradera, estepa, taiga, tundra, cerro, colinas, quebradas, estribación montañosa, cordillera montañosa, cadena montañosa, pico, volcán, glaciar, meseta, dehesa, arboleda, bosque, bosque virgen, bosque frío, sabana, oasis, palmeral selva y jungla."),
 ("Localizaciones generales", "Menhir, túmulo, ruinas, mina, lugar peligroso, fortaleza, guardia, poblado, jardín en ruina, aceso, zigurat, enclave, templo, cueva, campo de batalla, pirata, coloso o estatua, árbol singular, atalaya, fuerte, torreón, bastión, paso fronterizo, castillo, aldea, pueblo, mansión, ciudad, puerto, metrópoli o capital, faro, torre de mago, campamento, molino, posada, monasterio y puente."),
 ("Imperio Cobra", "Ciudad cobra y fuerte."), ("Boreal", "Aldea, pueblo, pueblo iglú, sepulcro y palacio de hielo."),
 ("Dormunder y Scandia", "Pueblo, fortaleza, ciudad y capital; ciudad enana y ciudad elfa."), ("Neferu", "Poblado, ciudad, ruinas, templo, pirámide y esfinge."),
 ("Barambali", "Poblado, poblado, ciudad (capital) y templo."), ("Vankor", "Pueblo y ciudad."), ("Tierras Nómadas", "Pueblo."), ("Losang", "Pueblo, templo y ciudad (capital)."),
 ("Endo", "Puerta, templo y ciudad."), ("Visirtán", "Pueblo, ciudad, capital, templo y ciudad sagrada."),
 ("Selva de Bandaraji", "Pueblo, hacienda, ciudad, ciudad palacio, ciudad abandonada, capital y mausoleo."), ("Imperio Kang", "Pueblo, templo, ciudad y capital."),
]

TERRESTRE = [  # Hp/día, H/día: base | caminos | llanura | colina | montaña | bosque | desierto | pantano | jungla
 ("Elfo", [1, 4, 2, 6, 1, 4, 1, 3, 1, 2, 1, 3, 1, 3, 1, 2, 0.5, 1]), ("Enano - Halfling", [0.5, 2, 1, 3, 1, 2, 0.5, 1, 0.5, 1, 0.5, 1, 0.5, 1, 0.5, 1, 0.5, 1]),
 ("Humano", [0.5, 3, 1, 5, 1, 3, 0.5, 2, 0.5, 2, 0.5, 2, 0.5, 2, 0.5, 2, 0.5, 1]), ("Burro", [1, 6, 2, 9, 1, 6, 1, 4, 1, 3, 1, 4, 1, 4, 1, 3, 0.5, 2]),
 ("Caballo de monta", [3, 15, 4, 23, 3, 15, 2, 10, 1, 8, 2, 10, 2, 10, 1, 8, 1, 5]), ("Caballo de guerra", [1, 9, 2, 13, 1, 9, 1, 6, 1, 4, 1, 6, 1, 6, 1, 4, 0.5, 3]),
 ("Caballo percherón", [1, 8, 1, 11, 1, 8, 1, 5, 0.5, 4, 1, 5, 1, 5, 0.5, 4, 0.5, 3]), ("Carro", [1, 6, 1, 8, 1, 6, 0.5, 4, 0.5, 3, 0.5, 4, 0.5, 4, 0.5, 3, 0.5, 2]),
 ("Diligencia", [1, 6, 1, 9, 1, 6, 0.5, 4, 0.5, 3, 0.5, 4, 0.5, 4, 0.5, 3, 0.5, 2])]
CLIMA = ["2-4 Normal", "5 Sin viento", "6 Poco viento", "7 Brisa", "8 Leve brisa", "9 Leve viento", "10 Viento", "11 Ventisca", "12 Huracanado"]
MARITIMO = [  # nombre, propulsión, Hp/día, km, 9 valores por clima
 ("Balsa", "A remo", 1, 24, [1, 0, 0, 1, 1, 1, 2, 2, 3]), ("Velero grande", "A vela", 5, 120, [5, 2, 2, 3, 3, 7, 8, 10, 15]), ("Velero mercante", "A vela", 5, 120, [5, 2, 2, 3, 3, 7, 8, 10, 15]),
 ("Velero pequeño", "A vela", 6, 144, [6, 2, 2, 3, 4, 8, 9, 12, 18]), ("Bote de río", "A remo", 2, 48, [2, 1, 1, 1, 1, 3, 3, 4, 6]), ("Bote de vela", "A vela", 5, 120, [5, 2, 2, 3, 3, 7, 8, 10, 15]),
 ("Bote salvavidas", "A remo", 1, 24, [1, 0, 0, 1, 1, 1, 2, 2, 3]), ("Canoa", "A remo", 2, 48, [2, 1, 1, 1, 1, 3, 3, 4, 6]),
 ("Drakkar", "A vela", 6, 144, [6, 2, 2, 3, 4, 8, 9, 12, 18]), ("Drakkar", "A remo", 3, 72, [3, 1, 1, 2, 2, 4, 5, 6, 9]),
 ("Galera de guerra", "A vela", 5, 120, [5, 2, 2, 3, 3, 7, 8, 10, 15]), ("Galera de guerra", "A remo", 2, 48, [2, 1, 1, 1, 1, 3, 3, 4, 6]),
 ("Galera grande", "A vela", 5, 120, [5, 2, 2, 3, 3, 7, 8, 10, 15]), ("Galera grande", "A remo", 3, 72, [3, 1, 1, 2, 2, 4, 5, 6, 9]),
 ("Galera pequeña", "A vela", 6, 144, [6, 2, 2, 3, 4, 8, 9, 12, 18]), ("Galera pequeña", "A remo", 3, 72, [3, 1, 1, 2, 2, 4, 5, 6, 9])]


def _n(x): return str(x).replace(".", ",")


def diarios(mkid):
    out = []
    # 1. El mapamundi y sus escalas
    esc = (
        "<p>El mapamundi de Valion mide 88 × 60 cm. Los <strong>hexágonos grandes (Hg)</strong> llevan su número en una esquina y se dibujan con trazo blanco grueso; cada uno contiene 36 <strong>hexágonos medianos (Hp)</strong>, "
        "que son los de la retícula fina. La escena <em>Mapamundi de Valion</em> del compendio «Suplemento: Escenas» está configurada con la cuadrícula de los Hp: cada casilla es un día de viaje.</p>"
        + _tabla(["Hexágono", "Contiene", "Tamaño", "Área", "Viaje"], [
            ["Hg (grande)", "36 Hp", "Radio 144 km", "13.464 km²", "1 semana"], ["Hp (mediano)", "36 H", "Radio 24 km", "374 km²", "1 día"], ["H (pequeño)", "—", "Radio 4 km", "10,4 km²", "4 horas"]])
        + "<p>El hexágono pequeño (H, cuatro horas de viaje) no está dibujado en el mapamundi: se usa en las hojas de exploración de cada Hp.</p>"
        "<h3>Códigos de hexágono</h3><p>Cada lugar se identifica con el número del Hg (el de la esquina del hexágono grande, rellenado a cuatro cifras en las fichas, p. ej. 0351), seguido del Hp (del 01 al 30 si está en el interior, o una letra de la A a la L si está en el borde) y, si hace falta, del H. "
        "Ejemplos de los anexos: <strong>092 - 07</strong> (el Hp 07 del Hg 92) y <strong>092 - C</strong> (un Hp del borde, que también puede nombrarse desde los vecinos, como 091-G o 117-I).</p>"
        "<p>La ficha de hexágono grande reserva una línea por cada Hp (01-30 y A-L) para anotar sus localizaciones. En el ejemplo resuelto, el Hg 0351 reúne la Bahía Calavera, Roca Cráneo, los Playazos, el Volcán Kamwana, el Templo de Ngolinga, el puente colgante y la aldea Mursi, entre otros.</p>")
    out.append(("Mapamundi de Valion: escalas y códigos", [("Escalas y códigos de hexágono", esc)]))
    # 2. Movimiento
    cab = ["Criatura o vehículo", "Base Hp", "Base H"]
    ter = ["Caminos", "Llanura", "Colina", "Montaña", "Bosque", "Desierto", "Pantano", "Jungla"]
    for t in ter: cab += [f"{t} Hp", f"{t} H"]
    filas = [[n] + [_n(x) for x in v] for n, v in TERRESTRE]
    mod = _tabla(["Terreno", "% perder la dirección (1d100)", "Modificador % de huida (1d100)"], [
        ["Caminos", "0%", "—"], ["Llanura", "15%", "—"], ["Colina", "20%", "+5%"], ["Montaña", "25%", "+10%"], ["Bosque", "30%", "+15%"], ["Desierto", "50%", "+5%"], ["Pantano", "50%", "+20%"], ["Jungla", "50%", "+25%"]])
    terr = ("<p>Distancia que se recorre por día según el terreno, en hexágonos medianos (Hp) y pequeños (H). Una celda «0,5» indica medio Hp por día.</p>" + _tabla(cab, filas) + "<h3>Perderse y huir</h3>" + mod
            + "<p>Cuando el grupo cruza un hexágono de ese terreno tira 1d100: si saca el porcentaje o menos pierde la dirección. Para saber hacia dónde se desvía, usa la rosa de los vientos: <strong>1d8</strong> (desviación normal) o <strong>1d24</strong> (desviación fina).</p>")
    pers = ("<p>Probabilidad de que el grupo que huye escape de sus perseguidores, según el tamaño del grupo que huye y el tamaño relativo del grupo perseguidor.</p>" + _tabla(
        ["Tamaño del grupo que huye", "Probabilidad base de huir", "Perseguidor hasta un 25%", "Perseguidor 26-75%", "Perseguidor > 76%"],
        [["Hasta 4", "50%", "0", "+20%", "+40%"], ["De 5 a 12", "35%", "0", "+15%", "+25%"], ["De 13 a 24", "25%", "0", "+10%", "+25%"], ["25 o más", "10%", "0", "+15%", "+25%"]]))
    mar_cab = ["Tipo de navío", "Propulsión", "Hp/día", "Km/día"] + CLIMA
    mar = ("<p>Hexágonos medianos (Hp) recorridos por día según el viento (1d12 para determinar las condiciones climatológicas).</p>" + _tabla(mar_cab, [[n, pr, str(hp), str(km)] + [str(x) for x in v] for n, pr, hp, km, v in MARITIMO])
           + "<h3>Dirección e inundación</h3>" + _tabla(["Condición"] + CLIMA, [["% perder la dirección (1d100)", "5%", "5%", "10%", "10%", "15%", "20%", "35%", "40%", "50%"], ["% de inundarse (1d100)", "—", "—", "—", "—", "—", "—", "—", "10%", "15%"]]))
    out.append(("Tablas de movimiento", [("Movimiento terrestre", terr), ("Persecución", pers), ("Movimiento marítimo", mar)]))
    # 3. Calendario
    cal = ("<p>El año de la Marca tiene <strong>12 meses de 30 días</strong> (360 días) y las semanas son de 7 días. Cada día lleva anotada la fase de la luna en el calendario impreso. Los meses, con su festividad o labor:</p>" + _tabla(
        ["Mes", "Nombre", "Significado"], [[str(i + 1), n, d] for i, (n, d) in enumerate(MESES)]) + "<p>La hoja de calendario de los anexos deja el año en blanco para anotar el de la campaña.</p>")
    out.append(("Calendario de la Marca", [("Los doce meses", cal)]))
    # 4. Leyenda
    ley = "".join(f"<h3>{t}</h3><p>{d}</p>" for t, d in LEYENDA)
    out.append(("Leyenda de iconos del mapa", [("Leyenda", "<p>Iconos que aparecen en el mapamundi. Los hexágonos con símbolo rojo marcan capitales; las localizaciones propias de cada región se agrupan por reino.</p>" + ley)]))
    # 5. Heráldica
    her = "<p>Escudos de los reinos y pueblos de Valion que aparecen en los anexos.</p>" + _tabla(["Reino", "Escudo"], [[n, d] for n, d in ESCUDOS]) + "<p>La hoja de heráldica incluye cuatro escudos en blanco para crear los de nuevas casas o reinos.</p>"
    out.append(("Heráldica de la Marca", [("Escudos", her)]))
    return [_diario(mkid, n, pg, i + 1) for i, (n, pg) in enumerate(out)]


def build(g):
    mkid = g["mkid"]
    g.setdefault("scenes", {}).setdefault("aventuras-suplemento-escenas", []).append(escena(mkid))
    g.setdefault("journals", {}).setdefault("aventuras-suplemento-diarios", []).extend(diarios(mkid))
