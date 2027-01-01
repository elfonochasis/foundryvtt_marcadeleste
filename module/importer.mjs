/* Importador de personajes del generador de «Aventuras en la Marca del Este» / «Crónicas de la Marca» (JSON, formatoVersion 2 y 3).
   `construir` es una función pura (recibe un buscador de objetos) para poder probarla sin Foundry; `importar` la conecta con los compendios y crea el actor. */
import { defaultAbility } from "./skills.mjs";
import { tableFor, MASTERY_TABLES } from "./mastery.mjs";
import { t as tr, registraDatos } from "./i18n.mjs";

const ENT = { "&amp;": "&", "&lt;": "<", "&gt;": ">", "&quot;": '"', "&#39;": "'", "&nbsp;": " ", "&aacute;": "á", "&eacute;": "é", "&iacute;": "í", "&oacute;": "ó", "&uacute;": "ú", "&ntilde;": "ñ" };
export const limpiar = s => (s == null ? "" : String(s).replace(/&#?\w+;/g, m => ENT[m] ?? m).trim());
export const normalizar = s => limpiar(s).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/\s*\(.*\)\s*$/, "").replace(/\s+/g, " ").trim();
const num = v => { const n = Number(String(v ?? "").replace(",", ".")); return Number.isFinite(n) ? n : 0; };
const lista = v => (Array.isArray(v) ? v : v && typeof v === "object" ? Object.values(v) : []);
const bonus = t => { const m = /([+-]\d+)/.exec(String(t ?? "")); return m ? Number(m[1]) : 0; };
const html = t => (t ? `<p>${limpiar(t).replace(/\n+/g, "</p><p>")}</p>` : "");
export const base_ac = (buscar, n) => buscar("equipment", n)?.system?.acBonus ?? 0;
const JUEGOS = { alme: "aventuras", clme: "cronicas" };
const TIPO_ES = { weapon: "arma", armor: "armadura", equipment: "equipo", consumable: "consumible", spell: "conjuro", feature: "rasgo" };
const MONEDAS = { mpl: "pt", mo: "oro", me: "electrum", mp: "plata", mc: "cobre" };

/** Habilidades especiales del generador → rasgos del Compendio con otro nombre (el primero que exista en la clase/especie, o si no en el compendio de rasgos). */
export const ALIAS_HABILIDADES = [
  [/infravisi[oó]n/i, ["Infravisión mejorada", "Infravisión"]], [/inmune a los venenos/i, ["Inmunidad a los venenos naturales", "Resistencia a la magia y a los venenos"]],
  [/bonificador exp/i, ["Bonificador de experiencia especial del asesino"]], [/identificar especie/i, ["Identificar naturaleza"]], [/par[aá]lisis/i, ["Inmunidad a la parálisis"]],
  [/ataque extra|ataques? adicional/i, ["Ataques adicionales", "Ataque extra"]], [/apu[nñ]alar/i, ["Apuñalar por la espalda"]], [/sorprendido/i, ["Difícil de sorprender", "Alerta"]],
  [/contra goblinoides/i, ["Enemigos favoritos"]], [/sanar enfermedad|inmune a las enfermedades/i, ["Curar enfermedad"]], [/aura de protecci/i, ["Detectar el mal"]],
  [/comunicaci[oó]n b[aá]sica/i, ["Idiomas subterráneos"]], [/mam[ií]feros de madriguera/i, ["Comunicación con mamíferos de madriguera"]], [/ventriloquia/i, ["Ilusionista"]],
  [/ataques a distancia/i, ["Puntería"]], [/ca contra criaturas/i, ["Pequeño"]], [/contener la respiraci/i, ["Contener la respiración"]], [/caminar sobre el agua/i, ["Caminar sobre el agua"]],
  [/primer asalto por miedo/i, ["Aspecto temible"]], [/abisal/i, ["Idioma abisal"]], [/dragon/i, ["Combate contra dragones", "Inmunidad cromática"]], [/asustar persona/i, ["Asustar persona o monstruo"]],
  [/conjuros raciales/i, ["Conjuros diarios"]], [/idiomas:/i, ["Idiomas"]], [/estilo de magia/i, ["Estilo de magia xorandyr"]], [/lenguaje de signos/i, ["Lenguaje de signos"]]];
const NOMBRES_ALIAS = [...new Set(ALIAS_HABILIDADES.flatMap(a => a[1]))];

/** Nombre de clase probable: «Guerrero de Xorandor» → «Guerrero» si la variante no existe en los compendios. */
const nombresClase = n => [limpiar(n), limpiar(n).replace(/\s+de Xorandor$/i, "")];

/**
 * @param {object} json  Personaje del generador.
 * @param {(tipo:string, nombre:string)=>object|null} buscar  Devuelve el objeto (datos de origen) del compendio o null.
 * @returns {{actor:object, items:object[], avisos:string[], nuevos:object[], sinMapear:Object<string,string[]>}} `sinMapear`: lo que no se ha podido enlazar con el Compendio, por categoría.
 */
export function construir(json, buscar) {
  const avisos = [], sin = { clase: [], especie: [], objetos: [], conjuros: [], maestrias: [], habilidades: [], campos: [] };
  const nuevos = [];   // objetos sin entrada en el Compendio: se crean también como Items del mundo
  const est = json.estadisticas ?? {}, juego = JUEGOS[json.juego];
  if (!juego) throw new Error(tr("marca-del-este.UI.JuegoDesconocidoJuego", { juego: json.juego }));
  const aventuras = juego === "aventuras", A = json.caracteristicas ?? {};
  const hpTotal = num(est.pg) || lista(json.pg).reduce((t, n) => t + num(n), 0) || 1;
  const sys = {
    ruleset: juego,
    abilities: Object.fromEntries(["fue", "des", "con", "int", "sab", "car"].map(k => [k, { value: num(A[k]) || 10, ...(aventuras ? {} : { primary: !!json.primarias?.[k] }) }])),
    details: { level: num(json.nivel) || 1, alignment: limpiar(json.alineamiento), height: limpiar(json.altura), weight: limpiar(json.peso), sex: limpiar(json.sexo), age: limpiar(json.edad), hair: limpiar(json.cabello), eyes: limpiar(json.ojos), marks: limpiar(json.marcas),
      languages: lista(json.idiomas).map(limpiar).filter(i => i && !/^\d+$/.test(i)).join(", ") },
    hp: { value: hpTotal, max: hpTotal },
    money: Object.fromEntries(Object.entries(MONEDAS).map(([k, v]) => [v, num(json.tesoro?.[k])])),
    notes: [json.descripcion && `<h3>${tr("marca-del-este.UI.Descripcion")}</h3>${html(json.descripcion)}`, json.historia && `<h3>${tr("marca-del-este.UI.Historia")}</h3>${html(json.historia)}`, json.notas && `<h3>${tr("marca-del-este.UI.Notas")}</h3>${html(json.notas)}`].filter(Boolean).join("")
  };
  if (lista(json.idiomas).some(i => /^\d+$/.test(String(i)))) sin.campos.push(tr("marca-del-este.UI.IdiomasVienenComoCodigosNumericos"));
  if (lista(json.idiomas).some(i => /^\d+$/.test(String(i)))) avisos.push(tr("marca-del-este.UI.LosIdiomasVienenComoCodigosNumericos"));
  if (est.pg && lista(json.pg).length) sys.hp.max = sys.hp.value = num(est.pg);
  // Habilidades extendidas: {"1":{nivel,nombre}} — «nivel» son los puntos gastados
  sys.extSkills = lista(json.habilidadesExtendidas).filter(h => h?.nombre).map(h => ({ name: limpiar(h.nombre), ability: defaultAbility(h.nombre), points: num(h.nivel) }));
  // Maestrías de arma (solo Aventuras): nivel 0–5 por tabla
  sys.masteries = [];
  for (const m of lista(json.maestrias)) {
    if (!(num(m.nivel) > 0)) continue;
    const nombre = limpiar(m.nombre).replace(/^maestr[ií]a (?:en|con) /i, ""), t = MASTERY_TABLES.find(t => t.names.some(a => normalizar(a) === normalizar(nombre)));
    if (t) sys.masteries.push({ weapon: t.title, level: Math.min(5, num(m.nivel)) }); else { avisos.push(tr("marca-del-este.UI.MaestriaSinTablaEnElCompendio", { nombre })); sin.maestrias.push(nombre); }
  }
  const items = [];
  const clonar = o => JSON.parse(JSON.stringify(o));
  /** Crea el objeto a partir del compendio (si existe) o de los datos del JSON; `sistema` se aplica encima. */
  const poner = (tipo, nombre, sistema = {}, soloNuevo = {}) => {
    const base = buscar(tipo, nombre); if (!base && tipo !== "spell") sin.objetos.push(`${limpiar(nombre)} (${TIPO_ES[tipo] ?? tipo})`);
    const it = base ? clonar(base) : { name: limpiar(nombre), type: tipo, system: { ruleset: juego, ...soloNuevo } };
    delete it._id; it.system = { ...it.system, ...sistema }; items.push(it); if (!base) nuevos.push(it); return { it, base };
  };
  // Clase y especie
  const c = typeof json.clase === "object" ? json.clase?.nombre : json.clase, nc = nombresClase(c ?? est.datos?.clase);
  const clase = nc.map(n => buscar("class", n)).find(Boolean);
  if (clase) { const it = clonar(clase); delete it._id; items.push(it); if (nc[0] !== clase.name) avisos.push(tr("marca-del-este.UI.ClasePNoExisteSeUsa", { p: nc[0], name: clase.name })); }
  else { avisos.push(tr("marca-del-este.UI.ClaseNoEncontradaP", { p: nc[0] })); sin.clase.push(nc[0]); }
  const esp = est.datos?.especie ?? json.especie?.nombre;
  if (!aventuras && esp) { const e = buscar("species", esp); if (e) { const it = clonar(e); delete it._id; items.push(it); } else { avisos.push(tr("marca-del-este.UI.EspecieNoEncontradaEsp", { esp })); sin.especie.push(limpiar(esp)); } }
  // Equipo
  let cuerpo = false, escudo = false;
  for (const e of lista(json.equipo)) {
    const cod = String(e.tipo?.codigo ?? ""), cant = Math.max(0, num(e.cantidad) || 1), fisico = { quantity: cant, weight: num(e.peso), ve: num(e.ve), cost: num(e.coste) };
    const mb = bonus(e.bonificadorMagico), desc = e.descripcion ? { description: e.descripcion } : {};
    if (cod === "2" || e.esArma) {
      poner("weapon", e.nombre, { quantity: cant, bonus: mb, magic: lista(e.propiedadesMagicas).map(limpiar).join(", ") }, { ...desc, ...fisico, damage: limpiar(e.dano) || "1d4", ranged: !e.esArmaCC });
    } else if (cod === "1") {
      const esEscudo = /escudo/i.test(e.nombre), usar = esEscudo ? !escudo : !cuerpo; if (esEscudo) escudo ||= usar; else cuerpo ||= usar;
      const base = buscar("armor", e.nombre);
      poner("armor", e.nombre, { quantity: cant, equipped: usar, ...(base ? { acBonus: (base.system.acBonus ?? 0) + mb } : {}) }, { ...desc, ...fisico, acBonus: (aventuras ? Math.max(0, 9 - num(e.ca)) : num(e.ca)) + mb });   // Aventuras: CA descendente; Crónicas: bonificador directo
    } else if (cod === "11" || cod === "12") {
      poner("consumable", e.nombre, { quantity: cant }, { ...desc, ...fisico });
    } else {
      // «ca» en objetos mágicos: valor de CA (positivo, p. ej. Brazales +8 → CA 1) o modificador (negativo, p. ej. Anillo de Protección +3 → −3)
      const ca = e.ca == null ? 0 : num(e.ca), prot = !aventuras ? Math.abs(ca) : ca > 0 ? Math.max(0, 9 - ca) : -ca;
      const capa = /^capa de protecci[oó]n/i.test(limpiar(e.nombre));   // la capa mejora también las salvaciones
      const { it } = poner("equipment", e.nombre, { quantity: cant, ...(prot && !(base_ac(buscar, e.nombre)) ? { acBonus: prot } : {}), ...(prot ? { equipped: true } : {}), ...(capa && prot ? { saveBonus: prot } : {}) }, { ...desc, ...fisico });
      if (it.system.abilityMods?.length) it.system.equipped = true;   // cinturones, guanteletes, diademas…
    }
  }
  // Conjuros: se preparan tantos como indica «cantidad»
  for (const s of lista(json.conjuros)) {
    const base = buscar("spell", s.nombre);
    if (!base) { avisos.push(tr("marca-del-este.UI.ConjuroNoEncontradoSeCreaSin", { nombre: limpiar(s.nombre) })); sin.conjuros.push(limpiar(s.nombre)); }
    poner("spell", s.nombre, { prepared: Math.max(1, num(s.cantidad) || 1), used: 0 }, { level: 1, range: limpiar(s.alcance), duration: limpiar(s.duracion), description: s.descripcion ?? html(s.efecto) });
  }
  // Habilidades especiales (clase y especie) que no tienen rasgo equivalente en el Compendio
  const rasgos = new Set(items.filter(i => ["class", "species"].includes(i.type)).flatMap(i => (i.system.features ?? []).map(f => normalizar(f.name))));
  const hay = n => { const t = normalizar(n); return [...rasgos].some(r => r === t || r.includes(t) || t.includes(r)); };
  const descJson = new Map([...lista(json.clase?.habilidadesEspeciales), ...lista(json.especie?.habilidadesEspeciales)].filter(h => h?.texto).map(h => [normalizar(h.texto), h.descripcion]));
  for (const h of lista(est.habilidades_especiales)) {
    const t = normalizar(h.texto); if (!t) continue;
    if (hay(h.texto)) continue;
    const alias = ALIAS_HABILIDADES.filter(([re]) => re.test(h.texto)).flatMap(a => a[1]);
    if (alias.some(hay)) continue;
    // rasgo suelto del Compendio (p. ej. los del elfo oscuro de Xorandor): se añade al personaje
    const r = [h.texto, ...alias].map(n => buscar("feature", n)).find(Boolean);
    if (r) { if (!items.some(i => i.name === r.name)) { const it = clonar(r); delete it._id; items.push(it); } continue; }
    // sin equivalente: se crea a partir de los datos del JSON si traen descripción
    const d = descJson.get(t);
    if (d && d !== limpiar(h.texto)) { const nuevo = { name: limpiar(h.texto), type: "feature", system: { ruleset: juego, description: html(d), source: "Importado", level: 1 } }; items.push(nuevo); nuevos.push(nuevo); sin.habilidades.push(tr("marca-del-este.UI.TextoCreadaDesdeElJson", { texto: limpiar(h.texto) })); }
    else sin.habilidades.push(limpiar(h.texto));
  }
  // Campos del JSON con contenido que el importador no traslada
  for (const [k, et] of [["armaEntrenamiento", tr("marca-del-este.UI.ArmaDeEntrenamiento")], ["armaEspecializacion", tr("marca-del-este.UI.ArmaDeEspecializacion")], ["formasSalvajes", tr("marca-del-este.UI.FormasSalvajes")], ["otrasHabilidades", tr("marca-del-este.UI.OtrasHabilidades")]]) {
    const v = json[k]; if (v != null && v !== "" && !(Array.isArray(v) && !v.length) && !(typeof v === "object" && !Object.keys(v).length)) sin.campos.push(et);
  }
  if (lista(est.otras_habilidades).length) sin.campos.push(tr("marca-del-este.UI.OtrasHabilidades"));
  const actor = { name: limpiar(json.personaje) || tr("marca-del-este.UI.Aventurero"), type: "character", system: sys,
    flags: { "marca-del-este": { importacion: { id: json.id ?? null, formatoVersion: json.formatoVersion ?? null, juego: json.juego, creadoEn: json.creadoEn ?? null, reglas: json.reglas ?? null } } } };
  return { actor, items, avisos, nuevos, sinMapear: Object.fromEntries(Object.entries(sin).map(([k, v]) => [k, [...new Set(v)]])) };
}

/* ---------- Integración con Foundry ---------- */
const L = k => game.i18n.localize(k);
/** Índice de los compendios de Item de la variante activa (primero los base, luego los suplementos). */
async function indice() {
  const prefijo = CONFIG.MARCA.variant.like === "d20" ? "cronicas" : "aventuras";
  const packs = game.packs.filter(p => p.documentName === "Item" && p.collection.startsWith(`marca-del-este.${prefijo}-`)).sort((a, b) => /suplemento/.test(a.collection) - /suplemento/.test(b.collection));
  const mapa = new Map();
  for (const p of packs) for (const e of await p.getIndex()) { const k = `${e.type}|${normalizar(e.name)}`; if (!mapa.has(k)) mapa.set(k, { p, id: e._id }); }
  return mapa;
}
/** Crea en el mundo, como Items nuevos (carpeta «Importados»), los objetos que no existen en los compendios ni en el mundo. */
export async function crearEnMundo(nuevos) {
  const faltan = [], vistos = new Set();
  for (const it of nuevos) {
    const k = `${it.type}|${normalizar(it.name)}`;
    if (vistos.has(k) || game.items.some(i => i.type === it.type && normalizar(i.name) === normalizar(it.name))) continue;
    vistos.add(k); faltan.push(it);
  }
  if (!faltan.length) return [];
  const nombre = L("MARCA.Import.Folder"), carpeta = game.folders.find(f => f.type === "Item" && f.name === nombre) ?? await Folder.create({ name: nombre, type: "Item" });
  const docs = faltan.map(it => { const d = JSON.parse(JSON.stringify(it)); delete d._id; d.folder = carpeta.id; return d; });
  await Item.createDocuments(docs);
  return docs;
}
export async function importar(json, { silencioso = false } = {}) {
  const juego = JUEGOS[json.juego], variante = CONFIG.MARCA.variant.like === "d20" ? "cronicas" : "aventuras";
  if (juego !== variante || CONFIG.MARCA.variant.engine === "estelar") return ui.notifications.error(game.i18n.format("MARCA.Import.WrongGame", { json: json.juego, world: variante }));
  const mapa = await indice(), cache = new Map();
  // `buscar` es síncrona: se resuelven antes los documentos que hacen falta
  const pedidos = new Set([...lista(json.equipo).map(e => [e.esArma || String(e.tipo?.codigo) === "2" ? "weapon" : String(e.tipo?.codigo) === "1" ? "armor" : null, e.nombre]), ...lista(json.conjuros).map(s => ["spell", s.nombre])].filter(([t]) => t).map(x => x.join("|")));
  const nombres = [...nombresClase(typeof json.clase === "object" ? json.clase?.nombre : json.clase).map(n => ["class", n]), ["species", json.estadisticas?.datos?.especie], ...lista(json.equipo).map(e => ["equipment", e.nombre]), ...lista(json.equipo).map(e => ["consumable", e.nombre]), ...lista(json.estadisticas?.habilidades_especiales).flatMap(h => [["feature", h.texto], ...NOMBRES_ALIAS.map(n => ["feature", n])]), ...[...pedidos].map(x => x.split("|"))];
  for (const [t, n] of nombres) { if (!n) continue; const r = mapa.get(`${t}|${normalizar(n)}`); if (r && !cache.has(`${t}|${normalizar(n)}`)) cache.set(`${t}|${normalizar(n)}`, (await r.p.getDocument(r.id)).toObject()); }
  // Los objetos que ya se crearon en el mundo en una importación anterior cuentan como encontrados
  const delMundo = (t, n) => game.items.find(i => i.type === t && normalizar(i.name) === normalizar(n))?.toObject() ?? null;
  const { actor, items, avisos, nuevos, sinMapear } = construir(json, (t, n) => cache.get(`${t}|${normalizar(n)}`) ?? delMundo(t, n));
  const creados = await crearEnMundo(nuevos);
  if (creados.length) sinMapear.creados = creados.map(i => `${i.name} (${TIPO_ES[i.type] ?? i.type})`);
  const id = json.id, previo = id != null ? game.actors.find(a => a.getFlag("marca-del-este", "importacion")?.id === id) : null;
  let doc;
  if (previo) { await previo.deleteEmbeddedDocuments("Item", previo.items.map(i => i.id)); await previo.update({ name: actor.name, system: actor.system, flags: actor.flags }); doc = previo; }
  else doc = await Actor.create(actor);
  await doc.createEmbeddedDocuments("Item", items);
  if (!silencioso) ui.notifications.info(game.i18n.format(previo ? "MARCA.Import.Updated" : "MARCA.Import.Created", { name: doc.name }));
  return { actor: doc, avisos, sinMapear };
}
const ETIQUETAS = { clase: "Clases", especie: "Especies", objetos: "Objetos sin entrada en el Compendio (se han creado como objetos nuevos)", conjuros: "Conjuros sin entrada en el Compendio (se han creado como objetos nuevos)", creados: "Items nuevos creados en el mundo (carpeta «Importados»)", maestrias: "Maestrías sin tabla", habilidades: "Habilidades especiales sin rasgo equivalente", campos: "Datos del JSON no trasladados" };
const esc = t => String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;");
/** Informe de lo que no se ha podido mapear: [{nombre, sinMapear}] → HTML (vacío si todo se ha enlazado). */
export function informeSinMapear(resultados) {
  const partes = resultados.filter(r => Object.values(r.sinMapear ?? {}).some(l => l.length)).map(r => `<section class="sin-mapear"><h3>${esc(r.nombre)}</h3>${Object.entries(r.sinMapear).filter(([, l]) => l.length).map(([k, l]) => `<p><strong>${ETIQUETAS[k] ?? k}</strong></p><ul>${l.map(x => `<li>${esc(x)}</li>`).join("")}</ul>`).join("")}</section>`);
  return partes.join("");
}
/** Diálogo: elegir uno o varios ficheros .json del generador. */
export async function importarDialogo() {
  const r = await foundry.applications.api.DialogV2.prompt({ window: { title: L("MARCA.Import.Title") }, rejectClose: false,
    content: `<p>${L("MARCA.Import.Hint")}</p><p><a href="https://rpgutilities.com/" target="_blank" rel="noopener">rpgutilities.com</a></p><div class="form-group"><input type="file" name="files" accept=".json,application/json" multiple></div>`,
    ok: { label: L("MARCA.Import.Go"), callback: (ev, btn) => [...btn.form.elements.files.files] } });
  if (!r?.length) return;
  const out = [];
  for (const f of r) { try { out.push(await importar(JSON.parse(await f.text()))); } catch (e) { console.error(e); ui.notifications.error(`${f.name}: ${e.message}`); } }
  const cuerpo = informeSinMapear(out.filter(Boolean).map(r => ({ nombre: r.actor.name, sinMapear: r.sinMapear })));
  if (cuerpo) {
    console.warn("Marca del Este | Importación: elementos sin mapear", out.filter(Boolean).map(r => [r.actor.name, r.sinMapear]));
    await foundry.applications.api.DialogV2.prompt({ window: { title: L("MARCA.Import.UnmappedTitle") }, rejectClose: false, classes: ["marca-import-report"], position: { width: 520 },
      content: `<p>${L("MARCA.Import.UnmappedHint")}</p><div class="import-report" style="max-height:60vh;overflow:auto">${cuerpo}</div>`, ok: { label: L("MARCA.Import.Close") } });
  }
  return out;
}

registraDatos({ ALIAS_HABILIDADES, ETIQUETAS });
