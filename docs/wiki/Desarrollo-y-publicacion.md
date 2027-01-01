# Desarrollo y publicación

- `npm install && npm run build:packs && npm test` (Node 22). Las pruebas (`tests/`) simulan lo mínimo de Foundry con `tests/harness.mjs` y cubren reglas, usos, maniobras, botones de chat, estados, compendios, idioma y tablas de conjuros.
- **Los compendios salen de los PDF de los manuales** y se regeneran con `python3 tools/generate_packs.py` (PyMuPDF; ejecuta los scripts con `python3 -I`). Fuentes: `tools/spells_from_pdf.py`, `classes_aventuras_pdf.py`, `classes_from_pdf.py`, `species_data.py`, `equipment_data.py`, `magic_data.py`, `bestiary_*`, `tables_data.py`. Los JSON resultantes viven en `src/packs/` y se compilan con `@foundryvtt/foundryvtt-cli`.
- **Publicación:** cada commit en `main` (salvo cambios solo de `README.md` o `docs/`) lanza `.github/workflows/release.yml`: compila los compendios, pasa los tests, fija la versión `MAYOR.MENOR.<nº de commits>` en `system.json` y publica la release con el manifest. Para subir MAYOR.MENOR cambia `version` en `system.json`; un commit con `[skip release]` no genera release.
- Estructura: `module/` (reglas, hojas, chat, combate, macros, herramientas), `templates/` (Handlebars), `styles/`, `lang/es.json`, `icons/`, `tools/` y `tests/`.
- Los iconos de interfaz se regeneran con `python3 tools/build_icons.py <clon de github.com/game-icons/icons>` y `tools/icon_map.py`.

Las capturas de `docs/img` se generan sin Foundry, con las plantillas reales y los datos de los compendios: `npm install --no-save handlebars jsdom playwright` y `node tools/capturas/capturar.mjs` (Chrome o Chromium; ruta en `CHROME` si no se encuentra). Qué se captura está en `tools/capturas/capturas.config.mjs`.
