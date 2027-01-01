import "./i18n-simulado.mjs";
/* Integridad de los compendios generados (requiere src/packs; se regenera con tools/generate_packs.py) */
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
const ROOT = path.resolve(import.meta.dirname, "..");
const SRC = path.join(ROOT, "src", "packs");
const has = fs.existsSync(SRC);
const load = pack => fs.readdirSync(path.join(SRC, pack)).map(f => JSON.parse(fs.readFileSync(path.join(SRC, pack, f), "utf8")));
const allPacks = has ? fs.readdirSync(SRC) : [];
const packs = allPacks.filter(p => !p.endsWith("-tablas") && !p.endsWith("-escenas") && !p.endsWith("-diarios") && !p.endsWith("-lore") && !p.endsWith("-macros"));
const exists = img => fs.existsSync(path.join(ROOT, img.replace(/^systems\/marca-del-este\//, "")));
const FORMULA = /^[\d\s@\w.()+\-*,]+$/;

test("todos los compendios tienen documentos válidos", { skip: !has }, () => {
  for (const pack of packs) {
    const docs = load(pack), ids = new Set(), game = pack.split("-")[0];
    assert.ok(docs.length > 0, pack);
    for (const d of docs) {
      assert.ok(d._id && d.name, `${pack}: documento sin id o nombre`);
      assert.ok(!ids.has(d._id), `${pack}: id duplicado ${d.name}`); ids.add(d._id);
      assert.equal(d.system.ruleset, game, `${pack}/${d.name}: ruleset incorrecto`);
      if (d.img.startsWith("systems/marca-del-este/")) assert.ok(exists(d.img), `${pack}/${d.name}: falta el icono ${d.img}`);
    }
  }
});
test("conjuros: nivel, tradición, datos y fórmulas", { skip: !has }, () => {
  for (const pack of packs.filter(p => p.endsWith("conjuros"))) {
    const seen = new Set();
    for (const d of load(pack)) {
      const s = d.system, key = `${d.name}|${s.level}|${s.type}`;
      assert.ok(!seen.has(key), `${pack}: duplicado ${key}`); seen.add(key);
      assert.ok(Number.isInteger(s.level) && s.level >= 0 && s.level <= 9, `${d.name}: nivel ${s.level}`);
      assert.ok(["arcane", "divine", "psi"].includes(s.type), d.name);
      assert.ok(s.classes, `${d.name}: sin clases`);
      assert.ok(s.description.length > 30, `${d.name}: sin descripción`);
      if (s.formula) assert.match(s.formula, FORMULA, `${d.name}: fórmula rara ${s.formula}`);
      if (pack.startsWith("aventuras")) assert.ok(s.level >= 1, `${d.name}: Aventuras no tiene trucos`);
      if (pack.startsWith("estelar")) assert.ok(s.type === "psi" ? s.level === 0 : s.level >= 1 && s.level <= 4, `${d.name}: nivel ${s.level}`);
    }
  }
});
test("conjuros: cada lista tiene ficha completa (alcance y duración)", { skip: !has }, () => {
  for (const pack of packs.filter(p => p.endsWith("conjuros"))) {
    const docs = load(pack), bad = docs.filter(d => !d.system.range && !d.system.duration);
    assert.ok(bad.length / docs.length < 0.02, `${pack}: ${bad.length} sin alcance ni duración (${bad.slice(0, 5).map(d => d.name)})`);
  }
});
test("clases: 20 filas de progresión, dado de golpe y tablas", { skip: !has }, () => {
  for (const pack of packs.filter(p => p.endsWith("clases"))) for (const d of load(pack)) {
    const pr = d.system.progression;
    assert.equal(pr.length, pack.startsWith("estelar") ? d.system.maxLevel : 20, d.name);
    pr.forEach((r, i) => assert.equal(r.level, i + 1, d.name));
    assert.ok(d.system.hitDie >= 4 && d.system.hitDie <= 12, `${d.name}: dado ${d.system.hitDie}`);
    if (pack.startsWith("aventuras")) for (const r of pr.filter(r => r.saves.length)) assert.equal(r.saves.length, 5, d.name);
  }
});
test("bestiarios: monstruos jugables y coherentes", { skip: !has }, () => {
  for (const pack of packs.filter(p => p.endsWith("bestiario"))) {
    const docs = load(pack), osr = pack.startsWith("aventuras");
    const est = pack.startsWith("estelar");
    const sup = pack.includes("suplemento");
    assert.ok(docs.length >= (sup ? 30 : osr ? 120 : est ? 100 : 110), `${pack}: ${docs.length}`);
    for (const d of docs) {
      const s = d.system;
      assert.equal(d.type, "npc"); assert.ok(s.hd.count > 0 || s.hp.max <= 3, `${d.name}: DG ${s.hd.count}`); assert.ok(s.hd.faces > 0, d.name);
      assert.ok(s.hp.max > 0 && s.hp.value === s.hp.max, d.name);
      assert.ok(d.items.length >= 1, `${d.name}: sin ataques`);
      for (const it of d.items) { assert.equal(it.type, "weapon"); assert.match(it.system.damage.replace(/\s/g, ""), /^(\d+d\d+([+-]\d+)?|\d+)(\+\d+d\d+([+-]\d+)?)?$/, `${d.name}/${it.name}: daño ${it.system.damage}`); }
      if (osr) { assert.equal(Object.keys(s.saves).length, 5, d.name); assert.ok(s.xp > 0, d.name); assert.ok(s.ac.value <= 10 && s.ac.value >= (sup ? -10 : -2), `${d.name}: CA ${s.ac.value}`); }
      else if (est) { assert.equal(Object.keys(s.saves).length, 5, d.name); assert.ok(s.xp > 0 || /Goblin|Elfo Oscuro|Dragón/.test(d.name) || s.xp === 0, d.name); assert.ok(s.ac.value >= 10 && s.ac.value <= 25, `${d.name}: CA ${s.ac.value}`); }
      else { assert.ok(["F", "M", "FM", "N"].includes(s.saveCat), d.name); assert.ok(s.ac.value >= 3, `${d.name}: CA ${s.ac.value}`); }
    }
  }
});
test("bestiarios: datos del manual (muestras)", { skip: !has }, () => {
  const get = (pack, n) => { const d = load(pack).find(x => x.name === n); assert.ok(d, `${pack}: falta ${n}`); return d.system; };
  const A = "aventuras-bestiario", C = "cronicas-bestiario";
  let s = get(A, "Aboleth"); assert.equal(s.xp, 600); assert.equal(s.hp.max, 39); assert.equal(s.ac.value, 5); assert.equal(s.ba, 10); assert.equal(s.morale, 7);
  s = get(A, "Troll"); assert.equal(s.xp, 650); assert.equal(s.hd.count, 6); assert.equal(s.hd.bonus, 3);
  s = get(A, "Dragón rojo"); assert.equal(s.hd.count, 10); assert.equal(s.ac.value, -1); assert.equal(s.xp, 2300);
  s = get(A, "Gigante de las tormentas"); assert.equal(s.xp, 3250); assert.equal(s.hd.count, 15);
  s = get(A, "Elemental de fuego (16 DG)"); assert.equal(s.xp, 2300); assert.equal(s.ac.value, -2);
  s = get(A, "Gólem de bronce"); assert.equal(s.xp, 4300); assert.equal(s.hp.max, 90);
  assert.equal(get(A, "Kobold").hp.max, 3); assert.equal(get(A, "Hidra de 12 cabezas").xp, 1100);
  for (const n of ["Remorhaz", "Dragón Azul", "Trol"]) assert.ok(!load(A).some(d => d.name === n), `${n} no está en la Caja Roja`);
  s = get(C, "Aboleth"); assert.equal(s.xp, 1600); assert.equal(s.hd.count, 9); assert.equal(s.ac.value, 16);
  s = get(C, "Trol"); assert.equal(s.xp, 800);
  s = get(C, "Dragón rojo"); assert.equal(s.hd.count, 22); assert.equal(s.ac.value, 24); assert.equal(s.xp, 20500);
  s = get(C, "Gólem de hierro"); assert.equal(s.xp, 4800); assert.equal(s.hd.count, 14); assert.equal(get(C, "Hidra de 7 cabezas").xp, 315);
  assert.equal(get(C, "Moho amarillo").hp.max, 1); assert.equal(get(C, "Elemental de agua (16 DG)").xp, 7700);
  assert.ok(load(C).some(d => d.name === "Remorhaz") && load(C).some(d => d.name === "Behir"));
});
test("especies de Crónicas", { skip: !has }, () => { assert.equal(load("cronicas-especies").length, 8); });
test("system.json declara todos los compendios existentes", () => {
  const sj = JSON.parse(fs.readFileSync(path.join(ROOT, "system.json"), "utf8"));
  const names = new Set(sj.packs.map(p => p.name));
  for (const p of packs) assert.ok(names.has(p), `system.json no declara ${p}`);
  for (const p of sj.packs) assert.ok(fs.existsSync(path.join(ROOT, p.path)), `falta la carpeta ${p.path}`);
});
test("hoja y plantillas referencian iconos gi existentes", () => {
  const css = fs.readFileSync(path.join(ROOT, "styles/gi.css"), "utf8");
  const used = new Set();
  for (const f of fs.readdirSync(path.join(ROOT, "templates/actor"))) for (const m of fs.readFileSync(path.join(ROOT, "templates/actor", f), "utf8").matchAll(/gi gi-([a-z0-9-]+)/g)) used.add(m[1]);
  for (const k of used) assert.ok(css.includes(`.gi-${k} `), `falta .gi-${k} en gi.css`);
});
test("equipo: valores clave idénticos a las tablas de los PDF", { skip: !has }, () => {
  const by = (pack, name) => load(pack).find(d => d.name === name)?.system;
  assert.equal(by("aventuras-armaduras", "Cota de mallas").cost, 150);
  assert.equal(by("aventuras-armaduras", "Cota de mallas").acBonus, 4);      // CA 5 [14]
  assert.equal(by("aventuras-armaduras", "Armadura de placas").acBonus, 6);  // CA 3 [16]
  assert.equal(by("aventuras-armas", "Espada bastarda").damage, "2d4");
  assert.equal(by("aventuras-armas", "Arco largo").range, "25 / 45 / 70");
  assert.equal(by("cronicas-armaduras", "Armadura completa").acBonus, 8);
  assert.equal(by("cronicas-armaduras", "Escudo pavés").acBonus, 6);
  assert.equal(by("cronicas-armas", "Gran hacha").damage, "1d12");
  assert.equal(by("cronicas-armas", "Daga").ve, 1);
  assert.equal(by("cronicas-armas", "Lanza de caballería").ve, 7);
  assert.equal(by("cronicas-equipo", "Mochila (vacía)").ve, 2);
  assert.ok(Math.abs(by("aventuras-equipo", "Ración de comida").cost - 0.4) < 1e-9);   // 4 mp
  for (const d of load("cronicas-armas")) assert.equal(d.system.crit, "", `${d.name}: el PDF no define crítico por arma`);
  for (const d of load("cronicas-armaduras")) assert.equal(d.system.maxDex, 99, `${d.name}: el PDF no define DES máxima`);
});
test("clases de Aventuras: tablas del PDF (PX, BA, TS, conjuros)", { skip: !has }, () => {
  const cls = n => load("aventuras-clases").find(d => d.name === n).system;
  assert.equal(cls("Mago").progression[17].xp, 1650000);                       // nivel 18 (faltaba en la tabla interpolada)
  assert.equal(cls("Mago").progression[17].ba, 6);
  assert.deepEqual(cls("Mago").progression[18].saves, [6, 4, 5, 7, 4]);          // 19+
  assert.equal(cls("Druida").progression[12].xp, 750001);                         // nivel 13 impreso así
  assert.equal(cls("Gnomo").maxLevel, 10);
  assert.deepEqual(cls("Elfo").requirements.int, 12); assert.deepEqual(cls("Elfo").requirements.des, 13);
  assert.deepEqual(cls("Explorador").requirements, { fue: 12, des: 9, con: 0, int: 0, sab: 12, car: 0 });
  assert.equal(cls("Paladín").progression[8].slots[0], 1);                         // conjuros de clérigo desde el nivel 9
  assert.equal(cls("Paladín").progression[7].slots.length, 0);
  assert.equal(cls("Asesino").maxLevel, 15); assert.equal(cls("Asesino").hpFixed, 0);
  assert.equal(cls("Halfling").progression[0].saves[0], 8);
});
test("especies de Crónicas: rasgos completos y bonos de salvación", { skip: !has }, () => {
  const sp = load("cronicas-especies"), get = n => sp.find(d => d.name === n).system;
  assert.equal(sp.length, 8);
  assert.ok(get("Enano").situational.some(s => s.value === 3 && s.applies === "save"));
  assert.ok(get("Elfo").situational.some(s => s.value === 10 && s.applies === "save"));
  assert.equal(get("Semiorco").acNoArmor, 1);
  for (const d of sp) assert.ok(d.system.features.length >= 1 && d.system.description.includes("Esperanza de vida"), d.name);
});

/* ---- tablas aleatorias ---- */
const rollMax = f => { const m = f.match(/^(\d+)d(\d+)(\*(\d+))?$/); const n = +m[1], d = +m[2], k = m[4] ? +m[4] : 1; return [n * k, n * d * k]; };
test("RollTables: rangos contiguos, pesos y fórmulas coherentes", { skip: !has }, () => {
  for (const pack of allPacks.filter(p => p.endsWith("-tablas"))) {
    const docs = load(pack); assert.ok(docs.length >= (pack.startsWith("estelar") ? 6 : pack.includes("suplemento") ? 10 : 20), `${pack}: pocas tablas (${docs.length})`);
    for (const t of docs) {
      const [min, max] = rollMax(t.formula), rs = [...t.results].sort((a, b) => a.range[0] - b.range[0]);
      assert.equal(rs[0].range[0], min, `${pack}/${t.name}: empieza en ${rs[0].range[0]}, la fórmula ${t.formula} empieza en ${min}`);
      assert.equal(rs.at(-1).range[1], max, `${pack}/${t.name}: acaba en ${rs.at(-1).range[1]}, la fórmula llega a ${max}`);
      rs.forEach((r, i) => {
        assert.equal(r.weight, r.range[1] - r.range[0] + 1, `${t.name}: peso`);
        if (i) assert.equal(r.range[0], rs[i - 1].range[1] + 1, `${t.name}: hueco o solape en ${r.range}`);
        assert.ok(r.name, `${t.name}: resultado vacío`);
      });
    }
  }
});
test("RollTables: los enlaces apuntan a objetos del mismo juego y que existen", { skip: !has }, () => {
  for (const game of ["aventuras", "cronicas"]) {
    const items = new Set(load(`${game}-objetos-magicos`).map(d => d._id)), docs = load(`${game}-tablas`);
    let linked = 0;
    for (const t of docs) for (const r of t.results) if (r.type === "document") {
      linked++; const m = r.documentUuid.match(/^Compendium\.marca-del-este\.([a-z-]+)\.Item\.(\w+)$/);
      assert.ok(m && m[1] === `${game}-objetos-magicos` && items.has(m[2]), `${t.name}: enlace roto ${r.documentUuid}`);
    }
    assert.ok(linked >= 50, `${game}: pocas entradas enlazadas (${linked})`);
  }
});
test("Estelar: tablas de mutaciones y deformaciones enlazan con los rasgos; vehículos en transporte", { skip: !has }, () => {
  const feats = new Set(load("estelar-rasgos").map(d => d._id)), tabs = Object.fromEntries(load("estelar-tablas").map(t => [t.name, t]));
  for (const n of ["Mutaciones", "Deformaciones"]) for (const r of tabs[n].results) {
    const m = r.documentUuid.match(/^Compendium\.marca-del-este\.estelar-rasgos\.Item\.(\w+)$/); assert.ok(m && feats.has(m[1]), `${n}: enlace roto ${r.name}`);
  }
  assert.equal(tabs["Reacción de los enemigos"].formula, "2d6");
  const v = load("estelar-transporte").map(d => d.name); for (const n of ["Moto Espacial", "Destructor", "Cañón Láser"]) assert.ok(v.includes(n), n);
});
test("RollTables: contenido del manual (reacción, viento, perderse, dinero inicial)", { skip: !has }, () => {
  for (const game of ["aventuras", "cronicas"]) {
    const get = n => load(`${game}-tablas`).find(t => t.name === n);
    assert.equal(get("Reacción de los monstruos").formula, "2d6");
    assert.equal(get("Condiciones del viento en el mar").results.length, 9);
    assert.deepEqual(get("Perder la dirección: Desierto (50%)").results[0].range, [1, 50]);
    assert.deepEqual(get("Perder la dirección: Llanura (15%)").results[0].range, [1, 15]);
  }
  const d = load("cronicas-tablas").find(t => t.name === "Dinero inicial: Caballero, Paladín");
  assert.equal(d.formula, "6d4*10"); assert.deepEqual(d.results[0].range, [60, 240]);
  assert.ok(!load("aventuras-tablas").some(t => t.name.startsWith("Dinero inicial")), "Aventuras no usa dinero inicial aleatorio");
});
test("objetos mágicos: valores del manual", { skip: !has }, () => {
  for (const game of ["aventuras", "cronicas"]) {
    const m = new Map(load(`${game}-objetos-magicos`).map(d => [d.name, d]));
    assert.ok(m.size >= 75, `${game}: ${m.size}`);
    assert.equal(m.get("Anillo de Resistencia a los Elementos").system.cost, 44000);
    assert.equal(m.get("Bastón de Poder").system.cost, 211000);
    assert.equal(m.get("Arma +3").system.cost, 20000); assert.equal(m.get("Arma +3").system.bonus, 3);
    assert.equal(m.get("Brazales +8").system.acBonus, 8);
    assert.equal(m.get("Pergamino de Conjuro de Nivel 9").system.cost, 9000);
    assert.equal(m.get("Poción de Sanar").system.cost, 10000);
  }
});
test("Crónicas: armaduras prohibidas por clase según el manual", { skip: !has }, () => {
  const m = new Map(load("cronicas-armaduras").map(d => [d.name, d.system.forbidden.split(",").map(x => x.trim())]));
  assert.ok(!m.get("Armadura de cuero acolchado").includes("Asesino") && !m.get("Armadura de cuero tachonado").includes("Druida"));
  assert.ok(m.get("Armadura completa").includes("Bardo") && m.get("Armadura completa").includes("Explorador") && !m.get("Armadura completa").includes("Guerrero"));
  assert.ok(!m.get("Peto de coraza").includes("Bardo") && !m.get("Peto de coraza").includes("Explorador") && m.get("Peto de coraza").includes("Ladrón"));
  assert.ok(!m.get("Cota de mallas").includes("Explorador") && m.get("Cota de mallas").includes("Bardo"));
  assert.ok(m.get("Escudo pavés").includes("Mago") && m.get("Escudo pavés").includes("Místico") && !m.get("Escudo pavés").includes("Ladrón"));
  for (const [n, f] of m) { assert.ok(!f.includes("Guerrero") && !f.includes("Bárbaro") && !f.includes("Caballero") && !f.includes("Paladín") && !f.includes("Clérigo"), n); }
});

test("rasgos: cada clase tiene sus habilidades y las especies de Crónicas sus rasgos", { skip: !has }, () => {
  for (const game of ["aventuras", "cronicas"]) {
    const feats = load(`${game}-rasgos`), names = feats.map(d => d.name);
    assert.equal(new Set(names).size, names.length, `${game}: rasgos con nombre repetido`);
    for (const d of feats) { assert.equal(d.type, "feature"); assert.ok(d.system.source && d.system.description.length > 20, d.name); assert.ok(d.system.ruleset === game); }
    for (const c of load(`${game}-clases`)) assert.ok(feats.some(f => f.system.source === `Clase: ${c.name}`), `${game}: ${c.name} sin habilidades`);
  }
  assert.ok(load("cronicas-rasgos").some(f => f.system.source === "Especie: Elfo"));
  assert.ok(load("aventuras-rasgos").some(f => f.name === "Furia desatada (Bárbaro)"));
});

test("rasgos: nivel de obtención según el manual", { skip: !has }, () => {
  const lv = (g, n) => load(`${g}-rasgos`).find(f => f.name === n)?.system.level;
  assert.equal(lv("cronicas", "Furia desatada (Bárbaro)"), 4);
  assert.equal(lv("cronicas", "Impacto letal (Místico)"), 10);
  assert.equal(lv("cronicas", "Esquivar proyectiles (DES) (Místico)"), 2);
  assert.equal(lv("aventuras", "Forma animal (Druida)"), 7);
  assert.equal(lv("aventuras", "Conjuros de clérigo (Paladín)"), 9);
  assert.equal(lv("cronicas", "Visión en la penumbra (Elfo)"), 1);
  assert.ok(load("cronicas-rasgos").filter(f => f.system.level > 1).length >= 25);
});

test("clases de Aventuras: restricciones de armas y alineamiento rellenados", { skip: !has }, () => {
  const c = n => load("aventuras-clases").find(d => d.name === n).system;
  assert.match(c("Mago").weaponText, /pequeñas/); assert.equal(c("Druida").alignmentText, "Neutral"); assert.match(c("Clérigo").weaponText, /contundentes/);
});

test("clases y especies llevan sus rasgos dentro (copias propias autosuficientes)", { skip: !has }, () => {
  for (const game of ["aventuras", "cronicas"]) {
    const rasgos = load(`${game}-rasgos`);
    for (const c of load(`${game}-clases`)) {
      const n = rasgos.filter(f => f.system.source === `Clase: ${c.name}`).length;
      assert.equal(c.system.features.length, n, `${game}: ${c.name}`);
      for (const f of c.system.features) { assert.ok(f.name && f.description && f.level >= 1); assert.ok(!/\)$/.test(f.name) || !f.name.includes(`(${c.name})`)); }
    }
  }
  const elfo = load("cronicas-especies").find(d => d.name === "Elfo");
  assert.ok(elfo.system.features.length > 0 && elfo.system.features.every(f => f.level === 1));
});
test("system.json agrupa todos los compendios en una carpeta por juego", () => {
  const sys = JSON.parse(fs.readFileSync(path.join(ROOT, "system.json"), "utf8"));
  const inFolders = sys.packFolders.flatMap(f => f.packs);
  assert.deepEqual([...inFolders].sort(), sys.packs.map(p => p.name).sort());
  for (const f of sys.packFolders) for (const n of f.packs) assert.ok(n.startsWith(f.name.includes("Estelar") ? "estelar" : f.name.includes("Crónicas") ? "cronicas" : "aventuras"), n);
});

test("suplementos de Aventuras: compendios con prefijo, sin duplicar el manual base", { skip: !has }, () => {
  const sup = allPacks.filter(p => p.startsWith("aventuras-suplemento-"));
  for (const t of ["conjuros", "clases", "bestiario", "armas", "armaduras", "equipo", "objetos-magicos", "tablas", "poderes", "rasgos"]) assert.ok(sup.includes(`aventuras-suplemento-${t}`), `falta aventuras-suplemento-${t}`);
  const names = p => new Set(load(p).map(d => d.name.toLowerCase()));
  for (const t of ["conjuros", "bestiario", "armas", "objetos-magicos"]) {
    const base = names(`aventuras-${t}`);
    for (const n of names(`aventuras-suplemento-${t}`)) assert.ok(!base.has(n), `${t}: «${n}» ya está en el compendio base`);
  }
  for (const c of ["Samurái", "Ninja", "Místico (monje)", "Místico psiónico", "Dracónido", "Tiefling", "Kenku"]) assert.ok(load("aventuras-suplemento-clases").some(d => d.name === c), c);
  const man = JSON.parse(fs.readFileSync(new URL("../system.json", import.meta.url))).packs;
  assert.ok(man.filter(m => m.name.includes("suplemento")).every(m => m.label.startsWith("Suplemento: ")));
});

test("suplementos: poderes psiónicos, personajes de Xorandor, artefactos y tablas de la Miscelánea", { skip: !has }, () => {
  const pw = load("aventuras-suplemento-poderes");
  assert.ok(pw.length >= 100); for (const d of pw) { assert.equal(d.system.type, "psi"); assert.ok(d.system.description.length > 60, d.name); }
  for (const n of ["Teleportación", "Golpe mental", "Mente en blanco", "Trance de combate"]) assert.ok(pw.some(d => d.name === n), n);
  const bs = load("aventuras-suplemento-bestiario");
  for (const n of ["Basira", "Príncipe Xorandar", "Dracoliche rojo", "Fantasma mejorado", "Xorn"]) assert.ok(bs.some(d => d.name === n), n);
  const mg = load("aventuras-suplemento-objetos-magicos").map(d => d.name);
  for (const n of ["Baraja de Nébula", "Martillo de Moru", "Hoja vorpal"]) assert.ok(mg.includes(n), n);
  assert.ok(load("aventuras-suplemento-tablas").some(t => t.name.startsWith("Pociones")));
  assert.ok(load("aventuras-suplemento-clases").every(c => c.system.features.length > 0), "cada clase del suplemento lleva sus rasgos");
});

test("suplemento: maestría en armas con sus tablas por arma y las cualidades", { skip: !has }, () => {
  const m = load("aventuras-suplemento-maestria");
  assert.ok(m.length >= 55);
  for (const n of ["Maestría: Espada larga", "Maestría: Katana", "Maestría: Lanza de justa", "Cualidad de arma: Atrapar", "Maestría en armas: opciones por nivel"]) assert.ok(m.some(d => d.name === n), n);
  for (const d of m.filter(x => x.name.startsWith("Maestría: "))) assert.equal((d.system.description.match(/<tr>/g) || []).length, 7, `${d.name}: cabecera + 6 niveles`);
});

test("suplemento: escena de Valion con cuadrícula hexagonal y diarios del mundo", { skip: !has }, () => {
  const [sc] = load("aventuras-suplemento-escenas");
  assert.equal(sc.name, "Mapamundi de Valion");
  assert.equal(sc.grid.type, 4); assert.ok(sc.grid.size >= 50, "Foundry exige cuadrícula >= 50 px");
  assert.deepEqual([sc.background.offsetX, sc.background.offsetY], [-41, -6], "desplazamiento de la rejilla");
  assert.ok(exists(sc.background.src) && exists(sc.thumb), "faltan la imagen o la miniatura");
  assert.ok(sc.width > 10000 && sc.height > 7000);
  const di = load("aventuras-suplemento-diarios"), nombres = di.map(d => d.name).join("|");
  for (const n of ["escalas", "movimiento", "Calendario", "Leyenda", "Heráldica"]) assert.match(nombres, new RegExp(n), n);
  const pages = di.flatMap(d => d.pages);
  assert.ok(pages.length >= 7);
  for (const pg of pages) assert.ok(pg.text.content.length > 200, pg.name);
  const mov = pages.find(pg => pg.name === "Movimiento terrestre").text.content;
  assert.equal((mov.match(/<tr>/g) || []).length, 19, "9 criaturas + 8 terrenos + 2 cabeceras");
  assert.equal((pages.find(pg => pg.name === "Movimiento marítimo").text.content.match(/<tr>/g) || []).length, 17 + 3);
});

test("macros: scripts válidos, carpetas coherentes y solo usan la API que existe", { skip: !has }, async () => {
  const src = fs.readFileSync(path.join(ROOT, "module/macros.mjs"), "utf8");
  const api = new Set(["toolkit", "advanceTurn", "groupRoll", "drawAndCreate", "light", "assignSelected", "help"]);
  for (const m of src.matchAll(/export (?:async )?function (\w+)|export const (\w+)/g)) api.add(m[1] ?? m[2]);
  for (const m of src.matchAll(/export \{([^}]+)\}/g)) for (const n of m[1].split(",")) api.add(n.trim());
  const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;
  for (const pack of allPacks.filter(p => p.endsWith("-macros"))) {
    const docs = load(pack), folders = docs.filter(d => d._key.startsWith("!folders!")), macros = docs.filter(d => d._key.startsWith("!macros!"));
    assert.ok(macros.length >= 30, `${pack}: pocas macros`);
    const fid = new Set(folders.map(f => f._id)), names = new Set();
    for (const m of macros) {
      assert.equal(m.type, "script"); assert.ok(fid.has(m.folder), `${m.name}: carpeta inexistente`);
      assert.ok(!names.has(m.name), `${pack}: nombre repetido ${m.name}`); names.add(m.name);
      assert.ok(m.img.startsWith("icons/svg/"), `${m.name}: icono`);
      assert.doesNotThrow(() => new AsyncFunction(m.command), `${pack}/${m.name}: error de sintaxis`);
      for (const call of m.command.matchAll(/game\.marca\.(\w+)/g)) assert.ok(api.has(call[1]), `${pack}/${m.name}: game.marca.${call[1]} no existe`);
    }
    for (const f of folders) assert.ok(macros.some(m => m.folder === f._id), `${pack}: carpeta vacía ${f.name}`);
  }
  const es = pack => load(pack).filter(d => d._key.startsWith("!macros!")).map(d => d.name);
  assert.ok(es("estelar-macros").includes("Tirada de habilidad") && !es("aventuras-macros").includes("Tirada de habilidad"));
  assert.ok(es("aventuras-macros").includes("Expulsar muertos vivientes") && !es("estelar-macros").includes("Expulsar muertos vivientes"));
});

test("rasgos físicos e idiomas: esquema, hoja y textos", () => {
  const dm = fs.readFileSync("module/data-models.mjs", "utf8");
  const bio = fs.readFileSync("templates/actor/bio.hbs", "utf8");
  const es = JSON.parse(fs.readFileSync("lang/es.json", "utf8"));
  for (const [k, l] of [["height", "Height"], ["weight", "Weight"], ["sex", "Sex"], ["age", "Age"], ["hair", "Hair"], ["eyes", "Eyes"], ["marks", "Marks"], ["languages", "Languages"]]) {
    assert.match(dm, new RegExp(`\\b${k}: str\\(\\)`), k);
    assert.ok(bio.includes(`name="system.details.${k}"`), k);
    assert.ok(es[`MARCA.${l}`], l);
  }
});

test("suplemento: clase Inventor con sus 24 invenciones y las criaturas del anexo", { skip: !has }, () => {
  const c = load("aventuras-suplemento-clases").find(d => d.name === "Inventor");
  assert.ok(c && c.system.hitDie === 4 && c.system.primaryAbility === "int" && c.system.features.length >= 5);
  const pr = c.system.progression; assert.equal(pr[0].xp, 0); assert.equal(pr[1].xp, 2250); assert.equal(pr[19].xp, 1725000); assert.deepEqual(pr[3].slots, [2, 1, 1, 1]); assert.deepEqual(pr[11].saves, [8, 7, 8, 8, 9]);
  const inv = load("aventuras-suplemento-conjuros").filter(d => d.system.classes === "Inventor");
  assert.equal(inv.length, 24);
  for (let l = 1; l <= 6; l++) assert.deepEqual(inv.filter(d => d.system.level === l).map(d => d.system.school).sort(), ["Adminículo", "Artefacto", "Artificio", "Artilugio"]);
  const bs = load("aventuras-suplemento-bestiario"); for (const n of ["Acarreador enano", "Amalgama élfica (constructo nigromántico singular)"]) assert.ok(bs.some(d => d.name === n), n);
});

test("suplemento: tablas de críticos y pifias, Viajero de las estrellas y diarios de la Caja Verde", { skip: !has }, () => {
  const tb = load("aventuras-suplemento-tablas");
  for (const n of ["Tabla de críticos (opcional)", "Tabla de pifias (opcional)"]) {
    const t = tb.find(d => d.name === n);
    assert.ok(t, n);
    assert.equal(t.formula, "1d20");
    assert.equal(t.results.reduce((a, r) => a + (r.range[1] - r.range[0] + 1), 0), 20);
  }
  const v = load("aventuras-suplemento-clases").find(d => d.name === "Viajero de las estrellas");
  assert.ok(v);
  assert.equal(v.system.hitDie, 8);
  assert.equal(v.system.progression.length, 20);
  const j = load("aventuras-suplemento-diarios").find(d => d.name.includes("Caja Verde"));
  const titulos = j.pages.map(x => x.name);
  for (const n of ["Armas de asedio", "Cosmología de la Marca"]) assert.ok(titulos.includes(n), n);
});

test("suplemento: segunda pasada de módulos (criaturas, objetos, Armónico de hueso y tablas)", { skip: !has }, () => {
  const b = load("aventuras-suplemento-bestiario");
  for (const n of ["Balor", "Ellén trechend", "Mefisto, director del Circo de los Magníficos", "Alienígena toro", "Chimizu", "La Dama del Pantano", "Estatua de ojo tirano", "Hongoñeco"]) assert.ok(b.find(d => d.name === n), n);
  assert.ok(b.filter(d => d.system.xp > 0).length === b.length, "todas con PX");
  const noms = b.map(d => d.name); assert.equal(new Set(noms).size, noms.length, "sin nombres repetidos");
  const c = load("aventuras-suplemento-clases").find(d => d.name === "Armónico de hueso");
  assert.ok(c && c.system.hitDie === 6 && c.system.progression.length === 20);
  const t = load("aventuras-suplemento-tablas").find(d => d.name.startsWith("Objetos hallados en el pantano"));
  assert.equal(t.results.length, 20);
  const ob = load("aventuras-suplemento-objetos-magicos").map(d => d.name);
  for (const n of ["Escudo ocular", "Biogel de curación", "Botas de levitar"]) assert.ok(ob.includes(n), n);
  assert.ok(load("aventuras-suplemento-armas").find(d => d.name === "Rifle láser"));
});
test("Kenku (K1): tabla de PX, ataque y salvaciones del manual", () => {
  const k = load("aventuras-suplemento-clases").find(d => d.name === "Kenku").system, r = l => k.progression.find(x => x.level === l);
  assert.equal(k.hitDie, 6); assert.equal(r(5).xp, 16000); assert.equal(r(5).ba, 2); assert.deepEqual(r(5).saves, [11, 11, 12, 8, 13]);
  assert.deepEqual(r(20).saves, [3, 3, 5, 2, 4]); assert.equal(r(20).ba, 8); assert.equal(k.hpFixedFrom, 10); assert.equal(k.hpFixed, 2);
  assert.equal(k.features.length, 3);
});
test("Místico (monje): tabla de CA, movimiento y ataques por nivel del Compendio; Dracónido con PX del mago", () => {
  const m = load("aventuras-suplemento-clases").find(d => d.name === "Místico (monje)").system, r = l => m.progression.find(x => x.level === l);
  assert.equal(m.acTable, true); assert.deepEqual([1, 5, 9, 10, 16].map(l => r(l).ac), [9, 5, 1, 0, -6]);
  assert.match(m.description, /Toque místico<\/td>/); assert.deepEqual(m.features.filter(f => /Parpadeo|Toque|Sanación/.test(f.name)).map(f => f.level).sort((a, b) => a - b), [4, 14, 16]);
  const d = load("aventuras-suplemento-clases").find(x => x.name === "Dracónido").system;
  assert.equal(d.progression[8].xp, 300000); assert.deepEqual(d.progression[4].saves, [6, 7, 8, 10, 10]);
});

test("clases: Apuñalar por la espalda (Ladrón), Infravisión (Gnomo, Semielfo), poderes de Chi (Ninja) y ataques del monje", () => {
  const n = (c, pack = "aventuras-clases") => load(pack).find(d => d.name === c).system.features.map(f => f.name);
  assert.ok(n("Ladrón").includes("Apuñalar por la espalda")); assert.ok(n("Gnomo").includes("Infravisión")); assert.ok(n("Semielfo").includes("Infravisión"));
  assert.ok(n("Ninja", "aventuras-suplemento-clases").includes("Caminar sobre el agua")); assert.ok(n("Místico (monje)", "aventuras-suplemento-clases").includes("Ataques adicionales"));
});
test("especies de Crónicas: modificadores a las características según el manual", { skip: !has }, () => {
  const sp = load("cronicas-especies"), m = n => Object.fromEntries(Object.entries(sp.find(d => d.name === n).system.abilityMods).filter(([, v]) => v));
  assert.deepEqual(m("Elfo"), { des: 1, con: -1 }); assert.deepEqual(m("Elfo oscuro"), { des: 1, con: -1 }); assert.deepEqual(m("Enano"), { des: -1, con: 1 });
  assert.deepEqual(m("Gnomo"), { fue: -1, int: 1 }); assert.deepEqual(m("Halfling"), { fue: -1, des: 1 }); assert.deepEqual(m("Humano"), {});
  assert.deepEqual(m("Semielfo"), { des: 1, con: -1 }); assert.deepEqual(m("Semiorco"), { fue: 1, con: 1, car: -2 });
});
test("lore de Valion: diarios para Aventuras y Crónicas con los diez dioses y la cronología", { skip: !has }, () => {
  for (const g of ["aventuras", "cronicas"]) {
    const docs = load(`${g}-suplemento-lore`), by = n => docs.find(d => d.name === n);
    assert.deepEqual(docs.map(d => d.name).sort(), ["Cosmogonía de Valion", "Cronología de Valion", "Iglesias y clérigos", "Los Diez Divinos", "Otros dioses y cultos", "Semillas de aventuras divinas"]);
    const dioses = by("Los Diez Divinos").pages.map(p => p.name);
    for (const d of ["Legis", "Orión", "Valion", "Leviatán", "Nébula", "Rivulus", "Velex", "Orcus", "Penumbra", "Taranis", "Tzar, el Dragón Bicéfalo"]) assert.ok(dioses.includes(d), d);
    const ids = new Set(); for (const d of docs) for (const p of [d, ...d.pages]) { assert.ok(!ids.has(p._id), "id repetido"); ids.add(p._id); }
    assert.ok(by("Cronología de Valion").pages.length >= 8);
    const filas = by("Cronología de Valion").pages.reduce((n, p) => n + (p.text.content.match(/<tr>/g) || []).length - 1, 0);
    assert.ok(filas >= 90, `filas de cronología: ${filas}`);
    for (const d of docs) for (const p of d.pages) assert.ok(p.text.content.length > 200, `${d.name}/${p.name} vacía`);
  }
  assert.notEqual(load("aventuras-suplemento-lore")[0]._id, load("cronicas-suplemento-lore")[0]._id, "los ids de ambos juegos deben ser distintos");
});

test("criaturas de la Marca: bestiario del suplemento incluye las criaturas añadidas", { skip: !has }, () => {
    const docs = load("aventuras-suplemento-bestiario"), names = docs.map(d => d.name);
    for (const n of ["Basilisco mayor", "Centauro", "Desuellamentes", "Gorgimera", "Jabberwock", "Nagpa", "Wyste", "Tortuga dragón"]) assert.ok(names.includes(n), n);
    assert.equal(new Set(names).size, names.length, "sin duplicados");
    const c = docs.find(d => d.name === "Centauro");
    assert.equal(c.system.ac.value, 5); assert.equal(c.system.xp, 75);
});

test("los ataques de monstruos con veneno o parálisis traen sus efectos añadidos", async () => {
  const fs = await import("node:fs"), path = await import("node:path");
  const dir = path.join(import.meta.dirname, "..", "src", "packs", "aventuras-bestiario");
  const f = fs.readdirSync(dir).find(n => n.startsWith("Cobra_escupidora"));
  const npc = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"));
  const ex = npc.items.find(i => i.type === "weapon").system.extras;
  assert.equal(ex[0].label, "Veneno"); assert.equal(ex[0].save, "veneno"); assert.equal(ex[0].onSave, "negates");
});
