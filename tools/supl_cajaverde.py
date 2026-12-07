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



ASEDIO = [("Ariete", "1d8+8", "—", "10", "—", "100", "−4 (60 PG)"), ("Balista ligera", "1d6+6", "200 m", "2 entrenados", "1 por asalto (1 cada 2 sin experiencia)", "75", "5 (5 PG)"),
          ("Balista pesada", "1d8+8", "250 m", "4 entrenados", "1 cada 2 asaltos (1 cada 3 sin experiencia)", "100", "4 (10 PG)"),
          ("Catapulta pesada", "1d10+10", "200 m", "8 entrenados", "1 cada 6 asaltos (1 cada 9 sin experiencia)", "300", "0 (30 PG)"),
          ("Catapulta ligera", "1d8+6", "100 m", "6 entrenados", "1 cada 4 asaltos (1 cada 6 sin experiencia)", "300", "4 (20 PG)"),
          ("Torre de asedio", "—", "—", "40 o más (acoge hasta 50)", "—", "1.000", "0 (300 PG)"), ("Tortuga", "—", "—", "10 o más", "—", "500", "0 (250 PG)"),
          ("Trabuquete", "1d12+13 (daño estructural)", "300 m", "12 entrenados", "1 cada 6 asaltos (1 cada 12 sin experiencia)", "500", "0 (40 PG)")]
ASEDIO_HTML = ("<p>Máquinas de asalto y defensa de fortalezas. Para armas de asedio embarcadas se usan las del apartado <em>Combate en el mar: armamento de los barcos</em> del manual básico. "
    "Peso del proyectil: balista ligera 2-15 kg; balista pesada 5-20 kg; catapulta pesada 10-50 kg; catapulta ligera 5-25 kg; trabuquete 80-100 kg.</p>"
    + _tabla(["Arma", "Daño", "Alcance máx.", "Dotación", "Cadencia", "Coste (mo)", "CA (PG estructurales)"], [list(a) for a in ASEDIO])
    + "<p><b>Ariete:</b> tronco rematado en un espolón de hierro para derribar puertas y muros. <b>Torre de asedio:</b> torre móvil con rampa levadiza y saeteras, a veces con cuero húmedo o planchas contra el fuego; puede llevar balistas o catapultas arriba. "
    "<b>Tortuga:</b> parapeto móvil con techo a dos aguas reforzado con hierro. <b>Trabuquete:</b> brazo con contrapeso y honda; también se ha usado para lanzar cadáveres infectados. Velocidad de torres y tortugas: a criterio del Narrador.</p>")

TITULOS = [("Barón", "Señor de un solo dominio; el título más bajo de los terratenientes. Un conde puede nombrar barones."), ("Vizconde", "Barón con un segundo dominio (conquista, compra o concesión real). Puede ser asistido por un barón, pero no nombrarlo."),
           ("Conde", "Noble con al menos dos dominios, uno conquistado a un enemigo del rey, que logra un tercero por las armas. Sus dominios forman un condado; puede nombrar barones con aprobación real."),
           ("Marqués", "Conde que sigue añadiendo dominios al reino. Forma un marquesado; nombra barones y caballeros."), ("Duque", "El más alto título noble; premio a marqueses de buen servicio. Pasa mucho tiempo en la corte y delega en barones."),
           ("Archiduque", "Duque de la familia real; forma parte del consejo del monarca."), ("Príncipe", "Hijo del rey; puede tener dominios propios (principados). El primogénito es príncipe heredero."),
           ("Caballero", "Normalmente sin dominio y a las órdenes de un noble; puede gobernar un feudo en ausencia del barón."), ("Rey", "Gobernante legítimo de un país; su poder es absoluto a efectos de juego."), ("Emperador", "Rey que suma otros países a sus dominios.")]
CLASIF = [["Asentamiento", "Tierra civilizada", "—", "—"], ["Bosque", "Tierra de frontera", "Tierra salvaje", "Tierra salvaje"], ["Bosque élfico*", "Tierra civilizada", "Tierra de frontera", "Tierra salvaje"],
          ["Colinas*", "Tierra civilizada", "Tierra de frontera", "Tierra salvaje"], ["Desierto", "Tierra de frontera****", "Tierra salvaje", "Tierra salvaje"], ["Jungla**", "Tierra de frontera", "Tierra salvaje", "Tierra salvaje"],
          ["Llanuras*", "Tierra civilizada", "Tierra de frontera", "Tierra salvaje"], ["Montañas***", "Tierra de frontera", "Tierra salvaje", "Tierra salvaje"], ["Océano", "Tierra salvaje", "Tierra salvaje", "Tierra salvaje"],
          ["Pantano", "Tierra de frontera", "Tierra salvaje", "Tierra salvaje"], ["Páramos", "Tierra de frontera", "Tierra salvaje", "Tierra salvaje"], ["Praderas*", "Tierra civilizada", "Tierra de frontera", "Tierra salvaje"]]
