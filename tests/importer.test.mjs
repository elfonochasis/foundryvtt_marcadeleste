import "./i18n-simulado.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { install, makeActor, useVariant, settings } from "./harness.mjs";
install();
const { osr, d20 } = await import("../module/rules.mjs");
globalThis.__mg = await import("../module/magic.mjs");
globalThis.__ma = await import("../module/mastery.mjs");
const { construir, limpiar, normalizar, informeSinMapear } = await import("../module/importer.mjs");

/* Buscador con los compendios reales del repositorio (src/packs) */
const TIPOS = { class: ["clases"], species: ["especies"], weapon: ["armas"], armor: ["armaduras"], equipment: ["equipo", "objetos-magicos"], consumable: ["equipo", "objetos-magicos"], spell: ["conjuros"] };
const cache = {};
function indice(juego) {
  if (cache[juego]) return cache[juego];
  const m = new Map();
  for (const dir of fs.readdirSync("src/packs").filter(d => d.startsWith(`${juego}-`)).sort((a, b) => /suplemento/.test(a) - /suplemento/.test(b)))
    for (const f of fs.readdirSync(path.join("src/packs", dir))) {
      const d = JSON.parse(fs.readFileSync(path.join("src/packs", dir, f), "utf8")); const k = `${d.type}|${normalizar(d.name)}`; if (!m.has(k)) m.set(k, d);
    }
  return (cache[juego] = m);
}
const buscador = juego => (t, n) => indice(juego).get(`${t}|${normalizar(n)}`) ?? null;
const cargar = f => JSON.parse(fs.readFileSync(`tests/fixtures/json/${f}`, "utf8"));
const FIX = fs.readdirSync("tests/fixtures/json");
const juegoDe = j => (j.juego === "alme" ? "aventuras" : "cronicas");

test("limpiar y normalizar: entidades HTML, espacios y paréntesis", () => {
  assert.equal(limpiar("  Se&ntilde;or &amp; co "), "Señor & co"); assert.equal(normalizar("Luz (Mago, Elfo) "), "luz"); assert.equal(normalizar("Místico (monje)"), "mistico");
});

for (const f of FIX) {
  test(`importar ${f}: datos básicos coherentes con el generador`, () => {
    const j = cargar(f), { actor, items, avisos } = construir(j, buscador(juegoDe(j))), est = j.estadisticas;
    assert.equal(actor.type, "character"); assert.equal(actor.system.details.level, j.nivel);
    for (const k of ["fue", "des", "con", "int", "sab", "car"]) assert.equal(actor.system.abilities[k].value, j.caracteristicas[k], k);
    assert.equal(actor.system.hp.max, est.pg); if (!/inventor/.test(f)) assert.ok(items.some(i => i.type === "class"), `clase (${avisos.join("; ")})`);   // «Inventor» (suplemento) aún no está en los compendios
    assert.equal(items.filter(i => i.type === "spell").length, j.conjuros.length);
    assert.ok(items.every(i => i.name && i.type && i.system), "objetos completos");
    assert.ok(items.every(i => !("_id" in i)));
    if (j.juego === "clme") assert.ok(items.some(i => i.type === "species"), "especie");
  });
}

