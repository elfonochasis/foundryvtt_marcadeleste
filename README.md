[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/B0B83H7BQ)

# La Marca del Este para FoundryVTT

> **Sistema oficial**, publicado con la autorización expresa de la editorial. *La Marca del Este* y sus textos pertenecen a sus autores y editoriales; para jugar necesitas los manuales originales. El sistema lo recuerda al iniciar un mundo.

[![Última versión](https://img.shields.io/github/v/release/elfonochasis/foundryvtt_marcadeleste?label=versi%C3%B3n)](https://github.com/elfonochasis/foundryvtt_marcadeleste/releases/latest)
![Foundry v13–v14](https://img.shields.io/badge/Foundry-v13%20%E2%80%93%20v14-orange)
[![Descargas](https://img.shields.io/github/downloads/elfonochasis/foundryvtt_marcadeleste/total?label=descargas)](https://github.com/elfonochasis/foundryvtt_marcadeleste/releases)

Sistema de [FoundryVTT](https://foundryvtt.com) (v13 y v14) para **La Marca del Este** en sus tres ediciones jugables:

| Juego | Motor | Resumen |
|---|---|---|
| **Aventuras en la Marca del Este** (Caja Roja) | `osr` | CA descendente (base 9) o ascendente, THAC0, 5 tiradas de salvación, tiradas bajo característica, turnos de exploración de 10 minutos. |
| **Crónicas de la Marca** | `d20` | CA 10, bono de ataque, salvaciones y pruebas contra ND (12 CP / 18 CS + GD), categorías primarias y secundarias, carga en VE/LC, rondas de 1 minuto. |
| **Aventuras en la Marca Estelar** | `estelar` | Ciencia ficción sobre la base de Aventuras: CA ascendente (10 + armadura + DES), ataque 1d20 + BA, 5 salvaciones propias (veneno, aparatos alienígenas, radiación, aliento, psiónica), habilidades 1d6 ≤ nivel, mutaciones, poderes psiónicos con puntos de poder, biogeles y créditos. |

En Crónicas, la especie modifica la **puntuación** de las características (p. ej. elfo +1 DES y −1 CON); la hoja muestra tu puntuación base y un distintivo con el ajuste, y el modificador sale de la puntuación final. Toda la interfaz está en español y cada juego queda aislado del otro (hojas, reglas y compendios).

> **Criterio de diseño:** solo se automatiza lo que aparece en los manuales. No hay reglas inventadas, y cada automatismo se puede desactivar en los ajustes (ver [Ajustes](#ajustes)).

![Ficha de personaje, pestaña Combate](docs/img/combat.png)
![Ficha de Crónicas, pestaña Combate](docs/img/cronicas-ficha.png)

> Las capturas de este documento son renderizados de las plantillas y estilos reales del sistema con datos de ejemplo; el aspecto dentro de Foundry puede variar ligeramente según el tema y la versión.

## Índice
1. [Instalación](#instalación)
2. [Primeros pasos](#primeros-pasos)
3. [La ficha de personaje](#la-ficha-de-personaje)
4. [Combate](#combate)
5. [Conjuros y tablas](#conjuros-y-tablas)
6. [Rasgos, usos y descanso](#rasgos-usos-y-descanso)
7. [Equipo, contenedores y dinero](#equipo-contenedores-y-dinero)
8. [Monstruos, ayudantes, compañeros y monturas](#monstruos-ayudantes-compañeros-y-monturas)
9. [Tokens](#tokens)
10. [Herramientas del Director](#herramientas-del-director)
11. [Diario del personaje](#diario-del-personaje)
12. [La Marca Estelar](#la-marca-estelar)
13. [Macros](#macros)
14. [Compendios](#compendios)
15. [Ajustes](#ajustes)
16. [Reglas no incluidas](#reglas-no-incluidas)
17. [Soporte y otros sistemas](#soporte-y-otros-sistemas)
18. [Desarrollo y publicación](#desarrollo-y-publicación)
19. [Créditos](#créditos)

## Resumen de sesión (Director)

En **Herramientas del Director** hay una sección «Resumen de sesión». El sistema anota solo (lo registra el Director conectado):
enemigos que caen a 0 PG (agrupados, con su PX; no cuentan ayudantes, compañeros ni monturas), PX recibidos por cada personaje,
objetos (armas, armaduras, equipo y consumibles) que entran en sus hojas, dinero ganado y gastado, y subidas de nivel.
Botones: **Publicar en el chat**, **Ver solo yo** (susurro al Director), **Guardar en diario** y **Nueva sesión** (borra el registro).
Si los PX de los enemigos superan los repartidos, avisa de los PX pendientes y «Poner en PX» los copia al campo de reparto.
Macros: `game.marca.sessionSummary()`, `game.marca.sessionJournal()`, `game.marca.newSession()`.

## Instalación
En Foundry: **Sistemas de juego → Instalar sistema → URL del manifest**:

```
https://github.com/elfonochasis/foundryvtt_marcadeleste/releases/latest/download/system.json
```

Crea un mundo con este sistema. Al entrar por primera vez, el Director elige el juego en **Configuración → Ajustes del juego → Juego / Variante de reglas** (requiere recargar). Cada commit en `main` genera una versión nueva; Foundry avisa de la actualización y el Director recibe un resumen de cambios (desactivable).

La [wiki](https://github.com/elfonochasis/foundryvtt_marcadeleste/wiki) explica cómo se usa el sistema en Foundry: la hoja, las tiradas, las herramientas del director y los ajustes.

## Primeros pasos
1. **Crea un Actor** de tipo personaje. Pulsa la **varita** de la cabecera para abrir el **asistente de creación**: tira características (Aventuras: 3d6 por orden o 4d6 opcional; Crónicas: 3d6 ×6 con asignación sugerida o libre), elige clase y especie, calcula los PG iniciales y el dinero inicial según el manual.
2. **Clase y especie** se asignan arrastrándolas a las ranuras de la cabecera o con *Elegir*. Se crean automáticamente los **rasgos** del nivel actual; al **subir de nivel** se añaden los nuevos y se anuncian en el chat. La segunda clase (Crónicas) usa la mitad del nivel.
3. **Arrastra** armas, armaduras, equipo y conjuros desde los compendios. Los conjuros se memorizan arrastrándolos a su nivel.
4. Para jugar, el Director coloca tokens y usa las [herramientas del Director](#herramientas-del-director).

## La ficha de personaje
Hoja plana y tipográfica (papel claro con tinta oscura; en Estelar, fondo oscuro con acento ámbar) y seis pestañas: **Ficha** (características, salvaciones y datos derivados), **Combate**, **Equipo**, **Conjuros** (solo los juegos con magia), **Rasgos** y **Biografía**. En Estelar se añade **Habilidades**. Si las pestañas no caben en una fila, pasan a una segunda.

La pestaña de características muestra, bajo las seis características, el equipo en uso (armas con ataque y daño, y armaduras). Con la ventana ancha (780 px o más) la ficha pasa a una barra lateral: el retrato ocupa todo el ancho de la barra (cuaderno de cuero en Aventuras, arco de hierro en Crónicas, óvalo holográfico en Estelar), con la CA, la iniciativa, el movimiento, las ranuras de clase, el nivel y las barras de PX y PG debajo, y las pestañas arriba a la derecha. En ventanas estrechas vuelve a la cabecera horizontal. Los enlaces a objetos, conjuros y tiradas incrustadas (en tarjetas de chat y descripciones) llevan colores propios de cada juego, siempre legibles. Tamaño por defecto: 1000 × 880. El retrato, sin marco, es el fondo de toda la barra, con un filtro de color y los datos encima; barra, pestañas y contenido comparten materiales (cuero y tinta, hierro y carmesí, cristal cian).

- **Cabecera:** retrato, clase y especie, nivel, barras de PX y PG, CA, iniciativa y movimiento. Aviso de «Subir de nivel» cuando los PX alcanzan el siguiente nivel (desactivable).
- **PG y Constitución:** si cambias la CON de un personaje con clase y eso cambia su bonificador, los PG máximos y actuales se reajustan al momento (bonificador × niveles que tiraron dado; mínimo 1 PG máximo) y se avisa con una notificación. En Crónicas el movimiento base lo da la especie (humano y elfo 10 m, enano, gnomo y halfling 6 m) mientras no lo cambies a mano.
- **Aventuras:** característica → tirada bajo el valor; 5 salvaciones calculadas desde la clase (editables); THAC0 o BA (CA descendente/ascendente, ajuste).
- **Crónicas:** característica → d20 + modificador + nivel + especie contra ND; casilla CP por característica, bonos de especie, botón de salvación por característica, resumen de BA, LC y VE.
- **Modificadores guardados** (pestaña Combate): situaciones del tipo «+2 contra veneno» que aparecen como casillas al tirar.
- **Mayús + clic** en cualquier tirada (salvación, ataque, daño, conjuro, objeto) pide un modificador adicional.
- **Rasgos físicos e idiomas** (pestaña Notas, todos los juegos): altura, peso, sexo, edad, cabello, ojos, marcas e idiomas.
- **Habilidades extendidas** (Aventuras) / **habilidades secundarias** (Crónicas): pestaña «Habilidades» con el listado del Compendio. En Aventuras, 4 + bono de INT + 3 por nivel sobre el 1.º puntos a repartir; 1d20 ≤ característica + puntos. Se activan en los ajustes (o aparecen si el personaje ya tiene habilidades).
- **Maestría en armas** (Aventuras, opcional): las 42 tablas del Compendio, opciones por clase y nivel (guerreros 4 al nivel 1, el resto 2…), nivel de maestría por arma y ataque/daño de la tabla aplicados en las tiradas. En el arma se puede elegir la tabla que usa.
- **Criaturas y PNJ de los módulos** (suplemento): 174 fichas de *La Taiga maldita*, *El altar impío*, *Tiempos oscuros en Dormunder*, *No profanarás el sueño de los muertos*, *La pirámide del faraón negro*, *En compañía de cuervos*, *Incursión a la tierra del dios azul*, *El dios del río* y *Agitando pozas de mugre* en el bestiario del suplemento, con la ficha original en las notas. Las salvaciones se muestran como las del guerrero del nivel indicado y, cuando el módulo no da los PX, se estiman según los dados de golpe (se avisa en la ficha). Los bloques con formato de otro sistema (*El orbe de Amonhotep* usa fichas de d20 3.5) no se han convertido.
- **Objetos, clase y tablas de los módulos** (suplemento): clase *Armónico de hueso* con sus rasgos y las tablas de *Pozasdemugre* (mutaciones, objetos del pantano, nombres); el equipo de alta tecnología de *Incursión a la tierra del dios azul* (armaduras reflex, armas láser y balísticas, biogeles, baterías, botas de levitar, traductor…), la katana +3 de Date y los artefactos de *El dios del río* (daga de Elian, escudo ocular, corazón de la mazmorra).
- **Criaturas de la Marca** (suplemento no oficial, trad. Sc8rpi8n): 25 criaturas que faltaban (Basilisco mayor, Centauro, Desuellamentes, Gorgimera, Jabberwock, Nagpa, Wyste…) con su ficha de Aventuras y un resumen propio. Las entradas que el manual da en tablas de variantes (esfinge, golem, naga, noctumbra, rakshasa, salamandra, saga, thessalmonstruo) no se han incluido todavía.
- **Clase Inventor** (suplemento, de *El altar impío*): tabla de progresión, salvaciones, rasgos y las 24 invenciones (cuatro ramas, seis niveles) en el compendio de conjuros, más el acarreador enano y la amalgama élfica en el bestiario.
- **Reglas opcionales de la Caja Verde** (Aventuras): *Experiencia opcional* (modificador de PX por característica principal y diálogo de recompensas: ideas, interpretación, regreso de la muerte), *Cordura* (PG de la mente = Sabiduría, tirada de salvación y pérdida de 1d6, pasa al Narrador a 0, recuperación al descansar) y *Lucha de masas* (macro del Director: nivel de ejército, tácticas, PV y tabla de resultados, con enclaves fortificados). El diario «Reglas opcionales de la Caja Verde» del compendio Suplemento: Diarios recoge las tablas, y los venenos. Incluye además páginas de *Armas de asedio*, *Feudos* (títulos, clasificación, recursos, eventos, economía y confianza), *Cosmología de la Marca* y *CA positiva*; el compendio de tablas trae la *Tabla de críticos* y la *Tabla de pifias* opcionales (1d20), y el de clases la clase opcional *Viajero de las estrellas*.
- **Objetos mágicos:** propiedades de arma del Compendio (Defensiva −2 CA, Vorpalina crítico 19-20, Mortal, Relampagueante 1/día +1d6+10, De iniciativa, Arrojadiza), objetos equipados que fijan o suman características (cinturones, guanteletes) y objetos con un conjuro y cargas (varitas, bastones, pergaminos) que lo lanzan desde el inventario.
- **Estados** (ciego, aturdido, postrado, invisible…) como iconos conmutables sobre la ficha y el token.

## Combate
- **Ataque y daño** desde las armas de la ficha. Ajuste «Ataque con arma»: solo ataque; ataque y daño solo si se supera la tirada; ataque y daño siempre. Críticos y pifias (20/1 naturales) como regla opcional.
- **Objetivo:** al marcar un objetivo, las tarjetas de ataque, daño y conjuro indican contra quién se tira y si impacta. Con **Daño automático al objetivo** el daño se descuenta directamente de sus PG (si lo aplica un jugador que no es propietario, lo hace el Director conectado).
- **Botones en el chat:** aplicar daño, mitad, daño atenuado, curación y **Deshacer**. Los conjuros con salvación añaden un botón de tirada para los objetivos. Los botones actúan sobre el objetivo de la tarjeta, luego sobre los objetivos marcados y por último sobre los tokens seleccionados (nunca sobre el atacante).
- **Iniciativa:**
  - *Por bandos*: una tirada por bando (Aventuras 1d6, Crónicas 1d10); el más alto actúa primero. Es el modo por defecto en Aventuras.
  - *Individual*: tirada de cada combatiente. Por defecto en Crónicas.
  - Cada combatiente pertenece a un bando (**Aventureros, Enemigos, Otros**), visible como etiqueta de color en el rastreador; un clic la cambia. Héroes, ayudantes, compañeros y monturas van con los aventureros; el resto, según la disposición del token. En las Herramientas del Director se asignan los tokens seleccionados.
- **Moral automática** (opcional): tira la moral del bando enemigo cuando cae el primero y cuando queda reducido a la mitad.
- **Efectos añadidos a un arma o ataque** (veneno, parálisis, fuego…): en la hoja del arma, sección *Efectos añadidos*, cada efecto lleva nombre, daño extra (fórmula), tipo, salvación (tirada de salvación en Aventuras, característica en Crónicas y Estelar), qué ocurre al superarla (niega el efecto o mitad del daño) y un texto libre. Al sacar el daño del arma se publica además una tarjeta por efecto, con sus botones de daño y de salvación; el daño extra solo se aplica automáticamente si el ataque impactó. Son opcionales: un arma sin efectos funciona igual que antes. En las listas de armas se ve como «+1d6 Veneno». Los monstruos de los bestiarios de Aventuras y Crónicas con veneno, parálisis, ácido… traen sus efectos con la salvación, la duración y el daño tal como los da el manual de su juego (tabla en `tools/aplicar_efectos.py`, incluidos los suplementos de Aventuras; lo que el manual no concreta se deja vacío). Se reaplica con `python3 tools/aplicar_efectos.py` y el generador de compendios lo usa al crear los ataques.
- **Crónicas:** maniobras *Desarmar* (ataque contra CA 18 + DG) y *Presa* (CA 18/12 + BA, ±2 por tamaño) en la pestaña Combate.
- **Reacción del encuentro:** una sola tirada de 2d6 para todos los monstruos seleccionados (tabla de reacción en Aventuras; en Crónicas, 6–12 = persiguen).

## Conjuros y tablas
![Pestaña Conjuros](docs/img/spells.png)

- **Memorización:** arrastra el conjuro del libro a su nivel; los puntos (●) indican los memorizados y gastados. Respeta las ranuras por día calculadas desde la clase (límite desactivable).
- **Lanzar** gasta un uso y publica una tarjeta con alcance, duración, descripción, botón de daño/curación si la fórmula lo permite y botón de salvación para los objetivos.
- **Concentración (Crónicas):** tirada de INT/SAB en la pestaña Conjuros y recordatorio en los conjuros de duración «concentración».
- **Descansar** recupera conjuros, usos diarios y PG.

### Tablas de conjuros y rasgos
Los conjuros que remiten a una tabla del manual muestran en su tarjeta un botón **«Tirar en la tabla»** que hace la tirada en el chat:

| Aventuras | Crónicas |
|---|---|
| Confusión (clérigo), Encontrar familiar, Rayos multicolores, Reencarnación de Usher, Puño golpeador de Fistan, Quitar maldición | Confusión, Enjambre, Encontrar familiar, Rociada prismática, Quitar maldición |

En la hoja de cualquier conjuro o rasgo, el campo **Tabla asociada** admite el nombre o el UUID de otra tabla para enlazar las tuyas.

![Tarjetas de chat de Aventuras](docs/img/chat.png) ![Tarjetas de chat de Crónicas](docs/img/chat-cronicas.png) ![Tarjetas de chat de La Marca Estelar](docs/img/chat-estelar.png)

### Expulsar muertos vivientes
El rasgo del clérigo y el del paladín se resuelve con la regla de cada manual:

- **Aventuras (Caja Roja):** eliges los DG de los muertos (1–9 o *Infernal*) y se consulta la **tabla de expulsar muertos vivientes** según el nivel del clérigo (el paladín cuenta como clérigo de dos niveles menos, desde el nivel 3). Una cifra se debe igualar o superar con 2d6; **T** es éxito automático; **D** destruye; **–** significa que no tiene poder sobre ellos. Si funciona, otro 2d6 indica los DG afectados.
- **Crónicas:** prueba de SAB contra ND 12 + DG del grupo; afecta a 1d12 + CAR criaturas; si el nivel supera en 5 los DG las destruye (máximo posible, 12 + CAR, si los supera en 10). Con un fallo no se puede reintentar con ese grupo en 24 horas.

Consume un uso del rasgo si tiene límite. Se desactiva con el ajuste **Tablas de conjuros y rasgos**.

## Importar escenas desde imágenes

Botón **Importar escenas…** en el directorio de escenas (Director). Elige varias imágenes a la vez (o arrástralas al diálogo, o selecciona una **carpeta del servidor**) y el importador crea cada escena con la imagen de fondo, el tamaño y la cuadrícula ya configurados. El nombre del fichero lleva los datos:

```
nombre_[c|h]_columnas_filas_[dpi].png
```

| Parte | Significado |
|---|---|
| `nombre` | Nombre de la escena (los `_` adicionales pasan a espacios) |
| `c` / `h` | Cuadrícula cuadrada o hexagonal. Opcional: si falta, `c` |
| `columnas`, `filas` | Casillas (o hexágonos) de base y de alto |
| `dpi` | Píxeles por casilla. Opcional: si falta, el ajuste *Escenas: DPI por defecto* (100) |

Ejemplos: `Cripta del rey_c_30_20_100.jpg`, `Bosque_h_24_18.webp`, `Sala_12_8.png`. Si el nombre termina en números, usa `c` o `h` para separarlo (`Mazmorra_2_c_30_20.png`); sin tipo y con tres números, el último valor menor de 30 no se toma como dpi (`Mazmorra_2_30_20.png` → «Mazmorra 2», 30×20).

Todos los valores se pueden revisar y **editar en una tabla** antes de crear nada, o rellenarse a mano con *Añadir a mano*: nombre, cuadrícula, columnas, filas, dpi y desplazamiento X/Y del fondo. Además:
- Calcula el tamaño de la escena (cuadrada: columnas × dpi; hexagonal: con el desfase de media fila/columna) y el tipo de cuadrícula de Foundry, con orientación (punta arriba/lado arriba) y paridad de los hexágonos a elegir.
- Compara la imagen con la cuadrícula: avisa si la proporción está deformada o si el tamaño no coincide, y ofrece usar los dpi que implica la propia imagen.
- Sube las imágenes locales al mundo (`worlds/<mundo>/escenas`), genera la miniatura y las agrupa en una carpeta de escenas.
- Si ya existe una escena con ese nombre, la actualiza, la omite o crea otra. Opciones de distancia por casilla (1,5 m por defecto), iluminación global y visión, y abrir la primera escena al terminar. Recuerda tus preferencias.
- Macro: `game.marca.importScenes()`; sin diálogo, `game.marca.createScene({...})` y `game.marca.parseSceneFile("nombre_c_30_20_100.png")`.

## Importar personajes del generador
Botón **Importar aventurero…** en el directorio de actores (Aventuras y Crónicas). **Solo sirve para héroes exportados (JSON) desde [rpgutilities.com](https://rpgutilities.com/)**, y el diálogo lo avisa. Acepta uno o varios ficheros JSON del generador de personajes (formatoVersion 2 y 3) y crea los actores con características base, nivel, PG, rasgos físicos e idiomas, dinero, clase y especie del compendio, equipo (con bonificadores y propiedades mágicas), conjuros preparados, habilidades extendidas y maestrías de arma. Si el JSON trae `id`, volver a importarlo **actualiza** el mismo personaje. Lo que no se encuentra en los compendios se crea con los datos del JSON y se avisa. También disponible como `game.marca.importAventurero(json)`.
Los objetos, armas, armaduras, conjuros y rasgos que no existen en los compendios se **crean como Items nuevos en el mundo** (carpeta «Importados») con los datos del JSON, y se reutilizan en las siguientes importaciones. Al terminar, el importador muestra un **informe de lo que no se ha podido mapear**: clases o especies sin entrada en el Compendio, conjuros y objetos creados solo a partir del JSON (gemas, tesoros, munición…), maestrías sin tabla, habilidades especiales sin rasgo equivalente y datos del JSON que no se trasladan. Las habilidades especiales del generador se enlazan con los rasgos de la clase (con alias para los nombres distintos), con los rasgos del elfo oscuro de Xorandor para las variantes «de Xorandor», o se crean desde el JSON si traen descripción. Se prueba con una batería de 49 personajes (uno por clase y especie de Aventuras y Crónicas) en `tests/fixtures/bateria`; el Místico (Crónicas) y el Místico (monje) usan la CA por nivel de su clase (el monje con la tabla completa de CA, movimiento, ataques y daño del Compendio; el Dracónido usa los PX del mago y su tabla de conjuros).

## Rasgos, usos y descanso
- **Rasgos** de clase y de especie (Crónicas) como objetos agrupados por origen, con su nivel de obtención. Se retiran al quitar la clase o la especie. «Conceder rasgos automáticamente» se puede desactivar y sincronizar a mano.
- **Usos limitados** por día o por encuentro (Imposición de manos, Furia desatada, Forma animal, Hechizar persona, Expulsar muertos vivientes…): se configuran solos según el nivel, se editan en el rasgo y se gastan al usarlo desde la ficha.
- **Descansar** restaura conjuros, usos diarios y PG con la curación natural del manual (Aventuras 1d4 por día; Crónicas 1 PG + CON). Los usos «por encuentro» se recuperan al terminar el combate.

## Equipo, contenedores y dinero
- Búsqueda, **favoritos** (aparecen primero) y **dividir pilas**.
- Cada objeto se **despliega** para leer su descripción sin abrirlo.
- **Contenedores** (mochilas, bolsas): su contenido se muestra sangrado con el número de objetos y su carga. Arrastra un objeto sobre un contenedor para guardarlo; al borrar el contenedor, el contenido sale al inventario.
- **Dinero** por monedas del juego; pagar devuelve el cambio automáticamente.
- **Carga:** Aventuras en kg y Crónicas en VE/LC, con el movimiento ajustado por la carga.
- **Experiencia:** botón «Ganar experiencia» .
- **Generadores:** «Tirar y crear objetos» crea en un personaje (o en el mundo) los objetos que salgan: pociones, varitas, objetos maravillosos del compendio, gemas, joyas y arte con su valor.

## Monstruos, ayudantes, compañeros y monturas
La ficha de monstruo es una ficha ligera con ataques, salvaciones, moral, tesoro y habilidades. Una **función** (monstruo, ayudante/mercenario, compañero animal, montura) define su icono por defecto, su bando y los datos propios: lealtad, sueldo y patrón. Tirada de **lealtad** desde la ficha.

## Tokens
- Al colocar un monstruo sin vincular se **tiran sus PG** y se **numeran los duplicados**.
- Ajustes por defecto: barra de PG, disposición y nombre visible.
- Los tokens con **icono por defecto** llevan un **anillo de color** según su función (héroe, monstruo, ayudante, compañero, montura) y su **tamaño** sigue al de la criatura (Grande 2×2, Enorme 3×3…).
- **Infravisión:** los tokens con el rasgo ven en la oscuridad con el alcance del manual (30 m en Aventuras; 18 m en Crónicas).

## Herramientas del Director
Botón en el directorio de Actores o `game.marca.toolkit()` en una macro.

![Herramientas del Director](docs/img/toolkit.png)

- **Grupo:** PG, CA, PX y oro de los personajes; repartir PX y botín; **descansar a todos**.
- **Bandos:** asigna los tokens seleccionados a Aventureros, Enemigos u Otros.
- **Exploración:** contador de turnos (10 min en Aventuras, 1 min en Crónicas), antorcha (6 turnos) y linterna (24), avance por turno o por hora y recordatorio de monstruos errantes configurable.
- **Tiradas de grupo** (características y salvaciones) con tabla resumen y modo secreto.
- **Reacción del encuentro** para todos los monstruos seleccionados.
- **Generadores:** tira en cualquier tabla y, si quieres, crea los objetos que salgan.

## Diario del personaje
En la pestaña de biografía: entradas por sesión con **fecha del mundo**, título, **etiquetas** y búsqueda.

## La Marca Estelar
Con la variante *La Marca Estelar* la ficha cambia así (todo sale del manual):

- **Característica y combate:** modificadores por tramos (3 = −3 … 18-19 = +3, y +1 por cada 2 puntos más), iniciativa 1d20 + bono de iniciativa de DES (los monstruos, 1d20 + DG), CA = 10 + armadura + DES (las armaduras pesadas anulan el de DES), ataque 1d20 + BA + FUE o DES, crítico (20 natural, daño ×2) y pifia (1). Carga y lucha a la defensiva como posturas. Muerte a −3 PV.
- **Salvaciones:** 1d20 ≥ valor de la tabla de la clase; la SAB modifica la psiónica.
- **Pestaña Habilidades:** las 23 habilidades (10 generales y 13 de clase), con valor inicial por característica, puntos gastados y puntos sin gastar (tabla de la clase + INT). Tirada de 1d6: éxito si es ≤ al nivel; un 6 siempre falla.
- **Mutación y psiónica:** MUT y PSI de la hoja dan NMut y NPP; los puntos de poder se descuentan al usar un poder psiónico (ajuste «Gastar puntos de poder»). Las mutaciones y deformaciones son rasgos; los poderes y los biogeles del Médico, entradas de la pestaña Poderes y biogeles (los biogeles ocupan los «niveles» 1 a 4 según su potencia y el Médico recibe sus usos diarios de la tabla de clase).
- **Dinero:** créditos (Cr) = oro, chips (Ch) = plata, bits (Bt) = cobre (1 Cr = 10 Ch = 100 Bt); dinero inicial 3d8 × 10 Cr.
- **Clases y robots:** las 12 clases con su tabla de progresión, sus rasgos por nivel y, para el Robot, las capacidades a elegir como rasgos.
- **Tablas y vehículos:** reacción de los enemigos (2d6), mutaciones (1d100) y deformaciones (1d20) —que enlazan con los rasgos del compendio—, cambio corporal, sentido disminuido y muertos vivientes de un psicoliche. Los 11 vehículos espaciales del manual (con tripulación, aceleración, carga, CA y puntos estructurales) y sus cañones láser y misiles de protones están en el compendio de transporte.
- **Bestiario:** 105 criaturas; las que el manual presenta en tablas de grupo (arañas, dragones, elementales, elfos, felinos, gigantes, serpientes, trasgoides…) llevan su descripción.

![Ficha de Estelar](docs/img/estelar-ficha.png)
![Pestaña Habilidades de Estelar](docs/img/estelar-habilidades.png)

## Macros
Cada juego trae su compendio **Macros** (Aventuras, Crónicas y Estelar) con scripts listos para arrastrar a la barra de macros. Actúan sobre los tokens seleccionados o, si no hay ninguno, sobre tu personaje. Las marcadas «solo Director» avisan si las usa un jugador.

| Carpeta | Macros |
|---|---|
| Tiradas | Prueba de característica, tirada de salvación, tirada de grupo (con opción secreta), tirada de habilidad (Estelar), iniciativa de los seleccionados (crea el combate y tira), reacción de encuentro, moral, distancia inicial y sorpresa |
| Combate | Atacar con un arma, daño con un arma, lanzar un conjuro (o poder), daño o curación rápida (completo, mitad, no letal, curación), aplicar condición, asignar bando, desarmar, presa y expulsar muertos vivientes |
| Personaje | Descansar, conceder PX (repartidos o por cabeza), subir de nivel, pagar, cobrar, nota de diario y recuperar puntos de poder (Estelar) |
| Director | Herramientas del Director, descanso del grupo, resumen del grupo en el chat, turno de exploración, encender antorcha o linterna, avanzar el tiempo, tirar en una tabla del juego y tesoro (tirar y crear los objetos en un personaje) |
| Ayuda | Ayuda del sistema |

También puedes escribir tus propias macros con la API del sistema: `game.marca.rollAttack(actor, arma)`, `game.marca.rollSave(actor, clave)`, `game.marca.rest(actor)`, `game.marca.awardXP(actor, px)`, `game.marca.advanceTurn(n)`, `game.marca.light("torch")`, `game.marca.groupRoll(actores, "save", clave)`, etc.

## Compendios
Todo el contenido se genera a partir de los manuales; cada juego solo ve los suyos y sus compendios están agrupados en una carpeta por juego (Aventuras, Crónicas y La Marca Estelar).

| Contenido | Aventuras | Crónicas | Estelar |
|---|---|---|---|
| Conjuros (Estelar: poderes psiónicos y biogeles) | 439 | 459 | 46 |
| Clases | 17 | 13 | 12 |
| Especies | — | 8 | — |
| Rasgos (Estelar: mutaciones, deformaciones, rasgos de clase y capacidades de robot) | 73 | 134 | 85 |
| Bestiario | 125 | 114 | 105 |
| Armas | 34 | 38 | 72 |
| Armaduras | 9 | 27 | 25 |
| Equipo | 47 | 49 | 62 |
| Transporte (Estelar: vehículos espaciales y su armamento) | 22 | 37 | 13 |
| Objetos mágicos (Estelar: alienígenas) | 81 | 80 | 96 |
| Tablas aleatorias | 28 | 33 | 6 |
| Macros | 38 | 37 | 39 |

### Suplementos de Aventuras en la Marca del Este
**Todo el contenido de los suplementos es opcional**: sus compendios están ocultos hasta que el Director activa el ajuste «Usar los suplementos (reglas opcionales)». Los suplementos tienen sus propios compendios, con el prefijo «Suplemento» y agrupados en la carpeta de Aventuras. Cada tipo de contenido está en un único compendio (todos los conjuros nuevos juntos, todas las criaturas nuevas juntos…) y solo contiene lo que **no** está ya en los compendios base.

| Compendio | Elementos | Procedencia |
|---|---|---|
| Suplemento: Conjuros | 132 | Tomo de magia, La ciudad de Xorandor y los conjuros del Compendio de reglas ausentes del manual base |
| Suplemento: Poderes psiónicos | 124 | Manual de psiónica: maestrías y competencias de seis disciplinas, 5 modos de ataque y 5 de defensa, con su coste en PFP |
| Suplemento: Clases | 10 | Samurái, Ninja y Místico (monje) del Compendio; Místico psiónico (Manual de psiónica); Dracónido y Tiefling (Bestiario); Kenku (K1 En compañía de cuervos); Armónico de hueso, Inventor y Viajero de las estrellas |
| Suplemento: Rasgos y habilidades | 50 | Rasgos de esas clases, elfo oscuro de Xorandor, razas del suplemento ALMDE y reglas opcionales de la Miscelánea |
| Suplemento: Bestiario | 221 | Bestiario (BS1) con los cinco dracoliches, Xorandor (criaturas y 17 personajes con sus listas de hechizos y poderes), bestiario ampliado del Compendio y el fantasma mejorado |
| Suplemento: Armas / Armaduras / Equipo | 35 / 4 / 16 | Armas no usuales y orientales, equipo ninja y tienda de Xorandor |
| Suplemento: Objetos mágicos | 47 | Tomo de magia, Xorandor, artefactos del Compendio (Baraja de Nébula, Martillo de Moru…) y armas especiales de la Miscelánea |
| Suplemento: Maestría en armas | 61 | Regla opcional del Compendio: opciones por nivel, niveles y coste de aprendizaje, las 14 cualidades de arma y las 42 tablas por arma (de «Alabarda» a «Red») |
| Suplemento: Tablas aleatorias | 21 | Las 11 tablas de «Vestir el megadungeon» y las de la Miscelánea (pociones, objetos varios, armas y armaduras mágicas, gemas…) |
| Suplemento: Escenas | 1 | **Mapamundi de Valion** (88 × 60 cm, a todo color) como escena con cuadrícula hexagonal: cada casilla es un hexágono mediano (Hp), un día de viaje, de 20,78 km |
| Suplemento: Diarios | 5 | Escalas y códigos de hexágono, tablas de movimiento (terrestre, persecución, marítimo), calendario de la Marca, leyenda de iconos del mapa y heráldica |
| Suplemento: Lore de Valion (Aventuras y Crónicas) | 6 diarios | Cosmogonía (el Hacedor, los Muktaatma, los Primordiales), los Diez Divinos y Tzar con símbolo, armas, credos, preceptos e iglesia, jerarquías y templos, otros cultos (Aneirin, Deceval, Dregol, Isephan, Marjalnegro), treinta semillas de aventura divinas y la cronología de Valion por siglos (101 acontecimientos de logoff/lmde-timeline) |

Notas: el ninja y el tiefling no traen tabla de PX propia en el texto y usan la del ladrón; el místico (monje) usa las salvaciones del guerrero; el dracónido usa la progresión del guerrero (el suplemento no imprime sus PX). Las razas de ALMDE (suplemento no oficial) se ofrecen como rasgos de referencia; sus clases duales, tablas hasta nivel 36 y sistema de magia por puntos no están modeladas. Las reglas de maestría en armas se ofrecen como fichas de consulta (tablas por arma y cualidades), no como automatización en el combate. La Guía de Marjalnegro es solo ambientación y no genera compendio.

Las tablas incluyen objetos mágicos aleatorios (que enlazan con el compendio), gemas, joyas y objetos de arte, reacción de los monstruos, perder la dirección según el terreno, viento en el mar, maldiciones, dinero inicial y composición del tesoro (Crónicas) y las de conjuros descritas arriba. Las de Estelar son las descritas en su sección.

## Ajustes
Todos los automatismos son opcionales (Configuración → Ajustes del juego → La Marca del Este).

| Ajuste | Qué hace |
|---|---|
| Juego / Variante de reglas | Elige Aventuras, Crónicas o La Marca Estelar (recarga). |
| Crónicas: ND fijo (15 + GD) | Regla opcional: ND = 15 + GD, ±3 según característica primaria o secundaria. |
| Críticos y pifias | 20 natural impacta siempre; 1 natural falla siempre. |
| Moral automática de monstruos | Tira moral al caer el primero y al quedar la mitad. |
| Clase de armadura (Aventuras) | Descendente (THAC0) o ascendente (BA); solo cambia la presentación. |
| Ataque con arma | Solo ataque / ataque y daño si se supera / siempre. |
| PG aleatorios de monstruos | Tira los DG al colocar un monstruo. |
| Iniciativa | Por bandos o individual. |
| Conceder rasgos automáticamente | Crea los rasgos al elegir clase/especie y subir de nivel. |
| Usos limitados de rasgos | Usos por día o encuentro. |
| Curación al descansar | Propone la curación natural del manual. |
| Botones en las tarjetas de chat | Daño, mitad, curación, deshacer y salvación. |
| Daño automático al objetivo | Descuenta el daño de los PG del objetivo marcado. |
| Gastar puntos de poder (Estelar) | Descuenta los puntos de poder al usar un poder psiónico. |
| Límite de conjuros memorizados | Impide superar las ranuras. |
| Tablas de conjuros y rasgos | Botón de tabla y expulsión de muertos vivientes. |
| Aviso de subida de nivel | Avisa al alcanzar los PX del siguiente nivel. |
| Resumen de cambios al actualizar | Susurro al Director con las novedades. |
| Numerar monstruos duplicados | Añade un número a cada token repetido. |
| Ajustes de token por defecto | Barra de PG, disposición, nombre, anillo y tamaño. |
| Infravisión en los tokens | Visión en la oscuridad según el rasgo. |
| Habilidades extendidas | Pestaña de habilidades en Aventuras y Crónicas. |
| Maestría en armas (Aventuras) | Opciones, nivel por arma y bonificadores de la tabla en las tiradas. |
| Experiencia opcional (Aventuras) | Aplica el modificador de PX por característica principal y muestra el diálogo de recompensas. |
| Cordura (Aventuras) | Muestra la Cordura en la ficha y la recupera al descansar. |
| Usar los suplementos (reglas opcionales) | Muestra los compendios «Suplemento» (desactivado por defecto). |
| Recordatorio de monstruos errantes | Cada cuántos turnos recuerda tirar (0 = nunca). |

## Reglas no incluidas
Revisados los manuales, no existe regla para: conjuros a nivel superior, conjuros rituales, recarga de objetos mágicos por día o fase lunar ni flanqueo como regla propia (solo el +1 de la tabla de circunstancias). Por eso no se han añadido. La traducción al inglés no está hecha.

## Traducir

Todo el texto del sistema está en `lang/es.json`. Para traducirlo, copia ese archivo como `lang/xx.json` (con el código del idioma), traduce los textos sin tocar las claves ni lo que va entre llaves, como `{nombre}`, y añádelo a `languages` en `system.json`. Los pasos y detalles están en la [wiki](https://github.com/elfonochasis/foundryvtt_marcadeleste/wiki/Traducir). Las traducciones son bienvenidas como *pull request*.

## Soporte y otros sistemas

Dentro de Foundry, en **Configurar ajustes → La Marca del Este → Soporte y otros sistemas** o con los botones de la sección **Soporte y comunidad** de la pestaña de ajustes, tienes:

- **Informar de un error:** abre una [incidencia en GitHub](https://github.com/elfonochasis/foundryvtt_marcadeleste/issues) o un correo a [elfonochasis@gmail.com](mailto:elfonochasis@gmail.com) con el diagnóstico ya rellenado (versiones, módulos activos y últimos errores de la consola). También puedes copiarlo para pegarlo donde quieras.
- **Más sistemas y módulos:** el catálogo del [recopilatorio](https://github.com/elfonochasis/recopilatorio_foundryvtt), con lo que ya usas marcado, aviso cuando hay una versión nueva y el manifiesto de cada uno listo para copiar.
- **Apoyar el proyecto** en [Ko-fi](https://ko-fi.com/elfonochasis): todo esto se hace en ratos libres y es gratis.

## Desarrollo y publicación
- `npm install && npm run build:packs && npm test` (Node 22). Las pruebas (`tests/`) simulan lo mínimo de Foundry con `tests/harness.mjs` y cubren reglas, usos, maniobras, botones de chat, estados, compendios, idioma y tablas de conjuros.
- **Los compendios salen de los PDF de los manuales** y se regeneran con `python3 tools/generate_packs.py` (PyMuPDF; ejecuta los scripts con `python3 -I`). Fuentes: `tools/spells_from_pdf.py`, `classes_aventuras_pdf.py`, `classes_from_pdf.py`, `species_data.py`, `equipment_data.py`, `magic_data.py`, `bestiary_*`, `tables_data.py`. Los JSON resultantes viven en `src/packs/` y se compilan con `@foundryvtt/foundryvtt-cli`.
- **Publicación:** cada commit en `main` (salvo cambios solo de `README.md` o `docs/`) lanza `.github/workflows/release.yml`: compila los compendios, pasa los tests, fija la versión `MAYOR.MENOR.<nº de commits>` en `system.json` y publica la release con el manifest. Para subir MAYOR.MENOR cambia `version` en `system.json`; un commit con `[skip release]` no genera release.
- Estructura: `module/` (reglas, hojas, chat, combate, macros, herramientas), `templates/` (Handlebars), `styles/`, `lang/es.json`, `icons/`, `tools/` y `tests/`.
- Los iconos de interfaz se regeneran con `python3 tools/build_icons.py <clon de github.com/game-icons/icons>` y `tools/icon_map.py`.

Las capturas de `docs/img` se generan sin Foundry, con las plantillas reales y los datos de los compendios: `npm install --no-save handlebars jsdom playwright` y `node tools/capturas/capturar.mjs` (Chrome o Chromium; ruta en `CHROME` si no se encuentra). Qué se captura está en `tools/capturas/capturas.config.mjs`.

## Créditos
- Suplementos oficiales de Aventuras en la Marca del Este: Tomo de magia, Manual de psiónica, Bestiario, La ciudad de Xorandor, Vestir el megadungeon y Compendio de reglas.
- Basado en **Aventuras en la Marca del Este** (Caja Roja) y **Crónicas de la Marca**. Sistema oficial, publicado con la autorización expresa de la editorial, sin ánimo de lucro; no incluye los manuales.
- Texturas de papel, cuero y chapa de [ambientCG](https://ambientcg.com) (CC0) y tipografías Cinzel, Cormorant SC y Rajdhani (SIL OFL), autoalojadas; detalle en `assets/CREDITS.md`.
- Aspecto por ambientación (`styles/skin.css`): cabecera de héroe oscura con retrato enmarcado y sello de nivel (lacre en Aventuras, hexágono dorado en Crónicas, celda biselada en La Marca Estelar), cintas de sección en relieve, marcos propios (costura de cuero, filete de latón, esquinas cortadas) y tarjetas de chat con la tirada como protagonista. El importador de escenas y los diálogos de confirmación y tirada usan también la piel de cada ambientación (con la ayuda del importador en un tooltip). Inventario, hojas de objeto y PNJ y herramientas del director siguen el mismo lenguaje (leyendas de sección con forma propia, tablas y cifras de sesión con relieve, notas explicativas pasadas a tooltips). La pestaña de atributos tiene composición propia: franja de medallones sobre cuero en Aventuras, placas horizontales con número y modificador en Crónicas y lecturas con anillo de progreso en La Marca Estelar; los mismos campos y acciones en las tres. Combate, habilidades, conjuros, rasgos y biografía usan el mismo lenguaje: cintas, cuadros de combate, filas con retrato enmarcado, tarjetas de clase y pestañas propias de cada ambientación. Solo CSS/SVG propio y las texturas y tipografías libres anteriores. Última revisión (Rediseño 9): Aventuras imita el D&D clásico (papel cuadriculado crema, tinta negra y rojo, sombras duras, características como casillas de hoja de personaje); Crónicas, la fantasía moderna tipo 3.5 (azul real, acero y oro, placas biseladas y gemas hexagonales); La Marca Estelar conserva su terminal y solo recibe ajustes.
- Iconos de [game-icons.net](https://game-icons.net) (licencia [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/); autores en `icons/gi/CREDITS.md`).
