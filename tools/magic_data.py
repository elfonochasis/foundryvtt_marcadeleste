# -*- coding: utf-8 -*-
"""Objetos mágicos transcritos de los PDF (Caja Roja cap. 8, pp. 132-139; Crónicas cap. 10, pp. 149-157).
Cada fila: (nombre, valor en mo, descripción, tipo, ac, sv, cargas)
tipo: eq (equipo) | cons (consumible) | wpn (arma genérica)  ·  ac/sv = bonificadores que suma la ficha cuando está equipado."""

def _pot(v, lvl):  # pociones: "funcionan igual que los conjuros homónimos"
    return v, lvl

# ---------- elementos comunes ----------
def anillos(game):
    A = game == "aventuras"
    nota = " No se suman varios anillos de protección: solo cuenta el mejor, y tampoco se acumula con armaduras o escudos mágicos." if not A else ""
    rows = [
        ("Anillo de Protección +1", 2000, f"Simple anillo de oro. Bonificador de mejora de armadura de {'-1' if A else '+1'}.{nota}", "eq", 1, 0, None),
        ("Anillo de Protección +2", 8000, f"Simple anillo de oro. Bonificador de mejora de armadura de {'-2' if A else '+2'}.{nota}", "eq", 2, 0, None),
        ("Anillo de Protección +3", 18000, f"Simple anillo de oro. Bonificador de mejora de armadura de {'-3' if A else '+3'}.{nota}", "eq", 3, 0, None),
        ("Anillo de Caída de Pluma", 2200, "Parece un anillo de oro normal con tres plumas grabadas en el interior. En una caída de más de 2 m y pronunciando la palabra de mando, el portador cae como una pluma y evita todo el daño.", "eq", 0, 0, None),
        ("Anillo de Nadar", 2500, "Anillo de coral. Permite nadar sin tener en cuenta el peso del equipo, sin fatigarse y aunque el portador no sepa nadar.", "eq", 0, 0, None),
        ("Anillo de Invisibilidad", 20000, "Anillo de plata aparentemente convencional. Vuelve invisible al portador, como el conjuro, hasta tres veces al día.", "eq", 0, 0, None),
        ("Anillo de Resistencia a los Elementos", 44000, "Existen cinco tipos: fuego, frío, electricidad, ácido o sonido. Resiste 20 puntos de daño del tipo correspondiente (con 28 de daño recibe 8; con 16 o menos no recibe ninguno).", "eq", 0, 0, None),
        ("Anillo de Almacenar Conjuros", 50000, "Viejo anillo de cobre. Almacena un máximo de tres conjuros que el portador pueda lanzar, nunca dos del mismo nivel (a nivel 1 solo uno de nivel 1; a nivel 5 uno de nivel 1, otro de 2 y otro de 3).", "eq", 0, 0, None),
        ("Anillo de Tres Deseos", 98000 if not A else 97950, "Forjado en platino con tres rubíes incrustados. Concede tres deseos con las limitaciones del conjuro. Cada deseo consume y hace desaparecer un rubí.", "eq", 0, 0, None),
        ("Anillo de Comandar Elementales de Agua", 200000, "Anillo de extraño metal azul. Con la palabra de mando convoca una vez al día un elemental de agua, que obedece hasta que llega a 0 PG o el portador lo devuelve a su plano con la palabra de mando.", "eq", 0, 0, None),
    ]
    return rows

def armas_mag(game):
    A = game == "aventuras"
    radio = "20 metros" if A else "15 metros"
    rows = [("Arma +%d" % n, v, f"Arma convencional mágica con bonificador +{n} al ataque y al daño. Se puede aplicar a cualquier arma (hacha +3, daga +3…); sustituye el daño por el del arma base." + (" Máximo +5: las capacidades especiales cuentan como un +1 cada una." if n == 1 else ""), "wpn", n, 0, None)
            for n, v in [(1, 2000), (2, 10000), (3, 20000), (4, 40000), (5, 80000)]]
    rows += [
        ("Arma Afilada", 2000, "Arma amolada que conserva sus cualidades ofensivas. A discreción del Narrador, descuidar el equipo puede acarrear penalizadores.", "eq", 0, 0, None),
        ("Arma de Luz", 10000, "El arma ilumina como si estuviera bajo el conjuro del mismo nombre.", "eq", 0, 0, None),
        ("Arma Detectora de Muertos Vivientes", 20000, f"El arma se ilumina cuando hay algún muerto viviente en un radio de {radio}. El Narrador puede cambiar el tipo de criatura detectada (orcos, gigantes, trolls…).", "eq", 0, 0, None),
        ("Arma Defensiva", 40000, "Concede un bonificador de " + ("-2 a la categoría de armadura" if A else "+2 a la categoría de armadura") + " del portador" + ("." if A else " (o +2 solo a las salvaciones de una característica concreta)."), "eq", 2, 0, None),
        ("Arma Vorpalina", 80000, "Dobla el rango de crítico: con 19 o 20 en el ataque el golpe es crítico automático; se vuelve a tirar 1d20 y si sale 19 o 20 decapita a la criatura, que muere en el acto." + (" Máximo +4 de bonificador; precio total 40.000 + 80.000 = 120.000 mo con un +4." if A else " Máximo +4: una espada vorpalina +4 vale 80.000 + 40.000 = 120.000 mo."), "eq", 0, 0, None),
    ]
    return rows