FEUDOS_1 = ("<p>Un <strong>dominio</strong> está formado por feudos (cada feudo cubre unos 20 km de radio; lo normal es un solo feudo) y se gobierna en una escala de meses y años. Se obtiene por gracia del rey, por conquista o por compra, herencia o colonización. "
    "Antes de establecerlo, el territorio debe quedar libre de monstruos.</p><h3>Títulos nobiliarios</h3>" + "".join(f"<p><strong>{a}.</strong> {b}</p>" for a, b in TITULOS))
FEUDOS_2 = ("<h3>Clasificación de dominios y feudos</h3><p>Según el terreno y la distancia a una ciudad (a menos de 200 km, a 200 km y a más de 200 km pero a menos de 100 km de un feudo civilizado, o más lejos):</p>"
    + _tabla(["Terreno", "En la ciudad / cerca", "A unos 200 km", "Lejos"], CLASIF)
    + "<p>* Pasan a asentamiento con población fija. ** Bosque o jungla poblados por elfos u hombres serpiente. *** Montaña poblada por enanos o gnomos. **** Con oasis o pozos puede ser tierra civilizada.</p>"
    "<h3>Nivel de civilización</h3>" + _tabla(["Nivel", "Familias asentadas", "Máximo aprox."], [["Tierra salvaje", "1d10 × 10", "1.500"], ["Tierra de frontera", "2d6 × 100", "3.000"], ["Tierra civilizada", "1d10 × 500", "6.000"]])
    + "<p>Los feudos próximos con rutas comerciales libres ayudan a civilizar las tierras. Un feudo de bosque, colinas, llanuras o praderas con más de 1.000 familias pasa a asentamiento (en montaña, si son 1.000 familias de enanos o gnomos; en jungla o bosque, de elfos u hombres serpiente); si pierde esas familias, revierte.</p>"
    "<h3>Recursos</h3><p>Cada feudo produce de 1 a 4 recursos (1d10: 1 = uno; 2-7 = dos; 8-9 = tres; 10 = cuatro). Para cada uno, 1d10: 1-3 animal; 4-8 vegetal; 9-10 mineral. El Narrador concreta el recurso con el jugador.</p>"
    "<h3>Cambios demográficos mensuales</h3>" + _tabla(["Familias", "Cambio"], [["1-100", "+25 %"], ["101-200", "+20 %"], ["201-300", "+15 %"], ["301-400", "+10 %"], ["401-500", "+5 %"], ["501-750", "+3 %"], ["751-1000", "+2 %"], ["1001 o más", "+1 %"]])
    + "<p>Si hay menos de 250 familias, 1d6 más: 1-3 pierde 1d10 familias; 4-6 gana 1d10. El Narrador puede cambiar el lapso (trimestral, anual…).</p>"
    "<h3>Eventos anuales</h3><p><strong>Opción A (1d6):</strong> 1 epidemia (1d100 % de la población); 2 calamidad natural (pierde un recurso); 3 malas cosechas (−25 % de población); 4 sin consecuencias; 5 buena cosecha (+25 %); 6 año de bienes (+25 % y recupera un recurso).</p>"
    "<p><strong>Opción B:</strong> 1d4 sucesos al año y 1d100 por cada uno:</p>"
    + _tabla(["1d100", "Evento", "Efecto máximo"], [["01-05", "Gran evento positivo", "Población +25 %; confianza o ingresos hasta +75 %"], ["06-20", "Evento positivo menor", "Población +10 %; ingresos hasta +25 %"], ["21-40", "Evento neutral", "Confianza ±10 %; ingresos y población ±25 %"],
        ["41-75", "Evento negativo menor", "Ingresos hasta −50 %; población −25 %"], ["76-95", "Evento negativo mayor", "Ingresos hasta −75 %; confianza y población −50 %"], ["96-100", "Gran calamidad", "A criterio del Narrador"]]))
