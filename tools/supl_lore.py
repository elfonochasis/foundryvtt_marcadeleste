"""Lore de Valion: cosmogonía, los Diez Divinos y sus iglesias, otros cultos y cronología.
Resúmenes propios (no copias) de «Dioses y clérigos» (Juanmi Férez, 2025) y de la línea de tiempo de La Marca del Este (logoff.github.io/lmde-timeline)."""
from suplemento_mapa import _tabla, _stats

FUENTE = ("<p><em>Resumen de campaña basado en «Dioses y clérigos», suplemento de campaña de Aventuras en la Marca del Este (Juanmi Férez, 2025; edición de Pedro Gil y Eduardo Antúnez). "
          "Úsalo como inspiración: el Director decide qué es cierto en su mesa.</em></p>")
def P(*t): return "".join(f"<p>{x}</p>" for x in t)
def UL(items): return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"

# ---------------------------------------------------------------- Cosmogonía
COSMOGONIA = [
("El Caos y el Hacedor", P(
    "Antes de todo hubo un Caos sin forma, sin arriba ni abajo, sin tiempo ni espacio. De él brotó una chispa de Orden: una Idea que cobró conciencia de sí misma, midió el tiempo, trazó el espacio y concibió la Ley. Esa conciencia se bautizó <strong>el Hacedor</strong>.",
    "Para imponer la Ley al Caos, el Hacedor cortó el desorden en cinco partes y creó a los <strong>Muktaatma</strong>, los Elementos Fundamentales: <strong>Pyriah</strong> (Fuego), <strong>Quala</strong> (Agua), <strong>Lapeesi</strong> (Tierra), <strong>Aventio</strong> (Aire) y <strong>Aithra</strong> (Éter). "
    "Los cuatro primeros se pusieron a jugar con sus elementos —una esfera de fuego chocó con una esfera de roca, las nubes apagaron incendios, las montañas se alzaron y el viento las deshizo— y el resultado fue más desorden que orden. Aithra, en cambio, se limitó a observar y esperar.",
    "Cuando el Hacedor volvió a comprobar su obra, encerró a los Muktaatma en prisiones planares (menos a Aithra, libre por su buena conducta) y, agotado, creó a los Diez Divinos para que arreglaran el desastre. Después se retiró a dormir «un sueño de mil eternidades» del que aún no ha despertado.")),
("Los Primordiales", P(
    "Hay una versión más antigua y más inquietante. En la <em>cronología teogónica</em> del archivero visirtaní Korv-Halán, antes de los dioses una esfera diminuta de materia, éter y tiempo estalló cuando un intelecto superior susurró «Hágase». De aquel caos medraron los <strong>Primordiales</strong>: criaturas incognoscibles, de poder inconmensurable, que se negaron a formar parte del mundo ordenado.",
    "Los Muktaatma los combatieron (para ellos fue casi un juego) y los encerraron en las entrañas de la masa del mundo. Los Primordiales siguen ahí, y de ellos apenas queda memoria, salvo unos símbolos e imágenes que, en malas manos, podrían causar calamidades inmensas.",
    "<strong>Para el Director:</strong> los Primordiales son un gancho de horror cósmico (cultos que quieren liberarlos, sellos que se debilitan). Los Muktaatma encerrados «gritan» a su Padre desde sus cárceles planares: ese clamor, mezclado con el éter, materializó los huevos de los primeros dragones.")),
("Los Diez Divinos", P(
    "Del Hacedor y de elementos del Caos nacieron diez divinidades. Por eso hay <strong>tres Legales, tres Caóticas y cuatro Neutrales</strong>: el equilibrio quedó fijado desde el origen. Los Legales proclamaron rey a Valion.") +
    _tabla(["Divinidad", "Origen", "Ámbito"], [
        ["Valion", "Chispa de la esfera llameante; «el Primero»", "Luz, fuego y protección. Rey de los dioses"],
        ["Orión", "Del aire", "Viento, viaje, estrellas y mapas"],
        ["Rivulus y Leviatán", "Del agua (hermanos mellizos, enemistados)", "Ríos y lagos / océanos y abismos"],
        ["Velex", "De la roca", "Guerra, fuerza y honor; moldeó montañas y valles"],
        ["Legis", "Del deseo de Orden", "Ley, comercio y conocimiento; escribió el Magno Codex"],
        ["Taranis", "De la Tormenta Original", "Tormentas, volcanes, terremotos y venganza"],
        ["Penumbra", "De los rincones oscuros, con chispas perdidas del Hacedor", "Sombras, mentira y crimen"],
        ["Nébula", "Con ayuda de Aithra", "La magia, lo arcano y el conocimiento oculto"],
        ["Orcus", "De las esquirlas de entropía", "Destrucción, no muerte y mal; rival de Valion"]]) ),
("La creación del mundo", P(
    "Los Diez separaron el cielo de la tierra. <strong>Valion</strong> detuvo la esfera ardiente (el sol) y la de roca pálida (la luna) y las puso a girar: nació el ciclo de día y noche. Del sueño del Hacedor, al pasar la luna, nació <strong>Aneirin</strong>, y ella y Valion se enamoraron al instante.",
    "<strong>Rivulus y Leviatán</strong> ordenaron el agua con ideas opuestas (inmóvil o fluyente, grandes mares o hilos de plata, dulce o salada) y acabaron a golpes; Legis los separó y se juraron odio eterno, aunque inconscientemente dejaron que sus aguas se tocaran. <strong>Velex</strong> modeló el relieve. <strong>Taranis</strong>, aburrido, estornudó y creó las tormentas, escondió fuego en las montañas (los volcanes) y golpeó el suelo de frustración (los terremotos). "
    "<strong>Orión</strong> creó los puntos cardinales, dibujó el primer mapa y fijó las estrellas formando mensajes. <strong>Nébula</strong>, con Aithra, impregnó la Creación de magia. <strong>Orcus</strong> y <strong>Penumbra</strong> apenas crearon nada: él envidiaba a Valion y planeaba deshacer su obra; ella sembró rincones de oscuridad donde medrarían otras criaturas.",
    "<strong>Legis</strong> anotó todo en el <strong>Magno Codex</strong>, el libro del saber supremo. Algunos dicen que se perdió en las guerras divinas y que quien lo sostenga tendrá poder de dios: un artefacto ideal para campañas de alto nivel.")),
("La creación de los pueblos", P(
    "Valion hizo surgir la Arcilla Primigenia y con ella modeló plantas y bestias. Los dioses encontraron en ella unos huevos materializados por el grito de los Muktaatma: los <strong>dragones</strong>. Otros dioses moldearon sus propios dragones, y después krakens, mantícoras, quimeras, aboleth…",
    "Valion y Aneirin crearon a los <strong>elfos</strong>; los demás dioses los imitaron: <strong>enanos, halflings, gnomos</strong>. De los dedos de Orcus y Penumbra salieron copias burlonas: <strong>orcos, gnolls, trasgos</strong>. Un último puñado de arcilla, tocado por todos los dioses sin querer, dio origen a la <strong>humanidad</strong>, que se expandiría más rápido que nadie, para bien y para mal.",
    "Valion les dio consciencia y cada dios les enseñó algo: Legis, las leyes; Orión, los caminos y el cielo; Rivulus, a vivir de los ríos; Leviatán, los mares; Velex, el honor y el combate; Nébula, la magia; Taranis, a temer la furia de los elementos; Orcus los tentó con secretos oscuros; Penumbra, a vivir en las sombras y la codicia.",
    "Los dioses dieron un único mandato: <em>«Adoradnos y os cuidaremos. Sed fieles y os daremos poder. Y cuando nuestro Padre Hacedor despierte, que juzgue si sois dignos de seguir existiendo»</em>. Ese juicio pendiente es un buen telón de fondo para campañas apocalípticas.")),
("Cronología teogónica", _tabla(["Momento", "Suceso"], [
    ["La Nada y el «Hágase»", "Una esfera de materia, éter y tiempo estalla y la Nada se vuelve Algo."],
    ["Tiempo de Primordiales", "Criaturas inconcebibles dominan el caos primigenio."],
    ["Chispa de divinidad", "El Hacedor despierta, separa el Caos para formar la Ley y crea a los Muktaatma, que lo empeoran. Los encierra (salvo a Aithra, origen de la magia) y cae dormido."],
    ["Dioses, naced", "Nacen los Diez Divinos; pasarán eras antes de que sean lo bastante poderosos para articular el Universo y los Planos."],
    ["Grito y dragón", "Los Muktaatma gritan desde sus cárceles; el eco materializa los huevos de los primeros dragones."],
    ["Nacen los pueblos", "Los dioses Legales crean a los elfos (los primeros en ver la luz), después enanos, halflings y humanos. Los dioses del Caos crean elfos oscuros, orcos, gnolls…"],
    ["La llegada de la Llama", "Guerra cósmica entre la Llama (Valion) y la Sombra (Penumbra y Orcus). Las fuentes difieren: unas hablan de tablas, otras de victoria de la Llama; las deidades caóticas vencidas se exilian a las profundidades planares."],
    ["Armisticio y boda divina", "Valion se une a Aneirin; nacen el día, la noche y el tiempo. La masa del mundo se convierte en Valion."],
    ["La batalla de titanes y Primordiales", "Los Primordiales se liberan y los titanes los vuelven a encerrar. Los pueblos menores huyen y pierden la memoria de sus hogares."],
    ["La Marca de los Titanes", "Los titanes se retiran al extremo norte, crece una muralla de hielo y empiezan a menguar; algunos engendran a los gigantes."],
    ["Esmeril y el calendario", "Valion lleva la Llama a un gran bosque, funda Esmeril y comienza el calendario de Valion."]]) + "<p><em>Sobre los Primordiales casi no quedó memoria.</em></p>"),
("Los continentes", P(
    "Según estas tradiciones el continente primitivo se fragmentó en <strong>Valion, Cirinea, Zafiria y Ziyarid</strong>. Un Gran Cataclismo hundió el continente zafirio y devastó el mundo; otro partió la jungla de Cirinea, alzó las montañas Mukantagara y formó el archipiélago de Taranga. Las fuentes no coinciden en cuánto tiempo tardó cada cosa, así que el Director puede situarlo donde convenga.",
    "Marjalnegro es una pequeña región de Zafiria, al oeste de Valion, separada de ella por el mar desde el cataclismo; piratas y comerciantes cruzan de una costa a otra.")),
]