def armaduras_mag(game):
    rows = []
    for n, v in [(1, 2000), (2, 6000), (3, 12000), (4, 24000), (5, 48000)]:
        rows.append((f"Armadura +{n}", v, f"Armadura convencional mágica: bonificador +{n} a la CA sobre el de la armadura base. Se puede aplicar a cualquier armadura." + (" No se acumula con anillos de protección: solo cuenta el mayor." if game == "cronicas" else ""), "eq", n, 0, None))
    for n, v in [(1, 2000), (2, 6000), (3, 12000), (4, 24000), (5, 48000)]:
        rows.append((f"Escudo +{n}", v, f"Escudo mágico: bonificador +{n} a la CA sobre el del escudo base. Se puede aplicar a cualquier escudo." + (" No se acumula con anillos de protección: solo cuenta el mayor." if game == "cronicas" else ""), "eq", n, 0, None))
    return rows

def varitas(game):
    A = game == "aventuras"
    ch = None if A else 50
    nota = "" if A else " Cada uso gasta una carga (se crean con 50; lo habitual al encontrarlas es 5d10)."
    lanza = "rayo eléctrico" if A else "rayo centelleante"
    return [
        ("Varita de Inmovilizar Persona", 4500, "Cada uso lanza sobre la criatura designada un Inmovilizar persona, como un mago de nivel 7." + nota, "cons", 0, 0, ch),
        ("Varita de Proyectiles Mágicos", 6750, "Cada uso lanza Proyectil mágico sobre la criatura designada, como un mago de nivel 12." + nota, "cons", 0, 0, ch),
        ("Varita de Rayo Centelleante" if not A else "Varita de Rayo Relampagueante", 13500, f"Cada uso proyecta un conjuro de {lanza} contra la criatura designada, como un mago de nivel 15." + nota, "cons", 0, 0, ch),
        ("Varita de Curación", 21000, "Cada uso cura 3d6 PG a la criatura seleccionada." + nota, "cons", 0, 0, ch),
    ]

def cetros_bastones(game):
    A = game == "aventuras"
    ac = lambda n: ("-%d" % n) if A else ("+%d" % n)
    L = [
        ("Cetro de las Maravillas", 12000, "Cetro de aspecto de trozo de metal mal forjado; impredecible. Cada uso (1 carga) desencadena al azar (d100): 01-20 inmoviliza 10 asaltos (TS); 21-40 rayo, 6d6 (TS mitad); 41-60 el portador se vuelve invisible; 61-80 bola de fuego, 6d6 a 3 m (TS mitad); 81-100 la criatura se vuelve azul y queda confusa 3 asaltos (-2 CA y ataque).", "eq", 0, 0, None),
        ("Cetro de Truenos y Relámpagos", 33000, "Aleación de hierro y plata; sirve como maza +2. Trueno (1/día): golpea como maza ligera +3 y, si acierta, ensordece 3 asaltos. Relámpago (1/día): al golpear causa 3d6 PG extra por electricidad.", "eq", 0, 0, None),
        ("Cetro de Gobierno", 60000, "Magnífico (sus materiales valen 5.000 mo). Obtiene la obediencia y lealtad de las criaturas en 100 m salvo TS (" + ("conjuros" if A else "SAB") + "); no seguirán órdenes contrarias a su alineamiento. Se descarga tras 10 horas de uso.", "eq", 0, 0, None),
        ("Bastón de Luz", 48250, "Madera chapada en platino con soles llameantes. Como un conjurador de nivel 8: Luz (1 carga), Luz permanente (1), Disipar magia (3). Como arma, doble daño a muertos vivientes y criaturas sensibles a la luz solar, y +1 al golpear.", "eq", 0, 0, None),
        ("Bastón de Defensa", 58250, "Roble muy resistente. Como un conjurador de nivel 12: Escudo (1 carga), Muro de piedra (1), Escudo antimagia (3). Mientras se empuña concede " + ac(2) + " a la CA.", "eq", 2, 0, None),
        ("Bastón de Poder", 211000, "Mithril con oro, plata y un diamante. Como un conjurador de nivel 15: Levitar (1 carga), Proyectil mágico (1), Rayo eléctrico (1), Bola de fuego (2), Resistencia al frío (3). Concede +2 a todas las salvaciones y +3 al ataque si se usa como arma.", "eq", 0, 2, None),
    ]
    return L