FEUDOS_3 = ("<h3>Economía feudal</h3><p><strong>Ingresos por recurso</strong> (por familia al mes): animal 2 mo; vegetal 1 mo; mineral 3 mo. Cada familia trabaja en un solo recurso; por defecto se reparten por igual. Al menos el 20 % de las familias debe trabajar cada recurso (−1 de confianza por cada 1 % menos) "
    "y no más del 50 % puede dedicarse a minerales (−1 de confianza por cada 1 % de más). Cambiar la economía solo se puede ordenar una vez al año. Un feudo con más de 15.000 mo de ingresos mensuales pierde 1d10 × 10 % por corrupción, salvo que contenga la fortaleza del señor.</p>"
    "<p><strong>Servicios:</strong> cada familia aporta 10 mo al mes en trabajos. <strong>Impuestos:</strong> 1 mo por familia al mes; cada 5 mp de más resta 10 puntos de confianza al año y cada 5 mp de menos suma 5. "
    "<strong>Tasas:</strong> los vasallos nobles ceden el 20 % de sus ingresos al señor del dominio.</p>"
    "<h3>Gastos</h3><ul><li>El mantenimiento de la fortaleza se paga con los ingresos por servicios; los gastos extraordinarios, con las arcas del señor.</li>"
    "<li><strong>Levas:</strong> el 10 % de las familias (2 miembros de media) forma una milicia de calidad máxima guerrero de nivel 1; otro 10 % como milicia auxiliar. Dejan de explotar recursos.</li>"
    "<li><strong>Mercenarios (por mes):</strong> guerrero nivel 1, 200 mo; nivel 2, 400; enano nivel 2, 450; elfo nivel 2, 800; mago nivel 2, 500; clérigo nivel 2, 425.</li>"
    "<li><strong>Donaciones religiosas:</strong> no atenderlas un año resta 50 puntos de confianza y acumula un 25 % anual de un desastre por furia divina.</li>"
    "<li><strong>Fiestas:</strong> 5 mo por familia y día; cada día de fiesta suma +2 de confianza; cancelar una fiesta establecida resta 5.</li>"
    "<li><strong>Visitas de etiqueta</strong> (gasto diario según el rango del invitado): caballero sin coste; barón 100; vizconde 150; conde 300; marqués 400; duque 600; archiduque 700; príncipe 800; rey 1.000; emperador 1.500 mo.</li></ul>"
    "<h3>Experiencia por ingresos</h3><p>Solo los ingresos monetarios brutos (recursos e impuestos, no servicios ni tasas) dan PX, antes de restar gastos.</p>"
    "<h3>Índice y nivel de confianza</h3><p>Al establecer el dominio: suma de las seis características del señor + 150 + 1d100. Cada año se consulta el nivel:</p>"
    + _tabla(["Índice", "Nivel", "Efecto"], [["49 o menos", "Turbulento", "95 % de familias en milicia rebelde; sin impuestos ni ingresos; −15 al mes; 75 % de ayuda de feudos rivales a los rebeldes"],
        ["50-99", "Beligerante", "Sin impuestos; solo ¼ de ingresos por recursos; −10 al mes; 50 % de ayuda rival"], ["100-149", "Rebelde", "35 % de milicia rebelde; sin impuestos; ingresos ≤ ⅓; −10 al año; 40 % de ayuda rival"],
        ["150-199", "Desafiante", "25 % de milicia rebelde; sin impuestos; mitad de los ingresos por recursos"], ["200-229", "Inestable", "20 % de caer 10 puntos; 20 % de que se infiltre un espía"], ["230-269", "Normal", "Sin efectos"],
        ["270-299", "Estable", "25 % de exponer a un espía enemigo"], ["300-349", "Saludable", "Ingresos +10 %; 25 % de detectar espías"], ["350-399", "Próspero", "Ingresos +10 %; 25 % de espías; 25 % de evitar un desastre"],
        ["400-499", "Exultante", "Ingresos +10 %; 50 % de exponer espías; 25 % de evitar un desastre"], ["500 o más", "Ideal", "Ingresos +15 %; 75 % por espía; 30 % de evitar desastres; +25 de confianza al año; no baja de 400 ese año"]]))