# ---------------------------------------------------------------- Los Diez Divinos
def dios(nombre, alin, ambito, nombres, simbolo, armas, anatema, credos, preceptos, iglesia, templo, nota):
    return P(f"<strong>Alineamiento:</strong> {alin} · <strong>Ámbito:</strong> {ambito}", f"<strong>Otros nombres:</strong> {nombres}") + _tabla(["Dato", ""], [
        ["Símbolo sagrado", simbolo], ["Armas consagradas", armas], ["Armas anatema", anatema], ["Credos", credos], ["Templo principal", templo]]) + \
        "<h3>Preceptos</h3>" + UL(preceptos) + "<h3>La iglesia</h3>" + P(iglesia) + "<h3>Para el Director</h3>" + P(nota)

DIOSES = [
("Legis", dios("Legis", "Legal", "Ley, justicia, comercio y conocimiento", "El Gran Juez, Señor de la Moneda, el Bibliotecario",
    "La balanza, un dije triangular de bronce, plata u oro según el rango; permite crear una moneda al día", "Martillos y espadas", "Látigos (esclavistas) y dagas (submundo criminal)",
    "Moneda, Justicia y Conocimiento", ["Jamás quebrantarás las leyes y siempre actuarás con justicia.", "Practicarás el comercio de manera justa y tus negocios serán limpios (aborrece la esclavitud y la estafa).", "Adquiere, descubre y recupera conocimiento para transmitirlo a otros."],
    "Los legisladores forman la iglesia más compleja y burocrática: decenas de rangos (juramentados, cuestores, honoratos, deanes, prefectos, penitenciarios, archiveros, tribunos…) y trámites que pueden durar meses. Aspirantes estudian años el <em>Codex Legum</em> y se examinan con el <em>Electio</em>, un juicio real. Sus templos son tribunales, bibliotecas y, un día a la semana, el «Mercadillo de Legis». Se cuenta que ninguno cae mientras reine la justicia dentro, y que se derrumba ante la menor injusticia. A su cabeza está el magistrado superior.",
    "Suus Lex, salón de justicia supremo",
    "Legis encaja como patrón de gremios, magistrados y eruditos, y como fuente de misterios (el Magno Codex). Su burocracia es un obstáculo con gracia: conseguir una audiencia puede ser una aventura en sí.")),
("Orión", dios("Orión", "Legal", "Viento, viaje, estrellas y mapas", "El Curioso, el Incansable, el Libre, Jinete Ventar",
    "La brújula de las estrellas, un disco ligero con la rosa de los vientos; invoca una brisa que refresca y aleja los malos olores", "Arcos y ballestas", "Armas pesadas y lentas (cuerpo a cuerpo de más de 3 kg)",
    "Libertad, Firmamento y Vientos", ["Camina, viaja y no eches raíces.", "Muévete liviano y deja que el viento te respalde.", "Las estrellas serán tu mejor alcoba (prefiere dormir al raso)."],
    "Casi no hay organización. Su autoridad es «El Nómada», un misterioso clérigo que no para de moverse y cuenta historias de maravillas y peligros a quien comparte su hoguera. Los cónclaves son raros y se convocan con un ave o un susurro del viento. No hay templos: hay altares en cruces de caminos, postes de los que se cuelgan prendas por un viaje seguro (si es sin regreso, la prenda corona el poste) y, entre los jóvenes, «Observatorios» acristalados para ver las estrellas.",
    "Encrucijada, un poste tallado de una encina bendecida en la confluencia de siete caminos",
    "Ideal para clérigos viajeros y exploradores. Colgar una prenda en un poste y que desaparezca es un buen presagio de cambio.")),
("Valion", dios("Valion", "Legal", "Luz, fuego y protección; rey de los dioses, el más venerado", "El Primer Hijo, el Luminoso, el Resplandeciente, Rey de Todos",
    "El disco solar, un aro de ocho puntas de oro (o pan de oro); varía según el rango", "Maza (poca sangre) y honda (arma del pueblo llano)", "Hacha y lucero del alba",
    "Sol, Sanación y Exorcismo de no muertos", ["Recibirás al alba la primera luz.", "Auxiliarás al menesteroso y escudarás al vulnerable.", "Concederás el descanso al no muerto y rezarás por su alma."],
    "Fuertemente jerarquizada. La encabeza el supremo sol, elegido por mayoría de dos tercios en cónclave por los Diecinueve Luceros, clérigos de alto rango repartidos por el mundo (dos en Reino Bosque, uno en Visirtán, otro en el lejano Endo…). Los luceros de las Marcas y de Reino Bosque son los más codiciados: allí la fe es más sólida.",
    "La Catedral Resplandeciente, de alabastros brillantes, lámparas de oro y retablos dorados",
    "Valion es el rival natural de Orcus. Si necesitas una iglesia poderosa, política y a veces corrupta, es esta. La herejía de unir a Valion y Aneirin en un solo ser se persigue con dureza.")),
("Leviatán", dios("Leviatán", "Neutral", "Océanos y abismos", "Dios de las Profundidades, Padre Oceánico, Deidad Abisal",
    "La caracola; cuanto mayor la que consiga, más respeto entre los suyos", "Tridente y cimitarra (mar y piratería)", "—",
    "Lobo de mar, Criaturas oceánicas y Abismos", ["Vive cerca del océano; él te proveerá.", "Rinde tributo apropiado a las profundidades abisales.", "El mar provee de una forma u otra."],
    "Casi sin estructura: cada clérigo responde solo ante el mar. Se distinguen por apelativos: la <strong>ballena blanca</strong> (la mayor), las <strong>orcas negras</strong> y los <strong>tiburones grises</strong>. Los santuarios son pobres capillas de litoral hechas con restos de naufragios; los más ermitaños viven en islas perdidas, barcos anclados o sumergidos. Solo quien respeta de verdad el mar puede ser sacerdote.",
    "El Galeón del Arrecife, un navío anclado para siempre en alta mar",
    "Patrón de marinos, piratas y gentes de costa. Rival de su hermano Rivulus. La ballena blanca casi nunca está donde la buscas.")),
("Nébula", dios("Nébula", "Neutral", "Magia y conocimiento arcano", "Señora de lo Arcano, la Diosa Mágica, la Maravillosa Artífice",
    "El novilunio, amuleto con forma de luna de material pálido (plata, adularia); no se lo quitan jamás", "Bastón y daga", "Espadas y hachas",
    "Magia, Arcanos y Enigmas", ["Los practicantes del arte son tus hermanos: respétalos.", "Preserva las maravillas mágicas del mundo y su conocimiento.", "La magia será tu primera y última compañera."],
    "Hermética y numerológica. Se divide en cinco <strong>Conciliábulos</strong>: de la Inmanencia, del Eterno Cosmos, del Monte Gnóstico, de la Psicoguardiana y de la Tercera Palabra. Se comunican con los Salones de las Cinco Encrucijadas (cinco espejos). Su máxima autoridad es la <em>bana-bhuidseach</em>, que convoca asambleas solo en casos extremos; cada cincuenta años, los cinco maestros de la llave reciben una convocatoria psíquica a la Torre de los Paradigmas. Sus templos parecen laboratorios de piedra jade con luces de colores imposibles.",
    "La Torre de los Paradigmas",
    "Sus clérigos son casi magos. Cuidado con los pactos de equilibrio: ver la semilla «Equilibrio en las torres».")),
("Rivulus", dios("Rivulus", "Neutral", "Ríos, lagos, lluvia y vida fluvial", "Padre Pescador, Maestro Fluvial",
    "La carpa de plata, colgante en forma de pez", "Lanza y dardos", "Tridente (símbolo de su hermano Leviatán), arcos y ballestas",
    "Agua dulce, Lluvia y Peces", ["Protegerás las fuentes de agua dulce y la fauna que las habita.", "Sé uno con el río; diluyéte en el lago.", "Las riadas y las lluvias torrenciales son de Rivulus: reverénciala."],
    "Informal e individualista. Su cabeza es el <strong>martín pescador</strong>, elegido en el único concilio conocido, el <em>Gran Afluente</em>, que se celebra junto a un río o lago importante cada cierto tiempo y cuyo desarrollo solo conocen sus sacerdotes (rumores de grandes festines). Sus santuarios son frágiles plataformas de ramas junto al agua.",
    "El Gran Afluente (lugar de concilio, sin sede fija)",
    "Útil para tramas de contaminación de aguas, sequías, riadas y enfrentamientos con la iglesia de Leviatán.")),
("Velex", dios("Velex", "Neutral", "Guerra, fuerza y honor", "Señor de las Batallas, el Honorable",
    "El juramento de hierro, hoja de espada de acero puro, pesada; tienen prohibido deshacerse de ella", "Cualquiera: cada clérigo elige un arma simbólica", "Ninguna",
    "Poder, Guerra y Honor", ["Ni un paso atrás.", "Las armas serán tus palabras.", "El honor será tu armadura."],
    "Organizada como un ejército regular. Su cabeza es el <strong>thane de los mil ejércitos</strong>; bajo él, oficiales, suboficiales y clérigos rasos con obediencia estricta. Sus juicios militares quedan dentro de la iglesia, sin intervención de Legis (una vieja protesta). Sus templos son bastiones de caliza o tapial con pendones y casamatas, de los lugares más seguros en tiempo de guerra.",
    "El Baluarte de la Última Colina",
    "Sus clérigos acompañan ejércitos y fronteras. El honor es un conflicto narrativo excelente: ¿qué hace un velexio ante una orden deshonrosa?")),
("Orcus", dios("Orcus", "Caótico", "Destrucción, no muerte y maldad", "El Gran Adversario, el Nigromante, el Destructor, la Antivida",
    "La matraca de huesos, hecha con el cráneo de alguien que el clérigo ha matado con sus manos; envuelve al portador en un aura roja", "Hacha y lucero del alba", "Mazas y martillos",
    "Maldad, Nigromancia y Destrucción", ["La no muerte es la verdadera vida.", "La piedad es para los débiles.", "El honor es una mentira; la palabra no vale nada."],
    "Su organización es una parodia de la iglesia de Valion, su archienemigo. La cabeza es el <strong>supremo necrosador</strong> (vestiduras negras y verdes). Tiene versiones oscuras de los cargos valionari: <strong>guadañas</strong> (clérigos de combate y magia dañina), <strong>banshees</strong> (administradores y cantores de salmos oscuros), etc. Sus templos son monumentos retorcidos de jaspe y obsidiana, llenos de púas, cadenas y luces verdosas.",
    "La Basílica de los Huesos Despreciados, un mausoleo con decenas de miles de muertos en sus criptas",
    "Antagonista clásico de campañas largas. Su corrupción de la iglesia de Valion (y viceversa) es un buen motor de tramas.")),
("Penumbra", dios("Penumbra", "Caótica", "Sombras, mentira, robo y veneno", "Asesina Sibilina, Señora de las Sombras, la Venenosa Impostora, la Ladrona",
    "La piedra sombra, medallón de obsidiana u ónice que no refleja el brillo; permite manipular la propia sombra", "Dagas y ballestas ligeras", "Armas grandes y pesadas (nada que no quepa en una bota o bajo una capa)",
    "Sombras, Embustes y Venenoso", ["La verdad es relativa, la mentira es más auténtica.", "En las sombras nadie puede verte.", "No subsistas de tu trabajo, sino del sudor de los estúpidos."],
    "Funciona como un gremio de religiosos. Su dirigente es <strong>maese tiniebla</strong>, cuya identidad es un misterio (puede ser una figura legendaria o un suplente: entre los años 506 y 508 c.V. fueron dos kobolds bajo una capa). Sus templos están tan ocultos que no se hallan sin una indicación concreta.",
    "Oculto; el Director lo sitúa donde quiera. En el Inframundo, su palacio es Tenebras",
    "En la Suboscuridad se la adora como Dregol, la Tejedora. Es la patrona natural de gremios de ladrones y tramas de engaño.")),
("Taranis", dios("Taranis", "Caótico", "Tormentas, furia y venganza", "Malleus Tormentosa, Señor de la Venganza, el Dios Colérico",
    "La cicatriz de relámpago, una roca o madera con una grieta carbonizada por un rayo: no se fabrica, se encuentra, y así escoge Taranis a los suyos; los ojos del clérigo chisporrotean", "Martillo de guerra y espada bastarda", "Dagas y hondas (armas pequeñas)",
    "Tormenta, Ira y Venganza", ["¡Exponte a la tormenta, cobarde!", "¡No te contengas, libera tus emociones!", "¡Jamás dejes una afrenta sin responder!"],
    "Jerarquía cohesionada y leal. Por encima de todos, el <strong>cabeza de trueno</strong>, que se sienta en el Trono de las Tormentas; bajo él los <strong>thanes</strong> (uno por reino) y los <strong>djalmor</strong> (autoridades provinciales). Cada cinco años convoca el Consejo de la Ira y la Venganza. Los templos se alzan donde el clima o la geología son extremos: cumbres con tormentas, llanuras de tornados, cerca de volcanes.",
    "El Trono de las Tormentas",
    "Para sus fieles reprimir las emociones es una ofensa al dios. Fuente de historias de venganza heredada.")),
]