test("Aventuras: CA, características y arma calculadas coinciden con las del generador", () => {
  useVariant("aventuras");
  const { applyAbilityMods } = globalThis.__mg;
  let comprobadas = 0;
  for (const f of FIX.filter(f => cargar(f).juego === "alme")) {
    const j = cargar(f), est = j.estadisticas; if (!est.ca?.total) continue;
    if (f === "aventurero-73.json") continue;   // Místico: CA base propia de la clase (se calcula con el rasgo de clase, no con el equipo)
    const { actor, items } = construir(j, buscador("aventuras"));
    const ab = Object.fromEntries(Object.entries(actor.system.abilities).map(([k, v]) => [k, v.value]));
    const { actor: a, sys } = makeActor({ abilities: ab, level: j.nivel });
    // El generador no aplica «Defensiva» (−2 CA, Compendio) a la CA: se desequipa esa arma para comparar el resto
    a.items = items.filter(i => ["armor", "equipment", "weapon"].includes(i.type)).map(i => (i.system.magic ? { ...i, system: { ...i.system, equipped: false } } : i)); sys.class1 = null;
    applyAbilityMods(a, sys.abilities); osr.prepare(sys, a);
    // el generador da la CA en su escala: descendente, o ascendente (10 + bonificadores) si la regla «CA positiva» está activa
    const nuestra = j.reglas?.caPositiva ? 19 - sys.ac.value : sys.ac.value;
    // Diferencia conocida: el generador da CA 6 a la armadura de escamas y el manual básico (Caja roja) 5 [14]
    assert.equal(nuestra - (f === "aventurero-208.json" ? 1 : 0), est.ca.total, `${f}: CA ${JSON.stringify(a.items.filter(i => i.system.equipped && i.type !== "weapon").map(i => [i.name, i.system.acBonus]))}`);
    for (const k of Object.keys(ab)) assert.equal(sys.abilities[k].value, est.caract[k].puntuacion, `${f}: ${k}`);
    comprobadas++;
  }
  assert.ok(comprobadas >= 11, `${comprobadas}`);
});
test("Aventuras: maestrías y habilidades extendidas de las muestras", () => {
  const j = cargar("aventurero-203.json"), { actor } = construir(j, buscador("aventuras"));
  assert.equal(actor.system.extSkills.length, Object.keys(j.habilidadesExtendidas).length);
  assert.equal(actor.system.extSkills.reduce((t, s) => t + s.points, 0), j.estadisticas.habilidades_extendidas.puntos.gastados ?? actor.system.extSkills.reduce((t, s) => t + s.points, 0));
  assert.deepEqual(actor.system.masteries, [{ weapon: "Bastón", level: 2 }, { weapon: "Daga, Daga de plata, Kris", level: 1 }]);   // la Honda no tiene tabla en el Compendio
  const { masteryOptions } = globalThis.__ma;
  for (const [f, esperado] of [["aventurero-203.json", 6], ["aventurero-206.json", 5], ["aventurero-207.json", 4], ["aventurero-208.json", 5]]) {
    const x = cargar(f); assert.equal(masteryOptions(x.nivel, /^guerrero/i.test(x.clase.nombre)), esperado, f); assert.equal(x.estadisticas.maestrias.puntos.totales, esperado);
  }
});
test("equipo mágico: bonificador, propiedades y objetos de característica", () => {
  const j = cargar("aventurero-73.json"), { items } = construir(j, buscador("aventuras"));
  const g = items.find(i => /Guanteletes de fuerza/i.test(i.name)); assert.deepEqual(g.system.abilityMods, [{ ability: "fue", mode: "add", value: 2 }]); assert.equal(g.system.equipped, true);
  const w = construir(cargar("aventurero-206.json"), buscador("aventuras")).items.filter(i => i.type === "weapon" && i.system.bonus);
  assert.ok(w.length > 0 && w.every(x => x.system.bonus >= 1));
  assert.ok(construir(cargar("aventurero-206.json"), buscador("aventuras")).items.some(i => i.type === "weapon" && i.system.magic));
});
test("idempotencia: los ids de los objetos no se arrastran y el id del JSON queda en una marca", () => {
  const j = cargar("aventurero-73.json"), { actor } = construir(j, buscador("aventuras"));
  assert.equal(actor.flags["marca-del-este"].importacion.id, j.id);
});

test("Crónicas: CA y BA calculadas coinciden con las del generador", () => {
  useVariant("cronicas");
  let n = 0;
  for (const f of FIX.filter(f => cargar(f).juego === "clme")) {
    const j = cargar(f), est = j.estadisticas, { actor, items } = construir(j, buscador("cronicas"));
    const ab = Object.fromEntries(Object.entries(actor.system.abilities).map(([k, v]) => [k, v.value]));
    const { actor: a, sys } = makeActor({ abilities: ab, level: j.nivel, extra: { primary: Object.keys(j.primarias).filter(k => j.primarias[k]) } });
    a.items = items.map(i => ({ ...i, system: { ve: 0, weight: 0, quantity: 1, maxDex: 99, checkPenalty: 0, slot: "body", ...i.system } })); sys.class1 = items.find(i => i.type === "class"); sys.class2 = null; sys.speciesItem = items.find(i => i.type === "species");
    d20.prepare(sys, a);
    // Diferencia conocida: el Semiorco del manual da +1 a la CA sin armadura y el generador no lo suma
    assert.equal(sys.ac.value - (f === "clme-mago.json" ? 1 : 0), est.ca.total, `${f}: CA`); assert.equal(sys.ba, est.ba_propio, `${f}: BA`);
    n++;
  }
  assert.ok(n > 0);
});