COSMO = ("<p>El universo se compone de varios planos de existencia. Solo unos pocos sabios (magos y clérigos iluminados) saben de ellos; el Narrador debe procurar que solo los aventureros veteranos comprendan qué son y cómo se viaja entre ellos.</p>"
    "<ul><li><strong>Plano material:</strong> el mundo de juego, incluido el Mundo Subterráneo y las profundidades del mar de Leviatán.</li>"
    "<li><strong>Plano celestial (Celestia):</strong> superpuesto al material; morada de las deidades (Valion, Rivulus, Sargón…) y sus servidores, agrupados en panteones con fortalezas de cúpulas doradas sobre nubes.</li>"
    "<li><strong>Inframundo:</strong> bajo el mundo terrenal, entre brumas y tinieblas; allí cae un gran foso de almas hasta el Pozo de Almas, donde habita Penumbra en su palacio Tenebras.</li>"
    "<li><strong>Vermigor:</strong> semiplano terrible más allá del horizonte y de las fauces del kraken de Leviatán, contaminado por horrores del Inframundo.</li>"
    "<li><strong>Planos elementales:</strong> cuatro semiplanos (fuego, agua, viento y tierra) que giran alrededor del plano material; sus criaturas son los elementales que pueden convocarse.</li>"
    "<li><strong>Plano onírico:</strong> envuelve el plano material y se nutre de sueños y pesadillas; se accede mediante el sueño o la magia.</li>"
    "<li><strong>Plano astral:</strong> firmamento infinito que se solapa con los demás y los une; para viajar a otra realidad hay que atravesarlo. Lo recorren espíritus, sombras, fantasmas y espectros subyugados por Penumbra.</li></ul>"
    "<h3>El éter</h3><p>Todos los planos están hechos de una materia primordial de naturaleza dual: éter luminoso y éter oscuro. El éter oscuro alimenta la nigromancia y a los no muertos; el luminoso es la luz que proyectan las estrellas y la magia que protege. "
    "Hay zonas donde el éter es más o menos potente, o ni siquiera permite conjurar; en otras potencia los conjuros o crea resultados caóticos, a discreción del Narrador.</p>")
CA_ALT = ("<p>Regla para usar CA positiva con una sola tirada: la CA base pasa a 10 y todo modificador se aplica con el signo contrario (lo que bajaba la CA ahora la sube). El ataque es <strong>1d20 + bonificador de ataque + otros bonificadores &gt; CA</strong> del objetivo, "
    "donde el bonificador de ataque sustituye a la tabla por clase y nivel. Para convertir una CA existente, suma a 10 la diferencia entre 9 y su CA (CA 7 → 12). El sistema ya ofrece este modo en el ajuste «Modo de CA».</p>")

CRIT = [(1, 1, "Daños normales y +1 al impacto y al daño en el siguiente ataque contra el mismo enemigo."), (2, 2, "Daños normales y +2 al impacto y al daño en el siguiente ataque contra el mismo enemigo."),
        (3, 5, "Daños normales + (FUE + 1) × 2 en cuerpo a cuerpo o (DES + 1) × 2 a distancia."), (6, 13, "Daños normales × 2."), (14, 16, "Daños normales × 2. El enemigo sufre durante 2 asaltos −3 a ataques y defensa."),
        (17, 17, "Enemigo desarmado. El enemigo sufre durante 2 asaltos −3 a ataques y defensa."), (18, 18, "Armadura rota. El enemigo sufre durante 2 asaltos −3 a ataques y defensa."),
        (19, 19, "Daños normales × 3 y miembro cercenado (−1d10 PG por asalto hasta curar la herida). Tira 1d4: 1 pierna derecha, 2 pierna izquierda, 3 brazo izquierdo, 4 brazo derecho."),
        (20, 20, "Decapitado o golpe letal que mata o destruye al enemigo. Los compañeros obtienen +1 ataque durante 1 turno.")]
PIFIA = [(1, 1, "Falta de concentración. El siguiente ataque contra el mismo enemigo tiene −1 al impacto y al daño. (Armas naturales: solo este resultado.)"),
         (2, 2, "Desconcertado por no tener claro por dónde atacar. El siguiente ataque contra el mismo enemigo tiene −2 al impacto y al daño."),
         (3, 5, "Perdido en mitad del combate. Durante los siguientes (1d6 − bonificador de DES) asaltos, −2 al impacto y al daño contra cualquier enemigo."),
         (6, 13, "Desajuste del arma durante 1d3 asaltos: −3 al impacto y al daño contra cualquier enemigo."), (14, 16, "Enemigo enfurecido: penalización de 2 a la CA hasta el final del combate."),
         (17, 17, "Caído de bruces frente al enemigo más peligroso, a unos 5 metros."), (18, 18, "Autolesión: se inflige el daño normal de su arma."),
         (19, 19, "Arma inservible. Si es mágica o con bonificación superior a +3, solo hay un 25 % de que se rompa."), (20, 20, "Daños normales al compañero más cercano. Todos los compañeros tienen −1 al ataque durante 1 turno.")]