TZAR = P("<strong>Tzar, el Dragón Bicéfalo</strong> (también «el Dios Disconforme», nombres surgidos fuera de su iglesia) es una deidad joven, nacida durante la historia de Valion, y su fe es discreta y nueva. Sus fieles no han mostrado inclinación por ningún eje moral: se les ve junto a canallas y junto a aspirantes a santos, por lo que muchos lo consideran Neutral.",
    "Su doctrina mira en dos direcciones a la vez: <em>«todo lo pasado fue mejor, mira al ayer»</em> y <em>«el futuro trae promesas, reverencíalo»</em>, mientras <em>«el hoy es hostil, incomprensible, absurdo»</em>. Ingresar al sacerdocio no exige estudio: el aspirante se presenta y se le acepta, sin preguntas, pero debe renunciar a toda su vida anterior (familia, amistades, compromisos). Muchos llegan hartos del mundo y buscan retirarse a «una inmensa franja gris».") + \
    _tabla(["Dato", ""], [["Símbolo", "El <em>draco ianus</em>: dos cabezas de dragón simétricas que miran en direcciones opuestas, de cualquier material"], ["Armas consagradas", "Bumerán y mayal de doble cabeza"],
    ["Armas anatema", "Las que solo van en una dirección: arcos, ballestas y arrojadizas salvo el bumerán"], ["Credos", "Aparecen en el suplemento original junto con su regla propia"], ["Templo principal", "El Analéptikon"]]) + \
    P("Todo templo de Tzar debe llevar a la vista, en el exterior, la efigie del dragón bicéfalo, sea cual sea el material o el estilo. La fe casi no se implica en los problemas del presente, por lo que le cuesta organizarse.")

