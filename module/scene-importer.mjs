import { t as tr } from "./i18n.mjs";
/* Importador de escenas: convierte imágenes de mapas en escenas con la cuadrícula (cuadrada o hexagonal) y el tamaño ya configurados.
   El nombre del fichero lleva los datos:  nombre_[c|h]_columnas_filas_[dpi].extensión
     · nombre    nombre de la escena (los «_» extra se convierten en espacios)
     · c | h     cuadrícula cuadrada o hexagonal (opcional; si falta, c)
     · columnas  casillas/hexágonos de base · filas  casillas/hexágonos de alto
     · dpi       píxeles por casilla/hexágono (opcional; si falta, el valor por defecto de los ajustes)
   Las funciones puras (`parsearArchivo`, `calcularEscena`) no usan Foundry y se prueban en tests/scene-importer.test.mjs. */

export const DPI_DEFECTO = 100;
export const EXT_IMAGEN = ["png", "jpg", "jpeg", "webp", "avif", "gif", "bmp", "svg", "webm", "mp4"];
const L = (k, d) => globalThis.game?.i18n?.format?.(k, d) ?? k;
const SQ3 = Math.sqrt(3);

/** Descompone el nombre de un fichero. Devuelve {nombre, tipo, cols, filas, dpi, avisos, completo}. */
export function parsearArchivo(fichero, { dpiDefecto = DPI_DEFECTO } = {}) {
  const avisos = [];
  let base = String(fichero ?? "").split(/[\\/]/).pop();
  try { base = decodeURIComponent(base); } catch { /* nombre sin codificar */ }
  const m = /\.([A-Za-z0-9]+)$/.exec(base);
  const ext = m ? m[1].toLowerCase() : "";
  if (m) base = base.slice(0, -m[0].length);
  const t = base.split("_").map(s => s.trim()).filter(s => s !== "");
  const esNum = s => /^\d+([.,]\d+)?$/.test(s);
  const nums = [];
  while (t.length && esNum(t[t.length - 1]) && nums.length < 3) nums.unshift(Number(t.pop().replace(",", ".")));
  let tipo = "c", explicito = false;
  if (t.length && /^[ch]$/i.test(t[t.length - 1])) { tipo = t.pop().toLowerCase(); explicito = true; }
  // Sin c/h y con tres números, un último valor < 30 no puede ser un dpi: es «nombre_2_30_20» (el 2 forma parte del nombre)
  if (!explicito && nums.length === 3 && nums[2] < 30) { t.push(String(nums.shift())); }
  const nombre = t.join(" ").replace(/\s+/g, " ").trim() || base.replace(/_/g, " ").trim() || "Escena";
  let [cols, filas, dpi] = nums.length >= 2 ? nums : [nums[0] ?? null, null, null];
  if (nums.length === 1) { avisos.push(L("MARCA.Scene.Warn.OneNumber")); filas = null; }
  if (!nums.length) avisos.push(L("MARCA.Scene.Warn.NoSize"));
  if (!explicito && nums.length) avisos.push(L("MARCA.Scene.Warn.NoType"));
  const entero = (v, min, max) => Number.isInteger(v) && v >= min && v <= max;
  if (cols != null && !entero(cols, 1, 500)) { avisos.push(L("MARCA.Scene.Warn.BadCount", { n: cols })); cols = null; }
  if (filas != null && !entero(filas, 1, 500)) { avisos.push(L("MARCA.Scene.Warn.BadCount", { n: filas })); filas = null; }
  if (dpi != null && !(Number.isFinite(dpi) && dpi >= 30 && dpi <= 1000)) { avisos.push(L("MARCA.Scene.Warn.BadDpi", { n: dpi })); dpi = null; }
  const dpiDado = dpi != null;
  if (!dpiDado) dpi = dpiDefecto;
  return { fichero: String(fichero ?? ""), nombre, tipo, explicito, cols, filas, dpi: Math.round(dpi), dpiDado, ext, esImagen: !ext || EXT_IMAGEN.includes(ext), avisos, completo: cols != null && filas != null };
}

/** Tipos de cuadrícula de Foundry (CONST.GRID_TYPES) según orientación y paridad. */
export function tipoCuadricula(tipo, orientacion = "rows", paridad = "odd", GRID = globalThis.CONST?.GRID_TYPES ?? { GRIDLESS: 0, SQUARE: 1, HEXODDR: 2, HEXEVENR: 3, HEXODDQ: 4, HEXEVENQ: 5 }) {
  if (tipo !== "h") return GRID.SQUARE;
  return orientacion === "cols" ? (paridad === "even" ? GRID.HEXEVENQ : GRID.HEXODDQ) : (paridad === "even" ? GRID.HEXEVENR : GRID.HEXODDR);
}

