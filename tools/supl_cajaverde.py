"""Diario «Reglas opcionales de la Caja Verde»: experiencia, cordura, lucha de masas y venenos (Compendio de Opciones y Reglas Avanzadas)."""
from suplemento_mapa import _diario, _tabla

NOMBRE = "Reglas opcionales de la Caja Verde"

EXP = ("<p>Los aventureros ganan PX derrotando enemigos y obteniendo tesoros. Estas reglas opcionales premian además la interpretación, las buenas ideas y el valor. Activa el ajuste <em>Experiencia opcional</em> "
       "para que el sistema aplique el modificador por característica principal al conceder PX; el botón de PX de la ficha (y la macro «Recompensa de experiencia») ofrece las recompensas de abajo.</p>"
       "<h3>Modificador por característica principal</h3><p>Se usa la más alta si la clase tiene varias.</p>"
       + _tabla(["Característica principal", "PX por partida"], [["6 o menos", "−20 %"], ["7-8", "−10 %"], ["9-12", "No varía"], ["13-14", "+5 %"], ["15 o más", "+10 %"]])
       + "<h3>Recompensas</h3>" + _tabla(["Acción", "Recompensa"], [["Tener una idea brillante", "50-100 PX"], ["Tener una idea que salve al grupo", "100-500 PX"], ["Usar con éxito una habilidad especial", "100 PX"],
         ["Conjuros empleados con éxito", "50 PX por nivel de conjuro"], ["Criatura derrotada (solo enano, guerrero, samurái y paladín)", "10 PX por dado de golpe"], ["Tesoro (solo ladrones)", "2 PX por moneda de oro"]])
       + "<p>Un conjuro solo da PX si aporta algo a la aventura (dañar enemigos, despejar un obstáculo, dispersar a una turba…).</p>"
       "<h3>Encuentros difíciles</h3><p>Si los dados de golpe de los enemigos son diez veces el total de niveles de los aventureros y sus aliados, y todos combaten a la vez, el Narrador puede aumentar los PX de los monstruos un +50 % o un +100 %. "
       "Quien vuelve de la muerte tras una muerte honorable recibe 1.000 PX.</p>"
       "<h3>Interpretación</h3><p>Una decisión difícil pero coherente con el personaje (un paladín que se enfrenta a una muerte casi segura para dar tiempo de huir a unos campesinos) otorga 1/20 de los PX base necesarios para el siguiente nivel: "
       "un elfo de nivel 1 gana 200 PX (4.000 / 20) y uno de nivel 8, 20.000 (400.000 / 20).</p>"
       "<h3>Riquezas</h3><p>Para que los aventureros no se retiren ricos, se puede dar 1 PX por moneda de oro <em>gastada</em> (y no por obtenida) en diversión, instrucción, conjuros, aficiones o proyectos, fama o donaciones, siempre que sea coherente con el personaje.</p>"
       "<h3>Ayudantes y mercenarios</h3><p>Cada ANJ cuenta como medio aventurero al repartir los PX.</p>")

COR = ("<p>Regla opcional pensada para campañas de horror cósmico, con monstruos Arcanos y entidades alienígenas. Activa el ajuste <em>Cordura</em>: la ficha muestra la Cordura junto a los PG, con una tirada de cordura (botón del dado) "
       "y la macro «Tirada de cordura».</p>"
       "<ul><li>La Cordura inicial es igual a la puntuación base de <strong>Sabiduría</strong> (16 o más: aventurero cabal; 5 o menos: inestable).</li>"
       "<li>Ante un acontecimiento terrible, el Narrador pide una tirada de salvación del tipo que considere (con los modificadores que juzgue); si se falla, se pierden <strong>1d6</strong> puntos de Cordura.</li>"
       "<li>Con 0 de Cordura el personaje pasa a ser controlado por el Narrador hasta que recupere al menos 1 punto. Si pierde Cordura en ese tiempo, la pérdida se resta de forma <strong>permanente</strong> de la Sabiduría. Con Sabiduría 0, queda como ANJ para siempre.</li>"
       "<li>Se recupera 1 punto por día de descanso completo (la acción de descansar lo aplica). Los conjuros de <em>sanar</em> o <em>restablecimiento</em> la restauran por completo.</li>"
       "<li>El Narrador puede pedir tiradas de Cordura a quienes lancen sortilegios terribles (<em>Levantar muertos vivientes</em>, <em>Convocar criaturas terribles</em>…) y ante cualquier suceso que lo merezca.</li></ul>")