VARIOS = [
("El Hacedor", P("El Hacedor es el padre de los Diez, y duerme. Pocos se atreven a decir que existe; para otros, es un dios indolente y holgazán, patrón de gandules y tunantes, que tienen un dicho: <em>«Que el Hacedor impida que trabaje un solo día de mi vida»</em>. Solo cuando despierte se juzgará si las criaturas merecen seguir existiendo.")),
("Aneirin", P("La Dama Luna, esposa de Valion, nacida del sueño del Hacedor al pasar la luna. La teología discute si es la noche, complemento del día de Valion (y juntos representan el ciclo del tiempo), o una diosa independiente eclipsada por su esposo. Una secta sostiene que Aneirin y Valion son el mismo ser con dos rostros, herejía perseguida con dureza por la iglesia de Valion.",
    "Su culto es doméstico: protectora del hogar y la familia, con pequeños altares en rincones de casa. Hoy surgen movimientos liderados por mujeres que reclaman para ella un lugar como Reina Divina junto a Valion; llevan tintes simbólicos en la piel y predican en plazas, y algunos sectores las miran con recelo.")),
("Deceval", P("Hija de Valion y Aneirin, fue secuestrada por Sa'Nna (en realidad Penumbra enmascarada) y encerrada en el semiplano <strong>Vermigor</strong> para corromperla y herir a sus padres. Pero heredó la fortaleza de Valion y la entereza de Aneirin y se convirtió en la diosa de la Luz y el Bien, necesaria en un lugar tan oscuro. El Director decide si en Valion se sospecha siquiera su existencia; de existir, su culto sería minoritario y hasta herético para los fundamentalistas valionari.")),
("Dregol, la Tejedora", P("Tras perder la guerra cósmica, Penumbra se exilió a la Suboscuridad y, por soledad y entretenimiento, dio vida a los elfos oscuros, los <em>Dul'Thar</em> o <em>duzar</em>. Estos la llamaron <strong>Dregol</strong>, «Tejedora», y la representan como una araña matriarcal de obsidiana. Rige la sociedad duzari a través de una estructura matriarcal con sacerdotisas en la cima y rituales impíos (orgías, alucinógenos y peores excesos). Más detalle en el suplemento <em>La ciudad de Xorandor</em>.")),
("Isephan, el Rey Conejo", P("Deidad menor de los gnomos, que viven en madrigueras junto a topos, comadrejas y conejos. Para ellos todos los conejos del universo sirven a Isephan, un conejo gigantesco y ágil con poderes telepáticos que les transmite edictos. Los gnomos temen que un día ordene un ataque masivo de millones de conejos a los pueblos civilizados, por eso lo apaciguan: en primavera, durante la cría, está prohibido comer su carne hasta el verano. El <strong>Día del Rey Conejo</strong> se disfraza a los niños, se les dan zanahorias asadas con chocolate y se levanta una efigie del dios hecha con pelo de muda; se cree que es la época del año con más embarazos.")),
("Aithra y los Muktaatma", P("Los cinco Elementos Fundamentales siguen vivos, encerrados en distintos planos (Pyriah, Quala, Lapeesi y Aventio) o libres, como Aithra, la Muktaatma del Éter, que recorre la masa del mundo y es la sustancia misma de la magia. Los cultos a elementos primordiales y los exclérigos «descorazonados» pueden acabar en brazos de entes antiguos y olvidados.")),
("Dioses de más lejos", P("Valion no es el único sitio con dioses. En <strong>Marjalnegro</strong> (Zafiria, al oeste), tras la caída del Imperio Refulgente, cuyos dioses eran una familia corrupta de pasiones humanas, se mezclaron creencias: Thor entre los ostrobardos del Salvaje Norte, Thoth en el Sur Resplandeciente, Manann entre los piratas vasanios y Solus Invicto como último resto religioso del Imperio. "
    "Los ostrobardos tienen su propio panteón; el Gran Reino practica un culto casi monoteísta; elfos y enanos conservan sus dioses ancestrales con diferencias regionales. Para más detalle, los suplementos de Marjalnegro.")),
]