/** Tamaño en píxeles del área de la cuadrícula. En hexágonos, `dpi` es la distancia entre lados paralelos (como hace Foundry). */
export function dimensiones({ tipo, cols, filas, dpi, orientacion = "rows" }) {
  const s = dpi;
  if (tipo !== "h") return { width: Math.round(cols * s), height: Math.round(filas * s) };
  const vertice = 2 * s / SQ3;   // distancia entre vértices opuestos
  if (orientacion === "cols") return { width: Math.round(vertice + (cols - 1) * 0.75 * vertice), height: Math.round(filas * s + (cols > 1 ? s / 2 : 0)) };
  return { width: Math.round(cols * s + (filas > 1 ? s / 2 : 0)), height: Math.round(vertice + (filas - 1) * 0.75 * vertice) };
}

/** Datos de creación de la escena (Scene) a partir de la configuración. `cfg.src` es la ruta de la imagen. */
export function calcularEscena(cfg, { GRID, distancia = 1.5, unidades = "m" } = {}) {
  const { width, height } = dimensiones(cfg);
  const color = cfg.colorCuadricula ?? "#000000";
  const datos = {
    name: cfg.nombre, width, height, padding: cfg.padding ?? 0,
    background: { src: cfg.src ?? null, offsetX: cfg.desplX ?? 0, offsetY: cfg.desplY ?? 0 },
    grid: { type: tipoCuadricula(cfg.tipo, cfg.orientacion, cfg.paridad, GRID), size: Math.round(cfg.dpi), distance: cfg.distancia ?? distancia, units: cfg.unidades ?? unidades, color, alpha: cfg.alfaCuadricula ?? 0.2 },
    tokenVision: cfg.vision ?? true, fog: { exploration: cfg.niebla ?? true }, navigation: cfg.navegacion ?? false
  };
  if (cfg.luzGlobal != null) datos.environment = { globalLight: { enabled: !!cfg.luzGlobal } };
  if (cfg.carpeta) datos.folder = cfg.carpeta;
  return datos;
}

/** Comprobación de la imagen frente a lo que dice el nombre: devuelve avisos y el dpi que implica la propia imagen. */
export function revisarImagen(cfg, img) {
  if (!img?.w || !img?.h || !cfg.cols || !cfg.filas) return { avisos: [], dpiImagen: null };
  const { width, height } = dimensiones(cfg), avisos = [];
  const impl = Math.round(img.w / dimensiones({ ...cfg, dpi: 1000 }).width * 1000);   // dpi que implica el ancho real de la imagen
  const rx = img.w / width, ry = img.h / height;
  if (Math.abs(rx / ry - 1) > 0.03) avisos.push(L("MARCA.Scene.Warn.Aspect", { img: `${img.w}×${img.h}`, esc: `${width}×${height}` }));
  if (cfg.dpiDado && Math.abs(rx - 1) > 0.05 && Math.abs(ry - 1) > 0.05) avisos.push(L("MARCA.Scene.Warn.Size", { img: `${img.w}×${img.h}`, esc: `${width}×${height}`, dpi: impl }));
  return { avisos, dpiImagen: impl };
}