NE = [("Pobre", 10, "+1"), ("Novato", 28, "+3"), ("Inexperto", 45, "+5"), ("Correcto", 63, "+7"), ("Normal", 75, "+8"), ("Bueno", 90, "+9"), ("Excelente", 112, "+12"), ("Élite", 140, "+14")]
CLASH = [("Avance", ["+10 % bajas", "−20 PV", "+10 % bajas", "+10 % bajas", "—", "+10 PV"]), ("Ataque", ["+20 % bajas", "+20 % bajas", "+20 % bajas", "+10 PV", "+20 % bajas", "+20 PV"]),
         ("Maniobra de distracción", ["+10 PV", "+20 PV", "—", "−20 PV", "−20 PV", "−10 % bajas"]), ("Maniobra envolvente", ["−10 % bajas", "+10 % bajas", "−10 % bajas", "—", "+20 PV", "+10 PV"]),
         ("Mantener posición", ["−10 % bajas", "−25 PV", "−10 % bajas", "+20 % bajas", "No se traba combate", "No se traba combate"]),
         ("Retirada", ["+20 % bajas", "+30 % bajas", "−10 % bajas", "−10 % bajas", "No se traba combate", "No se traba combate"])]
RES = [("1–8", "0 %", "Mantiene posición", "Ninguna", "10 %", "Retirada 1", "Ninguna"), ("9–15", "0 %", "Mantiene posición", "Ninguna", "20 %", "Retirada 1", "Ninguna"),
       ("16–24", "10 %", "Mantiene posición", "Ninguna", "20 %", "Retirada 1", "Media"), ("25–30", "10 %", "Mantiene posición", "Ninguna", "30 %", "Retirada 2", "Media"),
       ("31–38", "20 %", "Retirada", "Media", "40 %", "Retirada 1", "Severa"), ("39–50*", "0 %", "Mantiene posición", "Ninguna", "30 %", "Retirada 3", "Severa"),
       ("51–63", "20 %", "Avance 1", "Media", "50 %", "Retirada 4", "Severa"), ("64–80", "30 %", "Avance 1", "Media", "60 %", "Retirada 5", "Severa"),
       ("81–90", "10 %", "Avance 3", "Ninguna", "50 %", "Retirada 4", "Severa"), ("91–100", "0 %", "Avance 3", "Ninguna", "30 %", "Desbandada", "Desbandada"),
       ("101–120", "10 %", "Avance 3", "Ninguna", "70 %", "Desbandada", "Desbandada"), ("121–150", "10 %", "Avance 5", "Ninguna", "70 %", "Desbandada", "Desbandada"),
       ("151 o más", "10 %", "Avance 5", "Ninguna", "100 %", "Desbandada", "Desbandada")]
MASAS = ("<p>Sistema sencillo para resolver choques entre grandes contingentes, sin pretender ser una simulación. Cada ejército tiene un <strong>Nivel de Ejército</strong> (NE), una <strong>Calidad</strong> (NE más bonificaciones) y un tamaño. "
         "Se resuelve con la macro <em>Lucha de masas</em> (carpeta Director), que calcula los Puntos de Victoria de cada bando, tira 1d100 por ejército y da el resultado; abajo están todas las tablas.</p>"
         "<h3>Calidad del ejército</h3>" + _tabla(["Nivel de ejército", "Calidad base", "Bonificación por factor"], [[a, str(b), c] for a, b, c in NE])
         + "<p>La Puntuación de Batalla (PB) es la calidad base más la bonificación <em>por cada</em> factor presente: ≥ 20 % o ≥ 50 % con montura, ≥ 1 % o ≥ 20 % que vuela, movimiento base de 10 m o más, ≥ 20 % con armas a distancia, ≥ 1 %, ≥ 20 % o 100 % con habilidades mágicas, "
         "≥ 5 % o ≥ 30 % de lanzadores de conjuros. <em>(La tabla del manual da +1 a los ejércitos pobres, aunque su ejemplo suma +3: la macro sigue la tabla.)</em></p>"
         "<p>Tropas humanas: levas sin entrenar, pobres; milicias, novatas; profesionales y mercenarios, inexpertos. Cada año en activo sube un nivel hasta Normal; tras la primera victoria sube uno más (hasta Élite); perder o retirarse baja uno. "
         "Monstruos y humanoides: menos de 1 DG pobre; 1 DG novato; 1-2 inexperto; 2-3 correcto; 3-5 normal; 5-7 bueno; 7-9 excelente; 9 o más élite. Al mezclar tropas se usa la mejor y se baja un nivel por cada 20 % de tropa peor. "
         "Si el 50 % de un ejército humano no ha ganado batallas, no pasa de Normal.</p>"
         "<h3>Resolución</h3><ol><li>Cada general anota en secreto su <strong>táctica</strong> y se revelan a la vez.</li><li>Se calculan los <strong>Puntos de Victoria</strong> (PV): PB inicial más modificadores.</li>"
         "<li>Cada uno tira 1d100 y lo suma a sus PV; gana el mayor. La diferencia indica bajas, situación y fatiga en la tabla de resultados.</li></ol>"
         "<h3>Tácticas enfrentadas</h3><p>Fila: táctica propia; columna: táctica enemiga.</p>"
         + _tabla(["Propia \\ Enemiga", "Avance", "Ataque", "Distracción", "Envolvente", "Mantener", "Retirada"], [[a] + b for a, b in CLASH])
         + "<h3>Modificadores de PV</h3><p><strong>Superioridad numérica</strong> (hombres propios / enemigos): 1,5:1 +15; 2:1 +30; 3:1 +45; 4:1 +60; 5:1 +70; 6:1 +80; 7:1 +90; 8:1 +100; 11:1 +110; 16:1 +120; 21:1 +130; 31:1 +140; 41:1 +150; 51:1 +160.</p>"
         "<ul><li>+10 en tu propio feudo; +10 si ya derrotaste al enemigo; +10 si tu calidad supera en dos escalones la suya; +30 si lo emboscas en marcha; −10 si un aliado es derrotado o huye.</li>"
         "<li>+20 de noche con visión en la oscuridad; +20 desde terreno elevado; +20 halflings o elfos en bosque; +20 enanos en montaña o colinas; +10 gnomos en colinas o montañas; +20 elfos oscuros en cavernas.</li>"
         "<li>−20 tropas montadas en bosques, montañas, cavernas o fortalezas; −20 en pantanos y −10 en nieve, arena o playa (salvo que el 20 % vuele).</li>"
         "<li>+10 posicionado previamente; +50 en paso estrecho, desfiladero o puente; +40 defendiendo la ribera de un río; +20 en terreno abrupto, colinas o un pueblo; +50 en posición fortificada; +30 con más armas de asedio.</li>"
         "<li>+50 si el 1 % del ejército es inmune a los ataques enemigos; +50 si lo es el 80 %; +50 si es inmune a todos.</li><li>−10 con fatiga media; −30 con fatiga severa.</li></ul>"
         "<h3>Resultado de la batalla</h3>" + _tabla(["Diferencia de PV", "Ganador: bajas", "Situación", "Fatiga", "Perdedor: bajas", "Situación", "Fatiga"], [list(r) for r in RES])
         + "<p>* Máximo si el ganador usaba Mantener posición. La cifra de Retirada o Avance son kilómetros. La fatiga se elimina tras un día entero de descanso. En Desbandada el ejército deja de existir como unidad.</p>"
         "<h3>Enclaves fortificados</h3><ul><li>Para calcular los PV se trata a la guarnición como si tuviera cuatro veces más efectivos.</li><li>El defensor sufre la mitad de las bajas e ignora la retirada o desbandada, solo si usa Mantener posición.</li>"
         "<li>Si el atacante asedia en lugar de atacar, gana +5 acumulativo por semana; si los sitiados agotan los víveres, sufren un 10 % de bajas por semana.</li></ul>")