IGLESIAS = [
("La vida clerical", P("Un clérigo parte de una vocación hacia un dios concreto, innata, sobrevenida por un hecho relevante o una revelación silenciosa. Elige uno de los Diez como patrón; puede rezar a otros ocasionalmente, pero su alma pertenece a su dios. Cada deidad rige tres <strong>credos</strong> (aspectos de su mística) y el clérigo elige uno al ordenarse.",
    "Cada iglesia impone <strong>preceptos</strong>; quebrantarlos o actuar contra el alineamiento del dios trae castigos. Un clérigo que se aparta del camino pierde sus poderes: puede hacer penitencia o buscar redención. Quien prefiere no hacerlo empieza otra clase en nivel 1 conservando sus PG hasta alcanzar el nivel que tenía, pero será evitado por su fe y otras de su alineamiento. Muchos expulsados se convierten en <strong>descorazonados</strong>: seres rotos que aún aman a su dios, se retiran a sitios apartados y se mortifican hasta morir; otros caen en cultos a entidades antiguas y olvidadas.",
    "Todo clérigo porta el <strong>símbolo sagrado</strong> de su dios, fijado en el único cónclave de todas las fes mayores, el <em>Sínodo de la Absolutidad</em>. Cada fe tiene un templo principal; el suplemento no los sitúa, para que cada Director los ubique donde quiera.")),
("Jerarquías y templos principales", _tabla(["Dios", "Cabeza de la fe", "Templo principal", "Carácter de la iglesia"], [
    ["Legis", "Magistrado superior", "Suus Lex", "Compleja y burocrática"],
    ["Orión", "El Nómada", "Encrucijada (poste en siete caminos)", "Nómada e informal"],
    ["Valion", "Supremo sol (elegido por los Diecinueve Luceros)", "Catedral Resplandeciente", "Muy jerarquizada"],
    ["Leviatán", "Ballena blanca", "Galeón del Arrecife", "Individualista"],
    ["Nébula", "Bana-bhuidseach", "Torre de los Paradigmas", "Hermética, cinco Conciliábulos"],
    ["Rivulus", "Martín pescador (concilio del Gran Afluente)", "—", "Informal"],
    ["Velex", "Thane de los mil ejércitos", "Baluarte de la Última Colina", "Militar"],
    ["Orcus", "Supremo necrosador", "Basílica de los Huesos Despreciados", "Parodia de la iglesia de Valion"],
    ["Penumbra", "Maese tiniebla", "Oculto", "Gremio de religiosos"],
    ["Taranis", "Cabeza de trueno (con thanes y djalmor)", "Trono de las Tormentas", "Vertical y leal"],
    ["Tzar", "—", "Analéptikon", "Casi sin estructura"]])),
("Dioses y alineamiento", P("Los dioses obedecen al eje de Ley y Caos igual que los mortales: los clérigos tienen el alineamiento de su dios.") + _tabla(["Alineamiento", "Dioses"], [["Ley", "Legis, Orión, Valion"], ["Neutralidad", "Leviatán, Nébula, Rivulus, Velex (Tzar, según se interpreta)"], ["Caos", "Orcus, Penumbra, Taranis"]]) +
    P("Cuando se rompe un precepto o el alineamiento, los castigos varían: lo habitual es penitencia o una búsqueda de redención; solo las faltas graves y flagrantes provocan la ira divina.")),
]

