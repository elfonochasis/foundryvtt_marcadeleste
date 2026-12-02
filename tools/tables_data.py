# -*- coding: utf-8 -*-
"""Tablas aleatorias (RollTables) transcritas de los PDF.
Cada tabla: dict(name, formula, desc, src, rows=[(lo, hi, texto)])  ·  juego: 'aventuras' | 'cronicas'
src = referencia al manual (capítulo/página) para el campo de descripción."""

def _eq(vals):
    """Filas 1..N con un resultado cada una."""
    return [(i + 1, i + 1, v) for i, v in enumerate(vals)]

def _terreno(game):
    pct = [("Llanura", 15), ("Montañas o colinas", 32), ("Bosque", 32), ("Mar", 32), ("Desierto", 50), ("Jungla o pantano", 50)]
    src = "Caja Roja, cap. 7 (Perder la dirección)" if game == "aventuras" else "Crónicas, cap. 8 (Perder la dirección)"
    return [dict(name=f"Perder la dirección: {n} ({p}%)", formula="1d100",
                 desc=f"Al inicio de cada día de viaje campo a través (sin sendero ni camino) el Narrador tira 1d100. Resultado de 1 a {p}: el grupo pierde la orientación. [{src}]",
                 rows=[(1, p, "El grupo PIERDE la dirección."), (p + 1, 100, "El grupo mantiene el rumbo.")]) for n, p in pct]

GEMAS = [("Jaspe", 50), ("Ónice", 100), ("Jade", 200), ("Perla blanca", 500), ("Agua marina", 1000), ("Perla negra", 2000), ("Esmeralda", 4000), ("Zafiro", 5000), ("Rubí", 7500), ("Diamante azulado", 10000)]
ARTE = [("Estatua de plata", 50), ("Capa con hilos de oro", 100), ("Tela con hilos de platino", 200), ("Daga enjoyada", 500), ("Vajilla de oro", 1000), ("Tapiz con hilo de oro", 2000), ("Talla de dragón de marfil", 4000), ("Manto de seda y platino", 5000), ("Ajedrez de oro y platino", 7500), ("Copa ceremonial con rubíes", 10000)]
JOYAS = [("Anillo de oro", 50), ("Brazalete de plata", 100), ("Gargantilla de oro", 200), ("Diadema de plata con jade", 500), ("Estatuilla de marfil", 1000), ("Brazalete de platino", 2000), ("Collar de perlas", 4000), ("Colgante de platino con una perla negra", 5000), ("Gargantilla de esmeraldas", 7500), ("Anillo de diamantes", 10000)]
def _valor(l): return [f"{n} ({v:,} mo)".replace(",", ".") for n, v in l]

DINERO = [("Explorador, Guerrero", "3d8*10", 30, 240, "3d8 × 10"), ("Asesino, Bardo, Ladrón", "3d4*10", 30, 120, "3d4 × 10"), ("Bárbaro, Místico", "2d4*10", 20, 80, "2d4 × 10"),
          ("Ilusionista, Mago", "1d10*10", 10, 100, "1d10 × 10"), ("Clérigo, Druida", "2d10*10", 20, 200, "2d10 × 10"), ("Caballero, Paladín", "6d4*10", 60, 240, "6d4 × 10")]