def maravillosos(game):
    A = game == "aventuras"
    legal = "blanca (legal), gris (neutral) o negra (caótico)" if A else "blanca (bueno), gris (neutral) o negra (malvado)"
    mago = "mago o elfo" if A else "mago o ilusionista"
    return [
        ("Carcaj de Esmeril" if A else "Carcaj de Weit", 1800, "Parece un carcaj normal. Metida una sola flecha se pueden sacar infinitas; si la flecha era mágica, solo sale mágica la primera vez.", "eq", 0, 0, None),
        ("Saco de Fistan", 2000, "Bolsa de cuero encerado con un espacio dimensional enorme: aloja hasta 500 kg y nunca supera los 30 kg de peso (VE 3).", "eq", 0, 0, None),
        ("Diadema de Intelecto", 4000, "Fina cadena de joyería con una gema. Mejora la INT del portador en +2.", "eq", 0, 0, None),
        ("Guanteletes de Destreza", 4000, "Cuero fino de excelente manufactura. +2 a la DES.", "eq", 0, 0, None),
        ("Guanteletes de Fuerza", 4000, "Cuero duro con remaches de metal. +2 a la FUE.", "eq", 0, 0, None),
        ("Presea de Sabiduría", 4000, "Cadena con una perla incrustada (una suerte de medallón). +2 a la SAB.", "eq", 0, 0, None),
        ("Bote Plegable", 7200, "Cajita de madera que con la palabra de mando se vuelve un bote de 3×1×1 m (remos, ancla, vela y mástil; 5 criaturas medianas; 3 m por asalto). Con otra palabra pasa a barcaza de 10×3×2 m (6 remos, cabina; hasta 15 individuos). Una tercera palabra la devuelve a su forma de caja.", "eq", 0, 0, None),
        ("Botas Élficas", 12000, "De aspecto normal. Tres veces al día permiten moverse al triple del movimiento habitual.", "eq", 0, 0, None),
        ("Gafas Nocturnas" if not A else "Gafas de Noche", 12000, "Dos lentes oscuras con montura de cobre. Visión en la oscuridad con alcance de 20 metros.", "eq", 0, 0, None),
        ("Brazales +4", 16000, "Parecen brazaletes ornamentales. Conceden " + ("-4" if A else "+4") + " a la CA, pero no se aplican si se lleva armadura" + ("; tampoco se combinan con otros bonificadores mágicos (solo cuenta el más alto)." if not A else "."), "eq", 4, 0, None),
        ("Figuritas de Maravilloso Poder", 20000, "Estatuilla de unos 30 cm. Lanzada con la palabra de mando se convierte en el animal que representa. Leones de marfil (pareja de leones machos adultos, 1 hora al día; si muere uno no se pueden convocar en 5 días). Perro de arcilla (perro de monta inteligente que se comunica con su amo y ve en la oscuridad; 1 hora al día; 5 días de espera si muere).", "eq", 0, 0, None),
        ("Piedra de la Buena Suerte", 20000, "Obsidiana pulida. +1 a todas las salvaciones y, una vez al día, repetir una tirada de salvación (la segunda es definitiva).", "eq", 0, 1, None),
        ("Cuerda de Enmarañar", 21000, "Parece una cuerda de cáñamo de 12 m. A una orden se lanza y enmaraña a la víctima como el conjuro Telaraña de un mago de nivel 12.", "eq", 0, 0, None),
        ("Túnica de Colores Hipnóticos", 27000, "Valor listado en el manual; el texto no detalla sus efectos (a definir por el Narrador).", "eq", 0, 0, None),
        ("Brazales +8", 64000, "Igual que los brazales +4 pero con bonificador de " + ("-8" if A else "+8") + " a la CA (no se aplican con armadura).", "eq", 8, 0, None),
        ("Yelmo de Teletransporte", 73500, "Yelmo viejo, abollado y oxidado. Permite teletransportarse dos veces al día como el conjuro.", "eq", 0, 0, None),
        ("Túnica de Archimago", 75000, f"Blanca, gris o negra según alineamiento ({legal}). Si el alineamiento difiere, el nivel de mago cuenta 3 menos (mínimo 1). Si coincide y el portador es {mago}: " + (f"{('-5' if A else '+5')} a la CA (no se combina con otros bonificadores mágicos), un conjuro más por nivel en la lista diaria y +4 a todas las salvaciones."), "eq", 5, 4, None),
        ("Toga de Resistencia a Conjuros", 90000, "Tejido grueso y rojo, se lleva sobre la armadura. +4 a las salvaciones " + ("contra conjuros." if A else "contra conjuros relacionados con INT, SAB o CAR."), "eq", 0, 0, None),
        ("Brasero de Elementales de Fuego", 100000, "Brasero de aspecto normal: encendido y con un poco de azufre, aparece un elemental de fuego que obedece al portador hasta que llega a 0 PG o se extinguen las brasas. Un elemental al día.", "eq", 0, 0, None),
        ("Túnica de Huesos", 0, "Túnica negra de aspecto normal con bordados de muertos vivientes. Cada asalto el portador despega un bordado y lo lanza: se convierte en el muerto viviente que representa (esqueleto, zombi, sombra, momia o necrófago) y le obedece" + ("" if A else " hasta que llegue a 0 PG (se deshace en polvo)") + ". Sin bordados es una túnica normal. El Narrador decide cantidad y tipo.", "eq", 0, 0, None),
    ]