SEMILLAS = [
 ("Legis", [("Tribunal perdido", "Ruinas de un salón de justicia con un juez espectral que somete a los visitantes a juicios imposibles y los encierra en un plano prisión; hay oro de fianzas."),
            ("Un contrato en malos términos", "Un gremio firmó con un demonio sin leer la letra pequeña: ahora todo beneficio es reclamado por el infernal."),
            ("La biblioteca sumergida", "Una academia y su biblioteca se hundieron en el mar; los sellos se debilitan y las criaturas abisales de Leviatán la custodian.")]),
 ("Orión", [("Cielo robado", "Un hechicero demente cubrió el firmamento del valle con una lona mágica para controlar el clima."),
            ("La catedral ambulante", "Una facción excéntrica construyó un templo sobre ruedas gigantes; El Nómada duda de la aprobación de Orión."),
            ("La caravana del exceso", "Unos buhoneros arrasan el oro del pueblo con compras compulsivas; los compradores no pueden desprenderse de lo comprado y se agotan bajo su peso.")]),
 ("Valion", [("El amanecer que no llegó", "Un pueblo lleva cinco días sin luz en el suelo: una entidad oscura selló la luz en un plano paralelo."),
             ("Los hijos de la Llama Gris", "Una caravana de refugiados protege a un niño que cura con una palabra; facciones oscuras lo persiguen."),
             ("Los que no mueren en Estelgrís", "Los muertos de un pueblo minero se alzan al ser enterrados: el odio de un sacerdote de Orcus ejecutado allí impide su descanso.")]),
 ("Leviatán", [("El templo-barco fantasma", "Un galeón-templo apareció encallado, sin clérigos y con criaturas de coral y hueso alrededor."),
               ("Un tributo engañoso", "Una compañía mercante ofreció a Leviatán riquezas falsas: ¿lo sabían o los sobornan para que callen?"),
               ("Corsarios de Leviatán", "Clérigos asaltan naves esclavistas para liberar prisioneros y ofrecer el oro al mar, sin saber que una de ellas lleva una reliquia del dios.")]),
 ("Nébula", [("Equilibrio en las torres", "Dos magos, uno legal y otro caótico, se atacan sin matarse por un pacto con Nébula; llegan paladines de Valion a ejecutar al caótico."),
             ("El sepulcro del arcanista", "La iglesia quiere recuperar el bastón de un mago legendario antes de que unos saqueadores abran su tumba."),
             ("El silencio de Nébula", "Un campo antimagia rodea una isla y se expande hacia el continente.")]),
 ("Rivulus", [("Lago envenenado", "Las aguas se enturbian y enferma la gente; la pista lleva a una mina donde unos humanoides vierten algo tóxico."),
              ("El penitente del agua", "Un anciano sacerdote busca la Cascada del Umbral para su última comunión mientras un ente sombrío lo persigue."),
              ("El culto de la riada", "Una secta radical prepara una riada para «limpiar» la codicia de la comarca, con aliados acuáticos.")]),
 ("Velex", [("El bastión caído", "Un clérigo de Velex sigue luchando solo en una fortaleza tomada por orcos: «Vivo. Muriendo. Gloria»."),
            ("Diplomacia con hierro", "Un sacerdote velexio reta a duelo a los asistentes a una cumbre; asegura que hay un traidor que solo el acero desenmascara."),
            ("El caballero caído", "Un paladín acusado de asesinato exige juicio por combate; hay poco tiempo para investigar.")]),
 ("Orcus", [("El cultivo de los caídos", "Un nigromante «cultiva» a los muertos de la peste para reconstruir un pueblo; los vecinos empiezan a verlo con buenos ojos."),
            ("Sacrificios", "Un clérigo mantiene prisioneros para sacrificar; ha entregado su corazón a una criatura ancestral oculta en las catacumbas."),
            ("Campeón del mal menor", "Un antiguo paladín de Orcus quiere redimirse matando a su maestro nigromante, que contrata a los PJ para cazarlo.")]),
 ("Penumbra", [("Mentiras urgentes", "Un documento falso enfrenta a dos ciudades; para corregirlo hay que reescribirlo con la Pluma del Destino."),
               ("El culto del eclipse", "Durante un eclipse lunar un culto busca tres objetos malditos para sumir la ciudad en sombras perpetuas."),
               ("Los cien embaucadores", "Un concurso del submundo ofrece un artefacto bendecido, y es en realidad un timo para quedarse con los botines.")]),
 ("Taranis", [("La carcajada del dolor", "Un sacerdote torturado maldice la ciudad: cada emoción reprimida atrae una calamidad."),
              ("La montaña del rayo", "Un clérigo no regresa de una cumbre tormentosa donde buscaba una «epifanía eléctrica»."),
              ("La espada vengativa", "Un paladín murió sin vengarse y su alma quedó en su espada, que ahora exige a los PJ concluir la venganza.")]),
 ("Tzar", [("La fortaleza silente", "Ruinas donde no crece la hierba ni sopla el viento; un códice perdido con los ritos originales."),
           ("La ciudad que no recuerda", "Cada día los vecinos despiertan sin recuerdos y no hay registros de que la ciudad existiera."),
           ("Heraldos del horizonte", "Tres viajeros de un futuro posible buscan la Llama de la Transición para evitar una catástrofe.")]),
]
def semillas():
    h = P("Tres ideas de aventura por dios, resumidas.")
    for dios_, ss in SEMILLAS:
        h += f"<h3>{dios_}</h3>" + UL([f"<strong>{t}.</strong> {d}" for t, d in ss])
    return h