/* ───────────────────────────── Parte con Foundry ───────────────────────────── */
const ID = "marca-del-este";
const esc = t => String(t ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
const FP = () => foundry.applications.apps.FilePicker.implementation;
const prefs = () => ({ orientacion: "rows", paridad: "odd", existente: "actualizar", carpeta: tr("marca-del-este.UI.EscenasImportadas"), activar: false, ...(game.settings.get(ID, "sceneImportPrefs") ?? {}) });

export const dpiPorDefecto = () => Number(game.settings.get(ID, "sceneDefaultDpi")) || DPI_DEFECTO;

/** Carga la imagen para conocer su tamaño en píxeles. */
function medir(src) {
  return new Promise(res => {
    if (/\.(webm|mp4)$/i.test(src)) return res(null);
    const i = new Image(); i.onload = () => res({ w: i.naturalWidth, h: i.naturalHeight }); i.onerror = () => res(null); i.src = src;
  });
}
async function asegurarDirectorio(origen, ruta) {
  const partes = ruta.split("/").filter(Boolean); let acum = "";
  for (const p of partes) { acum = acum ? `${acum}/${p}` : p; try { await FP().createDirectory(origen, acum); } catch { /* ya existe */ } }
}
async function carpetaEscenas(nombre) {
  if (!nombre) return null;
  const f = game.folders.find(x => x.type === "Scene" && x.name === nombre) ?? await Folder.create({ name: nombre, type: "Scene" });
  return f.id;
}

/** Crea o actualiza una escena a partir de una configuración ya completa. Devuelve {escena, accion}. */
export async function crearEscena(cfg, opciones = {}) {
  const grid = game.system.grid ?? {};
  const datos = calcularEscena(cfg, { GRID: CONST.GRID_TYPES, distancia: grid.distance ?? 1.5, unidades: grid.units ?? "m" });
  const previa = game.scenes.find(s => s.name === cfg.nombre);
  let escena, accion = "creada";
  if (previa && opciones.existente === "omitir") return { escena: previa, accion: "omitida" };
  if (previa && opciones.existente !== "duplicar") { const { name, folder, ...resto } = datos; await previa.update(resto); escena = previa; accion = "actualizada"; }
  else escena = await Scene.create(datos);
  try { const { thumb } = await escena.createThumbnail({ img: cfg.src }); if (thumb) await escena.update({ thumb }); } catch (e) { console.warn("Marca del Este | miniatura de escena", e); }
  return { escena, accion };
}

/** Diálogo de importación: elegir imágenes (o una carpeta del servidor), revisar/editar los datos y crear las escenas. */
export async function importarEscenasDialogo() {
  if (!game.user.isGM) return ui.notifications.warn(L("MARCA.Scene.NoPermission"));
  const P = prefs(), dpiDef = dpiPorDefecto(), filas = [];
  const opts = (lst, sel) => lst.map(([v, t]) => `<option value="${v}" ${v === sel ? "selected" : ""}>${esc(t)}</option>`).join("");
  const contenido = `
    <a class="info" tabindex="0" data-tooltip="${esc(L("MARCA.Scene.Hint"))}" aria-label="${esc(L("MARCA.Scene.Hint"))}"><i class="fa-solid fa-circle-info"></i></a>
    <p class="scene-pattern"><code>${L("MARCA.Scene.Pattern")}</code><br><small>${L("MARCA.Scene.Example", { dpi: dpiDef })}</small></p>
    <div class="scene-drop" tabindex="0"><i class="fa-solid fa-images"></i> <span>${L("MARCA.Scene.Drop")}</span>
      <input type="file" data-files accept="image/*,video/webm,video/mp4" multiple hidden></div>
    <div class="scene-actions"><button type="button" data-act="files"><i class="fa-solid fa-file-image"></i> ${L("MARCA.Scene.PickFiles")}</button>
      <button type="button" data-act="folder"><i class="fa-solid fa-folder-open"></i> ${L("MARCA.Scene.PickFolder")}</button>
      <button type="button" data-act="manual"><i class="fa-solid fa-pen-to-square"></i> ${L("MARCA.Scene.AddManual")}</button></div>
    <div class="scene-table-wrap"><table class="scene-table"><thead><tr><th>${L("MARCA.Scene.Name")}</th><th>${L("MARCA.Scene.Type")}</th><th>${L("MARCA.Scene.Cols")}</th><th>${L("MARCA.Scene.Rows")}</th><th>DPI</th><th>X</th><th>Y</th><th></th></tr></thead><tbody></tbody></table></div>
    <fieldset class="scene-opts"><legend>${L("MARCA.Scene.Options")}</legend>
      <label>${L("MARCA.Scene.Orientation")} <select name="orientacion">${opts([["rows", L("MARCA.Scene.Pointy")], ["cols", L("MARCA.Scene.Flat")]], P.orientacion)}</select></label>
      <label>${L("MARCA.Scene.Parity")} <select name="paridad">${opts([["odd", L("MARCA.Scene.Odd")], ["even", L("MARCA.Scene.Even")]], P.paridad)}</select></label>
      <label>${L("MARCA.Scene.Distance")} <input type="number" name="distancia" step="0.5" min="0" value="${game.system.grid?.distance ?? 1.5}"> <input type="text" name="unidades" size="3" value="${esc(game.system.grid?.units ?? "m")}"></label>
      <label>${L("MARCA.Scene.Folder")} <input type="text" name="carpeta" value="${esc(P.carpeta)}"></label>
      <label>${L("MARCA.Scene.Existing")} <select name="existente">${opts([["actualizar", L("MARCA.Scene.Update")], ["omitir", L("MARCA.Scene.Skip")], ["duplicar", L("MARCA.Scene.Duplicate")]], P.existente)}</select></label>
      <label class="check"><input type="checkbox" name="luzGlobal"> ${L("MARCA.Scene.GlobalLight")}</label>
      <label class="check"><input type="checkbox" name="vision" checked> ${L("MARCA.Scene.Vision")}</label>
      <label class="check"><input type="checkbox" name="activar" ${P.activar ? "checked" : ""}> ${L("MARCA.Scene.Open")}</label>
    </fieldset>`;
  const dlg = await foundry.applications.api.DialogV2.wait({
    window: { title: L("MARCA.Scene.Title"), resizable: true }, classes: ["marca-scene-import"], position: { width: 760 }, rejectClose: false, content: contenido,
    render: (ev, dialog) => enlazar(dialog.element, filas, dpiDef),
    buttons: [{ action: "ok", label: L("MARCA.Scene.Go"), icon: "fa-solid fa-map", default: true, callback: (ev, btn, dialog) => { const f = new foundry.applications.ux.FormDataExtended(btn.form).object; return { f, filas }; } },
      { action: "cancel", label: L("MARCA.Scene.Cancel") }]
  });
  if (!dlg?.filas?.length) return;
  return ejecutar(dlg.filas, dlg.f);
}

function enlazar(el, filas, dpiDef) {
  const tbody = el.querySelector("tbody"), input = el.querySelector("input[data-files]"), drop = el.querySelector(".scene-drop");
  const opcion = (v, t, s) => `<option value="${v}" ${v === s ? "selected" : ""}>${t}</option>`;
  const pintar = () => {
    tbody.innerHTML = filas.map((r, i) => `<tr data-i="${i}" class="${r.avisos.length ? "warn" : ""} ${r.completo ? "" : "bad"}">
      <td><input type="text" data-k="nombre" value="${esc(r.nombre)}" title="${esc(r.fichero)}"></td>
      <td><select data-k="tipo">${opcion("c", L("MARCA.Scene.Square"), r.tipo)}${opcion("h", L("MARCA.Scene.Hex"), r.tipo)}</select></td>
      <td><input type="number" data-k="cols" min="1" max="500" value="${r.cols ?? ""}"></td><td><input type="number" data-k="filas" min="1" max="500" value="${r.filas ?? ""}"></td>
      <td><input type="number" data-k="dpi" min="10" max="1000" value="${r.dpi}"></td>
      <td><input type="number" data-k="desplX" value="${r.desplX ?? 0}"></td><td><input type="number" data-k="desplY" value="${r.desplY ?? 0}"></td>
      <td><button type="button" data-act="del" title="${L("MARCA.Scene.Remove")}"><i class="fa-solid fa-trash"></i></button></td></tr>
      <tr data-i="${i}" class="info ${r.avisos.length || r.img ? "" : "empty"}"><td colspan="8">${r.img ? `<span class="dims">${tr("marca-del-este.UI.WHPx", { w: r.img.w, h: r.img.h })}</span> ` : ""}${r.avisos.map(a => `<span class="w">${esc(a)}</span>`).join(" ")}${r.sugerencia ? ` <a data-act="usar" data-dpi="${r.sugerencia}">${L("MARCA.Scene.UseDpi", { dpi: r.sugerencia })}</a>` : ""}</td></tr>`).join("");
  };
  const reevaluar = async r => {
    const rev = revisarImagen({ ...r, orientacion: el.querySelector("[name=orientacion]").value }, r.img);
    r.avisos = [...(r.base ?? []), ...rev.avisos]; r.sugerencia = rev.avisos.length && rev.dpiImagen && rev.dpiImagen !== r.dpi ? rev.dpiImagen : null; r.completo = !!(r.cols && r.filas);
  };
  const añadir = async (origen, ruta, nombreFich) => {
    const p = parsearArchivo(nombreFich, { dpiDefecto: dpiDef });
    if (!p.esImagen) return;
    const r = { ...p, origen, ruta, base: p.avisos, desplX: 0, desplY: 0 };
    const url = origen instanceof File ? URL.createObjectURL(origen) : ruta;
    r.img = await medir(url); if (origen instanceof File) setTimeout(() => URL.revokeObjectURL(url), 5000);
    await reevaluar(r); filas.push(r); pintar();
  };
  const leerFicheros = async lista => { for (const f of lista) await añadir(f, null, f.name); };
  input.addEventListener("change", () => leerFicheros([...input.files]));
  drop.addEventListener("click", () => input.click());
  drop.addEventListener("dragover", ev => { ev.preventDefault(); drop.classList.add("over"); });
  drop.addEventListener("dragleave", () => drop.classList.remove("over"));
  drop.addEventListener("drop", ev => { ev.preventDefault(); drop.classList.remove("over"); leerFicheros([...ev.dataTransfer.files]); });
  el.addEventListener("click", async ev => {
    const b = ev.target.closest("[data-act]"); if (!b) return;
    const act = b.dataset.act, i = Number(b.closest("tr")?.dataset.i);
    if (act === "files") input.click();
    else if (act === "manual") { const p = parsearArchivo("Escena_c_20_15", { dpiDefecto: dpiDef }); filas.push({ ...p, nombre: "", cols: null, filas: null, completo: false, avisos: [], base: [], fichero: "", origen: null, ruta: null, desplX: 0, desplY: 0 }); pintar(); }
    else if (act === "del") { filas.splice(i, 1); pintar(); }
    else if (act === "usar") { filas[i].dpi = Number(b.dataset.dpi); await reevaluar(filas[i]); pintar(); }
    else if (act === "folder") {
      new (FP())({ type: "folder", callback: async (ruta, picker) => {
        const origen = picker?.activeSource ?? "data", res = await FP().browse(origen, ruta);
        for (const f of res.files.filter(f => EXT_IMAGEN.includes(f.split(".").pop().toLowerCase()))) await añadir(null, f, f);
      } }).render({ force: true });
    }
  });
  el.addEventListener("change", async ev => {
    const c = ev.target.closest("[data-k]"); if (!c) return;
    const r = filas[Number(c.closest("tr").dataset.i)], k = c.dataset.k;
    r[k] = ["cols", "filas", "dpi", "desplX", "desplY"].includes(k) ? (c.value === "" ? null : Number(c.value)) : c.value;
    if (k === "dpi") r.dpiDado = true;
    await reevaluar(r); pintar();
  });
  el.querySelector("[name=orientacion]").addEventListener("change", async () => { for (const r of filas) await reevaluar(r); pintar(); });
}

async function ejecutar(filas, f) {
  const ok = filas.filter(r => r.nombre && r.cols && r.filas && r.dpi);
  const faltan = filas.length - ok.length;
  if (faltan) ui.notifications.warn(L("MARCA.Scene.Incomplete", { n: faltan }));
  await game.settings.set(ID, "sceneImportPrefs", { orientacion: f.orientacion, paridad: f.paridad, existente: f.existente, carpeta: f.carpeta, activar: !!f.activar });
  const carpeta = await carpetaEscenas(f.carpeta?.trim());
  const destino = `worlds/${game.world.id}/escenas`, resultados = [];
  for (const r of ok) {
    try {
      let src = r.ruta;
      if (r.origen instanceof File) {
        if (!game.user.can("FILES_UPLOAD")) throw new Error(L("MARCA.Scene.NoUpload"));
        await asegurarDirectorio("data", destino);
        const sub = await FP().upload("data", destino, r.origen, {}, { notify: false }); src = sub?.path;
        if (!src) throw new Error(L("MARCA.Scene.UploadFailed"));
      }
      const { escena, accion } = await crearEscena({ ...r, src, orientacion: f.orientacion, paridad: f.paridad, distancia: Number(f.distancia), unidades: f.unidades, luzGlobal: f.luzGlobal ? true : null, vision: !!f.vision, carpeta }, { existente: f.existente });
      resultados.push({ r, escena, accion });
    } catch (e) { console.error(e); resultados.push({ r, error: e.message }); }
  }
  const lineas = resultados.map(x => x.error ? `<li>⚠️ ${esc(x.r.nombre)}: ${esc(x.error)}</li>` : `<li>@UUID[${x.escena.uuid}]{${esc(x.escena.name)}} — ${L(`MARCA.Scene.Done.${x.accion}`)} (${x.escena.width}×${x.escena.height}, ${x.r.tipo === "h" ? L("MARCA.Scene.Hex") : L("MARCA.Scene.Square")} ${x.r.cols}×${x.r.filas})</li>`);
  const html = await foundry.applications.ux.TextEditor.implementation.enrichHTML(`<ul>${lineas.join("")}</ul>`);
  ui.notifications.info(L("MARCA.Scene.Summary", { n: resultados.filter(x => !x.error).length }));
  await foundry.applications.api.DialogV2.prompt({ window: { title: L("MARCA.Scene.Report") }, rejectClose: false, content: html, ok: { label: L("MARCA.Import.Close") } });
  const primera = resultados.find(x => x.escena && x.accion !== "omitida");
  if (f.activar && primera) await primera.escena.view();
  return resultados;
}