VEN = [("Arsénico por compasión", "Ingestión. 1d8 de daño por asalto durante 1d6 asaltos.", "200 mo"), ("Baladre del Gran Pantano", "Vómitos y después inconsciencia 1d6 horas; −1 CON permanente.", "300 mo"),
       ("Bilis de Espumario", "Contacto. Se transforma en espumario en 2d6 horas; se evita con curar enfermedad.", "3.000 mo"), ("Kali Ma-Santiné", "Sopor y agonía; la víctima obedece a quien se lo dio hasta quitar maldición.", "3.500 mo"),
       ("Loto negro", "Muerte en un minuto por contacto.", "5.000 mo"), ("Polvo de momia", "Ingestión. 2d6 de daño a la FUE.", "250 mo"),
       ("Sangre de Golgost (elfos oscuros)", "Inconsciencia 1d6 horas; suele impregnar las armas de los elfos oscuros.", "350 mo"),
       ("Veneno de Draco destilado", "Pierde 1d12 CON el primer asalto y 1d12 más un turno después.", "500 mo"), ("Veneno de escorpión de Eretria", "1d12 de daño, vómitos y malestar: sin acciones 1d4 horas.", "200 mo"),
       ("Pulverulento de Ibn Ghazi", "Polvo que revela lo oculto en 30 × 30 m; con sangre humana es un veneno: la criatura se deshace en polvo en 2d6 turnos.", "A discreción"),
       ("Tintura ponzoñosa de Usher el Magnífico", "Ingerida por un moribundo mantiene su conciencia como no muerto (dosis cada 4 semanas, 10 % de morir y levantarse zombi ju-ju); inoculada causa el Pudridero de Usher (muerte en 1d4 horas).", "A discreción")]
VENENOS = "<p>Quien sufre un veneno tiene derecho a una tirada de salvación.</p>" + _tabla(["Veneno", "Efecto", "Precio"], [list(v) for v in VEN])


def build(g):
    mkid = g["mkid"]
    pages = [("Experiencia (reglas opcionales)", EXP), ("Cordura (regla opcional)", COR), ("Lucha de masas", MASAS), ("Venenos", VENENOS)]
    g.setdefault("journals", {}).setdefault("aventuras-suplemento-diarios", []).append(_diario(mkid, NOMBRE, pages, 9))