# ---------------------------------------------------------------- Cronología
CRONO_FUENTE = ("<p><em>Resumen de la línea de tiempo «La Marca del Este: cronología» (logoff.github.io/lmde-timeline), que reúne fechas del Gazetteer y otros suplementos. "
                "Las fechas son <strong>C.V.</strong> (Calendario de Valion; los elfos oscuros usan el de la Venganza, <strong>a.V.</strong>). Donde las fuentes se contradicen, se indica.</em></p>")
ERAS = [
("Tiempos inmemoriales", [
 ["—", "La esfera primigenia estalla con el «Hágase». Dominan los Primordiales."],
 ["—", "El Hacedor separa el caos para formar la Ley y crea a los Muktaatma, que encierran a los Primordiales."],
 ["—", "El Hacedor duerme tras crear a los Diez Divinos. Aithra da origen a la magia. (El prólogo de «Dioses y clérigos» ordena esto de otra forma.)"],
 ["—", "Valion trae la Llama, ilumina Penumbra y funda los Luceros en Esmeril; las fuentes no coinciden en el orden."],
 ["—", "Guerra de Luz y Sombra, con dos desenlaces en «Dioses y clérigos»: tablas (p. 8) o victoria de la Llama (p. 44)."],
 ["—", "Armisticio de los dioses; Valion se casa con Aneirin y nacen el día, la noche y el tiempo; la masa del mundo se convierte en Valion."],
 ["—", "El grito de los Muktaatma materializa los huevos de los primeros dragones."],
 ["—", "Los dioses crean a los primeros pueblos (elfos, enanos, elfos oscuros, orcos, gnolls…). Penumbra crea razas en su Palacio de las Sombras y les enseña la maldad."],
 ["—", "El continente primitivo se fragmenta en Valion, Cirinea, Zafiria y Ziyarid."],
 ["—", "El Gran Cataclismo hunde el continente zafirio; otro cataclismo parte la jungla de Cirinea, alza las montañas Mukantagara y forma el archipiélago de Taranga."],
 ["—", "Los Primordiales se liberan y los titanes los vuelven a encerrar; los titanes se retiran al norte (Marca de los Titanes) y nacen los gigantes."],
 ["—", "Nace Tzar, el dragón bicéfalo, deidad joven."]]),
("Antes del Calendario de Valion", [
 ["−1384 a −1382", "Los Arkenai llegan a Shar-drosa, Talice es asesinada y se establecen en Xorandor."],
 ["−1363", "Estratificación social en casas nobles."],
 ["−1268", "Incursión aboleth: se crean las Puertas, la Academia de Zhaun, las patrullas de túnel y la esclavitud."],
 ["−1057", "Se construye Orb'Inthig, templo a Penumbra, y empieza el reinado matriarcal."],
 ["−970 / −969", "Penumbra llama al Largo Viaje; Xorandor queda abandonada. Primer amanecer de Valion y Guerra de los Hermanos."],
 ["—", "Guerra del Farallón de los Gigantes; los enanos se establecen en Losang-Ranpa; fundación de Moru; las fraguas convierten el lago en el Lamedal; Kang unifica a los pastores; primeros pobladores de Endo."],
 ["−70 (1 a.V.)", "Fin del Largo Viaje, expulsión a la Suboscuridad y Pacto de la Sangre, origen del calendario de la Venganza."],
 ["−9 (62 a.V.)", "Los elfos oscuros regresan a Xorandor, nace el Consejo de la Araña y despierta Xarzgusul."]]),
("1–100 C.V.", [
 ["1", "Valion funda Esmeril y comienza el calendario."],
 ["≈5", "Gurudas funda Sundar."],
 ["53 (123 a.V.)", "La casa Gress aniquila a la Maru en Xorandor."],
 ["—", "Guerra de las Castas, fundación de Ming, Nefertem faraón de Neferu, Guerras Trasgo (destrucción de Calvera), alianza entre humanos y elfos, batalla de trasgos y elfos, ataque a Myrthis, primer rey mono de Barambali y Usumgali-gali."]]),
("100–200 C.V.", [
 ["105 (175 a.V.)", "Termina la Pirámide Negra y empiezan las razias a la superficie."],
 ["122", "Terremoto en Xorandor y hallazgo de galerías con metales preciosos."],
 ["144–146", "Guerra del Guante de Hierro (guerra civil en Xorandor), ataque de Sund, «diezmo de la vergüenza» y comienzo del Siglo del Edicto."],
 ["—", "Fundación de Utmose, rebelión de Khaboras (Día de la Ruina), cisma de los hombres cobra y Reino Cobra, fundación de Marvalar, expulsión de los gnolls de Montrasgo y nacimiento de Seif-Al-Din."],
 ["≈200", "Fundación de Salmanasar."]]),
("200–300 C.V.", [
 ["210–222", "Fundación, arrasamiento y refundación de Robleda; Alianza del Roble."],
 ["211", "Seif-Al-Din es califa de Visirtán y funda Urusal-Din."],
 ["231", "Primer Consejo del País de Nirmala y fundación de Rangaraján."],
 ["267 (337 a.V.)", "Entran devoradores de intelecto en Xorandor y se purga la Hermandad Psiónica."],
 ["—", "Batalla de Pasoraudo y nacimiento de Reino Bosque; la espada Fatana y el reinado de Iras; Ungoloz y coronación de Uriens; batalla de Kusandra."]]),
("300–400 C.V.", [
 ["308 (378 a.V.)", "Año del Rencor en Xorandor."],
 ["312", "Fundación de Ôsman."],
 ["342 (412 a.V.)", "Sequía del río Feyr y guerra por los manantiales."],
 ["391", "Ataque de elfos oscuros a Marvalar."],
 ["393", "Salmanasar se constituye en república."],
 ["—", "Piratas en el mar del Dragón, fundación de Augelmir, Alameda, Carda y Nidaros, descubrimiento del Valle Sagrado, ataque de Ungoloz a Robleda, Ûr-Gumla y Pacto de Hierro entre los Ermegar y los Vangelos (anterior a 527)."]]),
("400–527 C.V.", [
 ["401 (420)", "Batalla del Río Sombrío; el Gazetteer da 401 en la p. 72 y 420 en la p. 68."],
 ["413 (483 a.V.)", "Tres gusanos púrpura atacan Xorandor."],
 ["—", "Guerra de Dormunder y fundación de la nación de Dormunder."],
 ["506–508", "Dos kobolds bajo una capa ejercen de maese tiniebla."],
 ["527", "Batalla del Sagrario o de los Tres Ejércitos; se cierra la Puerta Negra."]]),
("Era de la Exploración", [
 ["—", "Prosperidad de Reino Bosque, Esmeril y Visirtán; comienza la Era de la Exploración."],
 ["≈547", "Coronación de Aura Tiberias Vigdis I."],
 ["—", "Reginbrad es duque de Robleda; Varos Ermegar recibe su título; Aura Valeris Vigdis II sube al trono."]]),
]