def tablas(game):
    A = game == "aventuras"
    T = []
    # ---- reacción de monstruos ----
    T.append(dict(name="Reacción de los monstruos", formula="2d6", src=("Caja Roja, cap. 6" if A else "Crónicas, cap. 7"),
        desc="Reacción de una criatura al encontrar a los aventureros (2d6), cuando el Narrador no la decide directamente.",
        rows=[(2, 2, "Amistoso, servicial"),
              (3, 5, "Indiferente, desinteresado" if A else "Indiferente, desinteresado, se marcha o está dispuesto a parlamentar"),
              (6, 8, "Neutral, incierto"),
              (9, 11, "Intratable, puede atacar" if A else "Desconfiado, puede atacar"),
              (12, 12, "Hostil, ataca")]))
    # ---- viento en el mar ----
    viento = [(2, 4, "Sin viento" if A else "Normal", "Ninguno"), (5, 5, "Prácticamente sin viento" if A else "Sin viento", "Sin velas; -2/3 en remos"), (6, 6, "Poco viento", "-2/3 a todo movimiento"),
              (7, 7, "Brisa", "-1/2 a todo movimiento"), (8, 8, "Leve brisa", "-1/3 a todo movimiento"), (9, 9, "Leve viento", "+1/3 a todo movimiento"),
              (10, 10, "Viento", "+1/2 a todo movimiento"), (11, 11, "Ventisca", "×2 a todo movimiento*"), (12, 12, "Huracanado", "×3 a todo movimiento**")]
    T.append(dict(name="Condiciones del viento en el mar", formula="2d6", src=("Caja Roja, cap. 7" if A else "Crónicas, cap. 8"),
        desc="Se tira al inicio de cada día de navegación. * Toda embarcación tiene un 10% de probabilidad de inundarse con el fuerte oleaje (−1/3 al movimiento) hasta fondear para achicar. ** El barco navega en una dirección aleatoria a discreción del Narrador.",
        rows=[(a, b, f"{c}: {d}") for a, b, c, d in viento]))
    T += [dict(**t, src="") for t in _terreno(game)]
    # ---- tesoro ----
    T.append(dict(name="Gemas", formula="1d10", src=("Caja Roja, cap. 8" if A else "Crónicas, cap. 10"), desc="Gema aleatoria (de menor a mayor valor).", rows=_eq(_valor(GEMAS))))
    T.append(dict(name="Objetos de arte", formula="1d10", src=("Caja Roja, cap. 8" if A else "Crónicas, cap. 10"), desc="Objeto de arte aleatorio (de menor a mayor valor).", rows=_eq(_valor(ARTE))))
    T.append(dict(name="Joyas", formula="1d10", src=("Caja Roja, cap. 8" if A else "Crónicas, cap. 10"), desc="Joya aleatoria (de menor a mayor valor).", rows=_eq(_valor(JOYAS))))
    if A:
        T.append(dict(name="Disponibilidad de un objeto mágico", formula="1d6", src="Caja Roja, cap. 8",
            desc="Norma para que los aventureros no compren objetos mágicos sin esfuerzo: el Narrador puede ignorarla.",
            rows=[(1, 2, "El objeto está disponible."), (3, 4, "Se necesitan cuatro semanas para que esté disponible."), (5, 6, "El objeto no está disponible.")]))
        T.append(dict(name="Maldición", formula="1d100", src="Caja Roja, cap. 5 (Maldición)",
            desc="Efecto de una maldición lanzada con el conjuro. Dura una hora por nivel del conjurador.",
            rows=[(1, 50, "Reduce una característica al azar en −3 puntos."), (51, 75, "Las tiradas de salvación y de ataque de la víctima sufren un penalizador de −4."), (76, 100, "La víctima suelta lo que tenga en las manos y huye.")]))
        T.append(dict(name="Reencarnación de Usher", formula="1d10", src="Caja Roja, cap. 5 (Reencarnación de Usher)",
            desc="Nuevo cuerpo del reencarnado. Conserva su vida anterior, características físicas del antiguo sujeto, y su sabiduría e inteligencia originales. Aparece en 1d10 turnos.",
            rows=_eq(["Enano", "Elfo", "Gnoll", "Goblin", "Halfling", "Humano", "Kobold", "Orco", "Ogro", "Troll"])))
        T.append(dict(name="Rayos multicolores", formula="1d8", src="Caja Roja, cap. 5 (Rayos multicolores)",
            desc="Color y efecto de cada rayo que alcanza a una criatura. Las criaturas de menos de 5 DG quedan además cegadas 2d4 asaltos.",
            rows=_eq(["Rojo: 2d8 PG por frío", "Azul: 2d8 PG por fuego", "Verde: 2d8 PG por ácido", "Amarillo: 2d8 PG por electricidad", "Violeta: 1d6 turnos paralizado",
                      "Naranja: 1d6 puntos de pérdida de Constitución", "Púrpura: 1d6 puntos de pérdida de Destreza", "Negro: 1d6 puntos de pérdida de Fuerza"])))
        T.append(dict(name="Efectos del conjuro Confusión (Clérigo)", formula="1d10", src="Caja Roja, cap. 5 (Confusión)",
            desc="Reacción de las criaturas afectadas por el conjuro de clérigo. Se repite al terminar la duración si fallan una nueva tirada de salvación.",
            rows=[(1, 3, "Salen corriendo en cualquier dirección durante 1d10 turnos."), (4, 7, "Permanecen quietas durante 1d10 turnos (aunque se les ataque permanecen igual)."), (8, 10, "Atacan a la criatura más próxima durante 1d10 turnos.")]))
        T.append(dict(name="Familiares (Encontrar familiar)", formula="1d8", src="Caja Roja, cap. 5 (Encontrar familiar)",
            desc="Familiar que encuentra el mago y poder sensorial que le concede mientras esté con él. El Narrador puede sustituir los animales por otros más típicos de la zona. Si no encuentra ninguno, no podrá repetir el conjuro hasta pasado un año.",
            rows=[(1, 1, "Gato: visión nocturna 10 metros."), (2, 2, "Cuervo: +1 punto de inteligencia."), (3, 3, "Rata: +1 a las tiradas de salvación."), (4, 4, "Búho: +1 punto de sabiduría."),
                  (5, 5, "Sapo: +1 punto de golpe."), (6, 7, "Comadreja: +1 a las tiradas de sorpresa e iniciativa."), (8, 8, "Nada: ningún familiar disponible.")]))
        T.append(dict(name="Puño golpeador de Fistan", formula="1d20", src="Caja Roja, cap. 5 (Puño golpeador de Fistan)",
            desc="Daño del golpe de la mano fantasmal cada asalto (siempre impacta).",
            rows=[(1, 9, "1d6"), (10, 15, "2d6"), (16, 19, "3d6 + aturdimiento durante 1 asalto"), (20, 20, "4d6 + aturdimiento durante 3 asaltos")]))
        T.append(dict(name="Muertos vivientes convocados por un liche", formula="1d20", src="Caja Roja, Bestiario (Liche)",
            desc="Tipo de muerto viviente (y cantidad) que se materializa tras 1d100 turnos de concentración del liche; solo se convoca un espécimen por uso.",
            rows=[(1, 5, "Esqueleto (1d20)"), (6, 9, "Zombi (1d20)"), (10, 12, "Necrófago (1d10)"), (13, 15, "Sombra (1d10)"), (16, 17, "Momia (1d4)"), (18, 18, "Fantasma (1d4)"), (19, 19, "Vampiro (1d6)"), (20, 20, "Ojo tirano no muerto")]))
    else:
        T.append(dict(name="Composición del tesoro", formula="1d10", src="Crónicas, cap. 10",
            desc="Método rápido: se tira varias veces hasta completar el 100% del valor total del tesoro (1d10; 1d6 o 1d8 para limitar los objetos mágicos en tesoros modestos).",
            rows=_eq(["Hasta un 50% en monedas", "Hasta un 40% en monedas", "Hasta un 30% en monedas", "Hasta un 20% en monedas", "Hasta un 10% en monedas",
                      "Hasta un 20% en gemas, joyas y objetos de arte", "Hasta un 30% en gemas, joyas y objetos de arte", "Hasta un 10% en objetos de equipo especiales",
                      "Hasta un 20% en objetos de equipo especiales", "Hasta un 20% de equipo en objetos mágicos"])))
        T.append(dict(name="Efectos de la confusión (fallar una TS)", formula="1d10", src="Crónicas, cap. 7 (Tiradas de salvación)",
            desc="Acciones de un aventurero confundido cuando no las define el conjuro o la habilidad.",
            rows=[(1, 1, "Abandona el campo de batalla, deambulando erráticamente durante 1 minuto."), (2, 6, "Es incapaz de realizar ninguna acción en su asalto."),
                  (7, 9, "Atacará a la criatura más cercana, sea amigo o enemigo."), (10, 10, "Efectos muy leves: actúa normalmente.")]))
        T.append(dict(name="Efectos del conjuro Confusión", formula="1d10", src="Crónicas, cap. 9 (Confusión)",
            desc="Comportamiento de las criaturas afectadas por el conjuro durante el asalto.",
            rows=[(1, 1, "Vaga errática durante 1 minuto (salvo que se le impida)."), (2, 3, "Intenta hacer cosas mundanas, como cocinar, durante 1 asalto."),
                  (4, 6, "No hace absolutamente nada durante 1 asalto."), (7, 8, "Se dedica a buscar objetos supuestamente perdidos durante 1 asalto."),
                  (9, 9, "Ataca a la criatura más próxima durante 1 asalto."), (10, 10, "Actúa de forma normal durante 1 asalto.")]))
        T.append(dict(name="Posibles familiares", formula="1d20", src="Crónicas, cap. 9 (Convocar familiar)",
            desc="Criatura que responde a la invocación del familiar.",
            rows=[(1, 3, "Gato"), (4, 6, "Halcón"), (7, 9, "Búho"), (10, 12, "Cuervo"), (13, 15, "Sapo"), (16, 18, "Comadreja"),
                  (19, 19, "A elección del jugador: una de las anteriores u otra parecida (murciélago, rata, serpiente, lince…)."),
                  (20, 20, "Una criatura especial, probablemente mágica (p. ej., un pequeño demonio sirviente). El Narrador fija sus características.")]))
        T.append(dict(name="Criaturas del enjambre", formula="1d6", src="Crónicas, cap. 9 (Enjambre)",
            desc="Tipo de criatura que forma el enjambre convocado.", rows=_eq(["Ratas", "Murciélagos", "Arañas", "Ciempiés", "Langostas", "Escarabajos voladores"])))
        T.append(dict(name="Rociada prismática", formula="1d8", src="Crónicas, cap. 9 (Rociada prismática)",
            desc="Rayo que alcanza a cada criatura del área. Las de 8 DG o menos quedan además cegadas 2d4 asaltos.",
            rows=[(1, 1, "Rojo: 10 puntos de daño."), (2, 2, "Naranja: 20 puntos de daño."), (3, 3, "Amarillo: 40 puntos de daño."), (4, 4, "Verde: TS de CON (veneno) o muerte automática."),
                  (5, 5, "Azul: TS de CAR o petrificación."), (6, 6, "Índigo: TS de SAB o locura permanente."), (7, 7, "Violeta: TS de INT o es transportado a otro plano."),
                  (8, 8, "Golpeado por dos rayos: tira dos veces ignorando un nuevo 8.")]))
        T.append(dict(name="Muertos vivientes invocados por un liche", formula="1d20", src="Crónicas, cap. 11 (Liche)",
            desc="Tipo de muerto viviente (y cantidad) que se materializa tras 1d100 asaltos.",
            rows=[(1, 5, "Esqueletos (1d20)"), (6, 9, "Zombis (1d20)"), (10, 12, "Necrófagos (1d10)"), (13, 15, "Sombras (1d10)"), (16, 17, "Momias (1d4)"),
                  (18, 18, "Fantasmas (1d4)"), (19, 19, "Vampiros (1d6)"), (20, 20, "Ojo tirano muerto viviente (1)")]))
        for grupo, f, lo, hi, txt in DINERO:
            T.append(dict(name=f"Dinero inicial: {grupo}", formula=f, src="Crónicas, cap. 5 (Tabla de dinero inicial)",
                desc=f"Dinero inicial de {grupo} ({txt} monedas de oro; rango {lo}-{hi} mo).", rows=[(lo, hi, "Dinero inicial: el total de la tirada, en monedas de oro.")]))
    # ---- cetro de las maravillas ----
    T.append(dict(name="Cetro de las maravillas", formula="1d100", src=("Caja Roja, cap. 8" if A else "Crónicas, cap. 10"),
        desc="Efecto aleatorio del cetro cada vez que se usa" + ("." if A else " (consume una carga)."),
        rows=[(1, 20, "Inmoviliza a la criatura señalada 10 asaltos (TS " + ("contra conjuros" if A else "de SAB") + " para evitarlo)."),
              (21, 40, ("Rayo eléctrico" if A else "Rayo centelleante") + " contra la criatura señalada: 6d6 PG (TS " + ("contra conjuros" if A else "de DES") + " para la mitad)."),
              (41, 60, "El portador del cetro se vuelve invisible."),
              (61, 80, "Bola de fuego sobre la criatura señalada: 6d6 al objetivo y a todos en 3 m (TS " + ("contra conjuros" if A else "de DES") + " para la mitad)."),
              (81, 100, "La criatura señalada se vuelve azul y queda confusa 3 asaltos (−2 a la armadura y al ataque).")]))
    return T