/* Batería: un personaje por clase/especie de ambos juegos (tests/fixtures/bateria) */
const BAT = fs.readdirSync("tests/fixtures/bateria").filter(f => f.endsWith(".json"));
const bat = f => JSON.parse(fs.readFileSync(`tests/fixtures/bateria/${f}`, "utf8"));
test("batería: todos los personajes se importan y conservan datos básicos", () => {
  assert.ok(BAT.length >= 49);
  for (const f of BAT) {
    const j = bat(f), r = construir(j, buscador(juegoDe(j)));
    assert.equal(r.actor.system.details.level, j.nivel, f); assert.equal(r.actor.system.hp.max, j.estadisticas.pg, f);
    for (const k of ["fue", "des", "con", "int", "sab", "car"]) assert.equal(r.actor.system.abilities[k].value, j.caracteristicas[k], `${f} ${k}`);
    assert.equal(r.items.filter(i => i.type === "spell").length, j.conjuros.length, f);
    assert.ok(r.items.every(i => i.name && i.type && i.system && !("_id" in i)), f);
    assert.ok(r.sinMapear && Object.keys(r.sinMapear).length === 7, f);
  }
});
test("batería: la clase de cada personaje se encuentra", () => {
  const sinClase = BAT.filter(f => { const j = bat(f); return !construir(j, buscador(juegoDe(j))).items.some(i => i.type === "class"); });
  assert.deepEqual(sinClase, []);
});
test("batería: lo no mapeado se informa por categorías", () => {
  const j = bat("alme-kenku.json"), r = construir(j, buscador("aventuras"));
  assert.deepEqual(r.sinMapear.clase, []); assert.deepEqual(r.sinMapear.habilidades, []);
  r.sinMapear.clase.push("Inexistente");
  const d = construir(bat("alme-druida.json"), buscador("aventuras")).sinMapear; assert.ok(d.conjuros.includes("Resistencia al frío / calor"));
  const g = construir(bat("alme-elfo-oscuro.json"), buscador("aventuras")).sinMapear; assert.deepEqual(g.habilidades, []);
  const html = informeSinMapear([{ nombre: "Kenku", sinMapear: r.sinMapear }, { nombre: "Nada", sinMapear: { clase: [], objetos: [] } }]);
  assert.match(html, /Inexistente/); assert.doesNotMatch(html, /Nada/);
  assert.equal(informeSinMapear([{ nombre: "x", sinMapear: {} }]), "");
});
test("batería: equipo sin compendio (gemas, tesoros) se crea desde el JSON y se lista", () => {
  const todos = new Set();
  for (const f of BAT) { const j = bat(f); for (const o of construir(j, buscador(juegoDe(j))).sinMapear.objetos) todos.add(o); }
  assert.ok(todos.has("Perla blanca (equipo)")); assert.ok(todos.has("Virotes (20) (arma)"));
});
test("batería: CA (y BA en Crónicas) calculadas coinciden con las del generador, con la CA por nivel del Místico", () => {
  const dif = [];
  for (const f of BAT) {
    const j = bat(f), al = j.juego === "alme", est = j.estadisticas, { actor, items } = construir(j, buscador(juegoDe(j)));
    useVariant(al ? "aventuras" : "cronicas");
    const esp = items.find(i => i.type === "species");   // en Crónicas la especie modifica la puntuación (data-models)
    const ab = Object.fromEntries(Object.entries(actor.system.abilities).map(([k, v]) => [k, v.value + (!al && esp ? esp.system.abilityMods[k] ?? 0 : 0)]));
    if (!al) for (const k of Object.keys(ab)) assert.equal(ab[k], est.caract[k].puntuacion, `${f} ${k}: puntuación con especie`);
    const { actor: a, sys } = makeActor({ abilities: ab, level: j.nivel, extra: al ? {} : { primary: Object.keys(j.primarias).filter(k => j.primarias[k]) } });
    const clase = items.find(i => i.type === "class");
    if (al) {
      a.items = items.filter(i => ["armor", "equipment", "weapon"].includes(i.type)).map(i => (i.system.magic ? { ...i, system: { ...i.system, equipped: false } } : i));
      sys.class1 = /M[ií]stico \(monje\)/.test(clase?.name) ? clase : null; globalThis.__mg.applyAbilityMods(a, sys.abilities); osr.prepare(sys, a);
      if (sys.ac.value !== est.ca.total) dif.push(`${f}: CA ${sys.ac.value} / ${est.ca.total}`);
    } else {
      a.items = items.map(i => ({ ...i, system: { ve: 0, weight: 0, quantity: 1, maxDex: 99, checkPenalty: 0, slot: "body", ...i.system } })); sys.class1 = clase; d20.prepare(sys, a);
      if (sys.ac.value !== est.ca.total) dif.push(`${f}: CA ${sys.ac.value} / ${est.ca.total}`); if (sys.ba !== est.ba_propio) dif.push(`${f}: BA ${sys.ba} / ${est.ba_propio}`);
    }
  }
  // Única diferencia conocida: el generador da CA 6 a la armadura de escamas y el manual básico 5
  assert.deepEqual(dif, ["alme-barbaro-de-xorandor.json: CA 3 / 4", "alme-barbaro.json: CA 3 / 4"]);
});

