# La Marca del Este para FoundryVTT (v13 y v14)
Instalación: copia esta carpeta en `Data/systems/marca-del-este`, reinicia Foundry y crea un mundo.
Elige el juego en Configuración → Ajustes del juego → "Juego / Variante de reglas" (requiere recargar).
Las reglas por variante están en `module/config.mjs` (marcadas con TODO donde hay que verificar contra el manual).

## Créditos de iconos
Los iconos de objetos, conjuros, clases y de la interfaz proceden de [game-icons.net](https://game-icons.net) (licencia [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/); autores en `icons/gi/CREDITS.md`).
Se regeneran con `python3 tools/build_icons.py <clon de github.com/game-icons/icons>` y el mapa de `tools/icon_map.py`.


## Desarrollo (v0.9)
- `npm test` (Node 22) ejecuta las pruebas de reglas, estados de combate, compendios e idioma sin necesidad de Foundry (`tests/harness.mjs` simula lo mínimo del VTT).
- **Todo el contenido sale de los dos PDF** y se regenera con scripts (PyMuPDF; ejecútalos con `python3 -I`):
  - conjuros: `tools/spells_from_pdf.py caja_roja.pdf Cronicasdelamarca.pdf` → `tools/data/`;
  - clases y progresiones: `tools/classes_aventuras_pdf.py`, `tools/classes_from_pdf.py` (Crónicas), `tools/species_data.py` (especies);
  - equipo, armas, armaduras y transporte: `tools/equipment_data.py`; objetos mágicos: `tools/magic_data.py`;
  - bestiarios: `tools/bestiary_aventuras_pdf.py` y `tools/bestiary_cronicas_pdf.py` extraen las fichas; `tools/bestiary_aventuras.py` / `tools/bestiary_cronicas.py` añaden las tablas en columnas (dragones, elementales, gigantes, gólems…);
  - tablas aleatorias (RollTables): `tools/tables_data.py`, más las tablas de objetos mágicos enlazadas al compendio.
- Los compendios se regeneran con `python3 tools/generate_packs.py` y se compilan con `node tools/build_packs.mjs` (requiere `@foundryvtt/foundryvtt-cli`). Después hay que copiar `tools/packs-manifest.json` al campo `packs` de `system.json`.
- Aislamiento entre juegos: los compendios `aventuras-*`/`cronicas-*` (incluidas las tablas) solo se muestran en el juego correspondiente.

## v0.10
- Compendios `*-rasgos`: habilidades de clase (ambos manuales) y rasgos de especie (Crónicas). Al asignar una clase o especie a un personaje se crean como objetos "Rasgo" agrupados por origen; al quitarla se retiran. Desde la pestaña Habilidades se envían al chat (clic en el nombre o en el icono de comentario).
- Clásicos de la Marca y La Marca Estelar quedan ocultos del selector de juego hasta que se desarrollen (`hidden: true` en `module/config.mjs`).
- Los rasgos se conceden todos al asignar la clase; el nivel en que se obtienen figura en el texto de cada uno.

## v0.11 — subida de nivel y rasgos
- Cada rasgo tiene un nivel de obtención (`system.level`, según el texto del manual). Al asignar una clase solo se conceden los del nivel actual; **Subir de nivel** concede los nuevos y los anuncia en el chat. El botón «Actualizar rasgos» (pestaña Habilidades) concede los que falten (personajes antiguos o cambios de nivel manuales).
- La segunda clase (Crónicas) usa la mitad del nivel del personaje.

## v0.15 – Calidad de vida (1.ª tanda)
- **Usos limitados** en rasgos (por día / por encuentro): Imposición de manos, Furia desatada, Forma animal, Hechizar persona, etc. se configuran solos según el nivel y se pueden editar en el rasgo.
- **Descansar** recupera conjuros, usos diarios y PG (fórmula configurable); los usos «por encuentro» se recuperan al terminar el combate.
- **Chat**: botones de aplicar daño / mitad / atenuado / curación a los tokens seleccionados o marcados, con **Deshacer**; los conjuros con salvación añaden un botón de tirada para los objetivos.
- **Modificadores guardados** del personaje (pestaña Combate), p. ej. «+2 contra veneno», que aparecen como casillas al tirar.
- **Inventario**: búsqueda, favoritos (aparecen primero), contenedores (mochilas) y dividir pilas; pagar ya devuelve el cambio automáticamente.
- **Experiencia**: botón «Ganar experiencia» y aviso cuando el personaje puede subir de nivel.
- **Asistente de creación** (varita en la cabecera de la ficha): tira características (Aventuras: 3d6 por orden o 4d6 opcional; Crónicas: 3d6 ×6 con asignación sugerida o libre), elige clase y especie, PG iniciales y dinero inicial según el manual.
- **Herramientas del Director** (botón en el directorio de Actores o `game.marca.toolkit()`): hoja de grupo (PG, CA, PX, oro), reparto de PX y botín, descanso del grupo, exploración por turnos (Aventuras: 10 min, antorcha 6 turnos, farol 24; Crónicas: 1 min, antorcha 60, farol 240; recordatorio opcional de monstruos errantes), tiradas de grupo y tablas aleatorias del juego.
- **Monstruos**: al colocar un token sin vincular se tiran sus PG y se numeran los duplicados (opción en ajustes).
- **Iniciativa** individual o por bandos (ajuste); **ayudantes** (casilla en la ficha de monstruo: lealtad, sueldo, patrón); **tiradas de grupo** con tabla resumen y modo secreto; token por defecto con barra de PG y visión nocturna de 20 m con Infravisión.

- **Generadores**: «Tirar y crear objetos» crea en un personaje (o en el mundo) los objetos que salgan: pociones, varitas, objetos maravillosos del compendio y gemas, joyas y arte con su valor.

- **Memorización**: arrastra un conjuro de tu libro a su nivel para memorizarlo (respeta las ranuras); «+» y «−» siguen disponibles.
- **Crónicas**: maniobras *Desarmar* (ataque contra CA 18 + DG) y *Presa* (CA 18/12 + BA, ±2 por tamaño) en la pestaña Combate; tirada de **Concentración** (INT/SAB) en Conjuros; los conjuros con duración «concentración» lo indican en su tarjeta.
- **Reacción del encuentro** (Herramientas del Director): una sola tirada de 2d6 para todos los monstruos seleccionados (Aventuras: tabla de reacción; Crónicas: 6-12 = persiguen).
- **Compañeros y monturas**: la ficha de monstruo permite marcar ayudante, compañero animal o montura (lealtad, sueldo, dueño).
- **Diario del personaje** en la pestaña de biografía: entradas con fecha del mundo, título, etiquetas y búsqueda.

**Revisado en los manuales y no aplicable** (no existe regla, así que no se ha añadido): conjuros a nivel superior, conjuros rituales, tabla de críticos, flanqueo como regla propia (solo el +1 de la tabla de circunstancias de Crónicas, ya incluido), maniobras en Aventuras, recarga diaria o lunar de objetos (las varitas y bastones tienen cargas, 50 al crearse o 5d10 al encontrarlos, y recargarlas queda a discreción del Narrador).

- **Iconos por defecto** distintos según el actor: héroe, monstruo, ayudante, compañero animal y montura (cambian al cambiar la función si no has puesto uno propio).
- **Tokens**: los que usan el icono por defecto llevan un anillo de color (héroe, monstruo, ayudante, compañero, montura) y, al colocarlos, su tamaño sigue al de la criatura (Grande 2×2, Enorme 3×3, Pequeño algo menor).
- **Daño al objetivo**: al tirar el daño de un arma con un objetivo marcado se descuenta de sus PG (si el ataque no ha fallado) y las tarjetas de ataque, daño y conjuro indican el objetivo. «Aplicar daño» usa los objetivos de la tarjeta, luego los marcados y, por último, los seleccionados sin contar al atacante. Si el jugador no es propietario del objetivo, lo aplica el Director conectado.
- **Mayús + clic** en una tirada (salvación, daño, conjuro, objeto) pide un modificador adicional.
- **Equipo**: cada objeto se despliega para ver su descripción sin editarlo. Los contenedores muestran su contenido sangrado, con el número de objetos y su carga; se arrastra un objeto sobre un contenedor para guardarlo, hay un botón para sacarlo, no se admiten ciclos y al borrar el contenedor su contenido queda suelto.
- **Bandos e iniciativa**: cada combatiente tiene un bando (Aventureros, Enemigos u Otros) visible como etiqueta en el rastreador; un clic la cambia. Por defecto, héroes, ayudantes, compañeros y monturas van con los aventureros y el resto según la disposición del token. Las Herramientas del Director asignan los tokens seleccionados a un bando. En modo «por bandos» se tira una vez por bando (1d6 en Aventuras, 1d10 en Crónicas), el resultado se explica en el chat y se conserva durante el asalto.
- **Tokens**: iconos SVG con tamaño explícito, para que se vean centrados.
- **Tablas de conjuros y rasgos**: los conjuros con tabla en el manual (Confusión, Encontrar familiar, Rayos multicolores, Reencarnación de Usher, Puño golpeador de Fistan, Enjambre, Rociada prismática, Quitar maldición…) muestran en su tarjeta un botón «Tirar en la tabla» que lanza la tirada en el chat; un campo «Tabla asociada» permite enlazar cualquier otra. **Expulsar muertos vivientes** se resuelve con la regla de cada manual: Aventuras usa la tabla de la Caja Roja (nivel del clérigo × DG, 2d6 y 2d6 de DG afectados; el paladín cuenta como clérigo de dos niveles menos) y Crónicas la tirada de SAB contra ND 12 + DG, 1d12 + CAR criaturas y destrucción si se supera en 5 niveles los DG. Se desactiva con «Tablas de conjuros y rasgos».

### Criterio y ajustes
Solo se automatizan reglas que aparecen en los manuales (curación natural 1d4 PG/día en Aventuras y 1 PG + CON en Crónicas, dinero inicial, iniciativa por bandos en Aventuras, infravisión, duración de luces, VE de contenedores en Crónicas…). Las comodidades (botones de chat, favoritos, numeración de monstruos…) no cambian reglas. Todo se puede desactivar en *Ajustes del sistema*: rasgos automáticos, usos limitados, curación al descansar, botones de chat, límite de memorización, avisos, PG aleatorios, numeración, ajustes de token, infravisión, iniciativa y recordatorio de errantes.

## Publicación (GitHub Actions)
Cada commit en `main` lanza `.github/workflows/release.yml`: compila los compendios (`src/packs` → `packs/`), pasa los tests, fija en `system.json` la versión `MAYOR.MENOR.<nº de commits>` y las URLs `manifest`/`download`, y crea una release `vX.Y.Z` con `marca-del-este.zip` y `system.json`.
- **Manifest para instalar en Foundry:** `https://github.com/<usuario>/<repo>/releases/latest/download/system.json`
- Para subir el MAYOR.MENOR, cambia `version` en `system.json` (p. ej. `0.12.0`). El patch lo calcula la acción.
- Un commit con `[skip release]` en el mensaje no genera release.
- Desarrollo local: `npm install && npm run build:packs && npm test`. Los fuentes de los compendios se regeneran con `tools/generate_packs.py` (necesita los PDF).

## v0.13 — opciones de juego
- **CA ascendente (solo Aventuras):** Ajustes del sistema → «Clase de armadura». En ascendente la ficha muestra la CA entre corchetes del manual (19 − CA) y el BA en lugar del THAC0; las reglas no cambian.
- **Ataque con arma (ambos juegos):** «Solo ataque», «Ataque y daño solo si se supera la tirada» o «Ataque y daño siempre». Con «solo si se supera», sin objetivo seleccionado no se sabe si impacta y se avisa para tirar el daño aparte.

## v0.14 — clases y especies propias
Las hojas de clase y especie permiten definir todo: dados de golpe, requisitos, restricciones, tabla de progresión (añadir/quitar niveles, PX, BA/THAC0, salvaciones, conjuros por día), rasgos y habilidades con su nivel y descripción (se entregan al personaje al alcanzar el nivel), bonos situacionales y, en especies, modificadores de característica, tamaño, movimiento, idiomas y CA sin armadura. Las clases y especies del compendio llevan sus rasgos dentro, así que una copia editada es autosuficiente. En Aventuras las razas son clases; las especies se usan en Crónicas.