def _mk(mkid, pack, nombre, paginas, orden):
    jid = mkid(f"{pack}:{nombre}")
    pgs = []
    for i, (t, html) in enumerate(paginas):
        pid = mkid(f"{pack}:{nombre}:{t}")
        pgs.append({"_id": pid, "name": t, "type": "text", "title": {"show": True, "level": 1}, "text": {"format": 1, "content": html}, "image": {}, "video": {"controls": True, "volume": 0.5},
                    "src": None, "system": {}, "sort": (i + 1) * 100000, "ownership": {"default": -1}, "flags": {}, "_stats": _stats(), "_key": f"!journal.pages!{jid}.{pid}"})
    return {"_id": jid, "name": nombre, "pages": pgs, "folder": None, "sort": orden * 100000, "ownership": {"default": 0}, "flags": {}, "categories": [], "_stats": _stats(), "_key": f"!journal!{jid}"}

def diarios(mkid, pack):
    panteon = _tabla(["Dios", "Alineamiento", "Ámbito", "Símbolo", "Credos"], [
        ["Legis", "Legal", "Ley, comercio, conocimiento", "Balanza", "Moneda · Justicia · Conocimiento"],
        ["Orión", "Legal", "Viento, viaje, estrellas", "Brújula de las estrellas", "Libertad · Firmamento · Vientos"],
        ["Valion", "Legal", "Luz, fuego, protección", "Disco solar", "Sol · Sanación · Exorcismo de no muertos"],
        ["Leviatán", "Neutral", "Océanos y abismos", "Caracola", "Lobo de mar · Criaturas oceánicas · Abismos"],
        ["Nébula", "Neutral", "Magia", "Novilunio", "Magia · Arcanos · Enigmas"],
        ["Rivulus", "Neutral", "Ríos, lagos, lluvia", "Carpa de plata", "Agua dulce · Lluvia · Peces"],
        ["Velex", "Neutral", "Guerra, honor", "Juramento de hierro", "Poder · Guerra · Honor"],
        ["Orcus", "Caótico", "No muerte, destrucción", "Matraca de huesos", "Maldad · Nigromancia · Destrucción"],
        ["Penumbra", "Caótico", "Sombras, crimen", "Piedra sombra", "Sombras · Embustes · Venenoso"],
        ["Taranis", "Caótico", "Tormenta, venganza", "Cicatriz de relámpago", "Tormenta · Ira · Venganza"]])
    out = [
      _mk(mkid, pack, "Cosmogonía de Valion", [(t, (FUENTE if i == 0 else "") + h) for i, (t, h) in enumerate(COSMOGONIA)], 1),
      _mk(mkid, pack, "Los Diez Divinos", [("El panteón de un vistazo", FUENTE + panteon)] + [(n, FUENTE + h) for n, h in DIOSES] + [("Tzar, el Dragón Bicéfalo", FUENTE + TZAR)], 2),
      _mk(mkid, pack, "Iglesias y clérigos", [(t, (FUENTE if i == 0 else "") + h) for i, (t, h) in enumerate(IGLESIAS)], 3),
      _mk(mkid, pack, "Otros dioses y cultos", [(t, (FUENTE if i == 0 else "") + h) for i, (t, h) in enumerate(VARIOS)], 4),
      _mk(mkid, pack, "Semillas de aventuras divinas", [("Treinta ganchos", FUENTE + semillas())], 5),
      _mk(mkid, pack, "Cronología de Valion", [(t, (CRONO_FUENTE if i == 0 else "") + _tabla(["Año", "Suceso"], f)) for i, (t, f) in enumerate(ERAS)], 6),
    ]
    return out

def build(g):
    mkid = g["mkid"]
    for pack in ("aventuras-suplemento-lore", "cronicas-suplemento-lore"):
        g.setdefault("journals", {}).setdefault(pack, []).extend(diarios(mkid, pack))