test("batería: las habilidades especiales se enlazan con rasgos (alias, elfo oscuro de Xorandor) o se crean desde el JSON", () => {
  const sin = {}, nombres = {};
  for (const f of BAT) { const j = bat(f), r = construir(j, buscador(juegoDe(j))); if (r.sinMapear.habilidades.length) sin[f] = r.sinMapear.habilidades; nombres[f] = r.items.filter(i => i.type === "feature").map(i => i.name); }
  assert.deepEqual(sin, { "alme-explorador-de-xorandor.json": ["+1 por nivel al ataque contra razas de superficie (creada desde el JSON)"] });
  assert.ok(nombres["alme-guerrero-de-xorandor.json"].includes("Infravisión mejorada (Elfo oscuro de Xorandor)"));
  assert.ok(nombres["alme-mago-de-xorandor.json"].includes("Estilo de magia xorandyr (Elfo oscuro de Xorandor)"));
  assert.ok(!nombres["alme-guerrero.json"].length);   // la clase base no añade rasgos sueltos
});
test("lo que no existe en el Compendio se devuelve como «nuevos» y se crea una sola vez en el mundo (carpeta Importados)", async () => {
  const j = bat("alme-druida.json"), r = construir(j, buscador("aventuras"));
  assert.ok(r.nuevos.length > 0 && r.nuevos.every(n => r.items.includes(n)), "nuevos son objetos del personaje");
  assert.ok(r.nuevos.some(n => n.type === "spell" && n.name === "Resistencia al frío / calor"));
  assert.ok(!r.nuevos.some(n => n.type === "class"));
  const { crearEnMundo } = await import("../module/importer.mjs");
  const mundo = [], carpetas = [], previo = { game: globalThis.game, Folder: globalThis.Folder, Item: globalThis.Item };
  globalThis.game = { ...(previo.game ?? {}), items: mundo, folders: carpetas, i18n: { localize: k => (k.startsWith("marca-del-este.") ? previo.game.i18n.localize(k) : k), format: k => k, has: k => k.startsWith("marca-del-este.") && previo.game.i18n.has(k) } };
  globalThis.Folder = { create: async d => { const f = { id: "f1", ...d }; carpetas.push(f); return f; } };
  globalThis.Item = { createDocuments: async ds => { for (const d of ds) mundo.push({ ...d, type: d.type, name: d.name }); return ds; } };
  try {
    const a = await crearEnMundo([...r.nuevos, ...r.nuevos]);
    assert.equal(a.length, new Set(r.nuevos.map(n => `${n.type}|${n.name}`)).size); assert.ok(a.every(d => d.folder === "f1" && !("_id" in d)));
    assert.equal((await crearEnMundo(r.nuevos)).length, 0, "no duplica los ya existentes"); assert.equal(carpetas.length, 1);
  } finally { Object.assign(globalThis, previo); if (!previo.game) delete globalThis.game; }
});