VIAJ_XP = [0, 2000, 4000, 8000, 16000, 32000, 65000, 120000, 240000, 360000, 480000, 600000, 720000, 840000, 950000, 1100000, 1200000, 1300000, 1400000, 1500000]
VIAJ_SV = [(3, [15, 12, 14, 15, 10]), (6, [13, 10, 12, 13, 8]), (9, [12, 8, 10, 12, 6]), (12, [10, 9, 8, 10, 4]), (15, [8, 7, 6, 8, 3]), (18, [4, 5, 5, 6, 2]), (99, [3, 4, 4, 2, 2])]


def build(g):
    mkid, add, A, req, prog0, p = g["mkid"], g["add"], g["A"], g["req"], g["prog0"], g["p"]
    S = "aventuras-suplemento-"
    pages = [("Experiencia (reglas opcionales)", EXP), ("Cordura (regla opcional)", COR), ("Lucha de masas", MASAS), ("Armas de asedio", ASEDIO_HTML), ("Feudos: títulos y dominios", FEUDOS_1),
             ("Feudos: clasificación, recursos y eventos", FEUDOS_2), ("Feudos: economía y confianza", FEUDOS_3), ("Cosmología de la Marca", COSMO), ("CA positiva (alternativa)", CA_ALT), ("Venenos", VENENOS)]
    g.setdefault("journals", {}).setdefault("aventuras-suplemento-diarios", []).append(_diario(mkid, NOMBRE, pages, 9))
    # Tablas de pifias y críticos (anexos de la Caja Verde): se tiran al sacar 1 o 20 natural
    g["_tbl"](S + "tablas", "aventuras", "Tabla de críticos (opcional)", "1d20", "Regla opcional: se tira tras un 20 natural en el ataque. Si los aventureros la usan, los enemigos también; los monstruos que no sufren críticos sí pueden causarlos.", CRIT)
    g["_tbl"](S + "tablas", "aventuras", "Tabla de pifias (opcional)", "1d20", "Regla opcional: se tira tras un 1 natural en el ataque. Si los aventureros la usan, los enemigos también.", PIFIA)
    # Viajero de las Estrellas (clase opcional)
    base = {d["name"]: d for d in g["packs"]["aventuras-clases"]}
    pr = prog0(); gr = base["Guerrero"]["system"]["progression"]
    for r, rg in zip(pr, gr):
        l = r["level"]; r["xp"] = VIAJ_XP[l - 1]; r["ba"], r["thac0"] = rg["ba"], rg["thac0"]; r["saves"] = next(v for t, v in VIAJ_SV if l <= t)
    desc = ("<p><b>Requisitos:</b> CON 12, INT 14, DES 12, SAB 12. <b>Característica principal:</b> Constitución. <b>Dado de golpe:</b> 1d8 (a partir del nivel 10, +2 PG por nivel, ignorando CON). <b>Nivel máximo:</b> ninguno. "
            "Humanoides de mundos tecnológicamente avanzados, entrenados para explorar el cosmos en sus naves plateadas. Son competentes con cualquier arma de tecnología avanzada, sobre todo pistolas láser, y también con armas cortantes y contundentes. "
            "Pueden usar cualquier armadura y escudo, aunque prefieren sistemas ligeros que no estorben su equipo. Pasado el nivel 14 suben de nivel cada 100.000 PX.</p>"
            "<p><em>El manual no imprime una tabla de ataque propia: aquí se usa la del guerrero. Fuente: Caja Verde, anexo.</em></p>")
    FE = [("Tecnología avanzada", "Competente con cualquier arma de tecnología avanzada, especialmente pistolas láser.", 1), ("Armas y armaduras", "También maneja armas de filo cortante y contundentes; puede usar cualquier armadura y escudo.", 1)]
    for n, t, lv in FE:
        add(S + "rasgos", A, "feature", f"{n} (Viajero de las estrellas)", {"description": p(t), "source": "Clase: Viajero de las estrellas", "level": lv}, seed=f"{S}rasgos:Viajero:{n}")
    add(S + "clases", A, "class", "Viajero de las estrellas", {"description": desc, "hitDie": 8, "primaryAbility": "con", "requirements": req(con=12, int=14, des=12, sab=12), "casting": "", "armorText": "Cualquiera", "weaponText": "Cualquiera, sobre todo armas de tecnología avanzada",
        "alignmentText": "", "xpIncrement": 0, "maxLevel": 0, "hpFixedFrom": 10, "hpFixed": 2, "progression": pr, "secondary": False, "features": [{"name": n, "description": p(t), "level": lv} for n, t, lv in FE]})