def pergaminos(game):
    A = game == "aventuras"
    r = [(f"Pergamino de Conjuro de Nivel {n}", v, f"Pergamino con un conjuro de nivel {n} inscrito (valor orientativo). Si lleva varios conjuros se suman sus valores." + ("" if A else " Se necesita ser mago/ilusionista (arcano) o clérigo/druida (divino) para usarlo, salvo habilidad especial."), "cons", 0, 0, None)
         for n, v in [(1, 50), (2, 200), (3, 400), (4, 800), (5, 1500), (6, 2500), (7, 4000), (8, 6000), (9, 9000)]]
    if A:
        r += [("Pergamino de Resurrección", 25000, "Conjuro de Resurrección inscrito en pergamino (valor orientativo).", "cons", 0, 0, None),
              ("Pergamino de Deseo", 50000, "Conjuro de Deseo inscrito en pergamino (valor orientativo).", "cons", 0, 0, None)]
    return r

def pociones(game):
    if game == "aventuras":
        L = [("Curación", 300, "Cura 1d6+1 PG.", "1d6+1", True), ("Curar enfermedad", 750, "Como el conjuro Curar enfermedad.", "", False), ("Invisibilidad", 300, "Como el conjuro Invisibilidad.", "", False),
             ("Lentificar veneno", 300, "Como el conjuro Lentificar veneno.", "", False), ("Levitar", 300, "Como el conjuro Levitar.", "", False), ("Quitar el miedo", 50, "Como el conjuro Quitar el miedo.", "", False),
             ("Respirar bajo el agua", 750, "Como el conjuro Respirar bajo el agua.", "", False), ("Resurrección", 25000, "Como el conjuro Resurrección.", "", False), ("Sanar", 10000, "Como el conjuro Sanar.", "", False), ("Volar", 750, "Como el conjuro Volar.", "", False)]
    else:
        L = [("Curar heridas leves", 50, "Como el conjuro (nivel 1). Cura 1d8 PG más el nivel del lanzador (máx. +5) según el conjuro base.", "", True), ("Quitar el miedo", 50, "Como el conjuro (nivel 1).", "", False), ("Invisibilidad", 300, "Como el conjuro (nivel 2).", "", False),
             ("Lentificar veneno", 300, "Como el conjuro (nivel 2).", "", False), ("Levitar", 300, "Como el conjuro (nivel 2).", "", False), ("Curar enfermedad", 750, "Como el conjuro (nivel 3).", "", False),
             ("Curar heridas graves", 750, "Como el conjuro (nivel 3).", "", True), ("Respirar bajo el agua", 750, "Como el conjuro (nivel 3).", "", False), ("Volar", 750, "Como el conjuro (nivel 3).", "", False),
             ("Sanar", 10000, "Como el conjuro (nivel 6).", "", True), ("Resurrección", 25000, "Como el conjuro (nivel 5).", "", False)]
    return [(f"Poción de {n}", v, d + " Las pociones funcionan igual que el conjuro del mismo nombre una vez bebidas por completo.", "cons", 0, 0, None, f, h) for n, v, d, f, h in L]

def catalogo(game):
    return (armas_mag(game) + armaduras_mag(game) + anillos(game) + varitas(game) + cetros_bastones(game) + maravillosos(game) + pergaminos(game))
