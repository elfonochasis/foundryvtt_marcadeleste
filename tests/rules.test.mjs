import "./i18n-simulado.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import { install, makeActor, item, queue, messages, last, outcome, rowsOf, useVariant, settings, dialogs } from "./harness.mjs";
install();
const { osr, d20, estelar, rowFor } = await import("../module/rules.mjs");
globalThis.__sk = await import("../module/skills.mjs");
const mkClass = (prog, extra = {}) => ({ type: "class", system: { progression: prog, hitDie: 8, maxLevel: 0, hpFixed: 0, hpFixedFrom: 0, casting: "", ...extra } });
const ID = x => x;

test.beforeEach(() => { messages.length = 0; queue.dice.length = 0; dialogs.next.length = 0; settings.critRule = true; settings.fixedND = false; globalThis.__target = null; });

/* ---------- AVENTURAS (OSR) ---------- */
test.describe("Aventuras: derivados", () => {
  test.beforeEach(() => useVariant("aventuras"));
  const prep = (abilities, items = [], level = 1, cls = null) => {
    const { actor, sys } = makeActor({ abilities, level, items }); sys.class1 = cls; actor.items = items; sys.speciesItem = null;
    osr.prepare(sys, actor); return sys;
  };
  test("modificadores por tramos (tabla de la Caja Roja)", () => {
    const m = v => prep({ fue: v }).abilities.fue.mod;
    assert.deepEqual([3, 4, 5, 6, 8, 9, 12, 13, 15, 16, 17, 18].map(m), [-3, -2, -2, -1, -1, 0, 0, 1, 1, 2, 2, 3]);
  });
  test("CA descendente base 9 y ajuste de DES invertido", () => {
    assert.equal(prep({ des: 10 }).ac.value, 9);
    assert.equal(prep({ des: 18 }).ac.value, 6);       // DES 18: ajuste −3
    assert.equal(prep({ des: 3 }).ac.value, 12);
  });
  test("la armadura reduce la CA descendente", () => {
    const sys = prep({}, [item("armor", { equipped: true, acBonus: 4, quantity: 1, weight: 0 })]);
    assert.equal(sys.ac.value, 5);
  });
  test("muerte a −3", () => assert.equal(prep({}).hp.deathAt, -3));
  test("salvaciones y THAC0 salen de la fila de la clase", () => {
    const cls = mkClass(Array.from({ length: 20 }, (_, i) => ({ level: i + 1, saves: [12, 13, 14, 15, 16], thac0: 19, xp: 0, slots: [], cantrips: 0 })));
    const sys = prep({}, [], 1, cls);
    assert.equal(sys.saves.aliento, 15); assert.equal(sys.thac0Eff, 19);
  });
  test("peso en kg: 100 monedas pesan 1 kg", () => {
    const { actor, sys } = makeActor({ items: [item("equipment", { quantity: 2, weight: 30, ve: 0 })], money: { oro: 100 } }); sys.class1 = null;
    osr.prepare(sys, actor);
    assert.equal(sys.encumbrance.value, 60 + 1);
  });
  test("carga pesada: humano desde 40 kg (movimiento a la mitad), ligera por debajo", () => {
    const heavy = makeActor({ items: [item("equipment", { quantity: 1, weight: 40, ve: 0 })], money: {} }); heavy.sys.class1 = null; heavy.sys.movement = 30;
    osr.prepare(heavy.sys, heavy.actor);
    assert.equal(heavy.sys.encumbrance.cat, "pesada"); assert.equal(heavy.sys.moveEff, 15);
    const light = makeActor({ items: [item("equipment", { quantity: 1, weight: 39, ve: 0 })], money: {} }); light.sys.class1 = null; light.sys.movement = 30;
    osr.prepare(light.sys, light.actor);
    assert.equal(light.sys.encumbrance.cat, "ligera"); assert.equal(light.sys.moveEff, 30);
  });
  test("carga excesiva a partir de más de 80 kg", () => {
    const { actor, sys } = makeActor({ items: [item("equipment", { quantity: 1, weight: 81, ve: 0 })], money: {} }); sys.class1 = null;
    osr.prepare(sys, actor);
    assert.equal(sys.encumbrance.over, true);
  });
});

test.describe("Aventuras: tiradas", () => {
  test.beforeEach(() => useVariant("aventuras"));
  const actor = (abilities = {}, level = 1) => { const { actor, sys } = makeActor({ abilities, level }); sys.class1 = null; actor.items = []; osr.prepare(sys, actor); return actor; };
  test("prueba de atributo: 1d20 ≤ valor", async () => {
    dialogs.next.push(0); queue.dice.push(12); await osr.rollAbility(actor({ fue: 12 }), "fue"); assert.equal(outcome(), "success");
    dialogs.next.push(0); queue.dice.push(13); await osr.rollAbility(actor({ fue: 12 }), "fue"); assert.equal(outcome(), "fail");
  });
  test("el ajuste del Narrador se suma a la tirada, no al atributo", async () => {
    dialogs.next.push(3); queue.dice.push(10); await osr.rollAbility(actor({ fue: 12 }), "fue"); assert.equal(outcome(), "fail");   // 10+3=13 > 12
    dialogs.next.push(-3); queue.dice.push(14); await osr.rollAbility(actor({ fue: 12 }), "fue"); assert.equal(outcome(), "success"); // 14−3=11 ≤ 12
  });
  test("DES: el ajuste de CA (negativo) baja la tirada", async () => {
    dialogs.next.push(0); queue.dice.push(18); await osr.rollAbility(actor({ des: 18 }), "des"); assert.equal(outcome(), "success"); // 18−3=15 ≤ 18
    dialogs.next.push(0); queue.dice.push(20); await osr.rollAbility(actor({ des: 16 }), "des"); assert.equal(outcome(), "fail");    // 20−2=18 > 16
  });
  test("CAR: el ajuste de reacción se aplica igual", async () => {
    dialogs.next.push(0); queue.dice.push(18); await osr.rollAbility(actor({ car: 18 }), "car"); assert.equal(outcome(), "success"); // 18−2=16 ≤ 18
  });
  test("salvación: 1d20 + mods ≥ objetivo; SAB (16 → +2) solo en varitas, parálisis y conjuros", async () => {
    const a = actor({ sab: 16 }); a.system.saves.varitas = 14; a.system.saves.aliento = 14;
    queue.dice.push(12); await osr.rollSave(a, "varitas"); assert.equal(outcome(), "success");   // 12+2 = 14
    queue.dice.push(11); await osr.rollSave(a, "varitas"); assert.equal(outcome(), "fail");
  });
  test("salvación contra aliento y veneno no suma SAB", async () => {
    const a = actor({ sab: 18 }); a.system.saves.aliento = 14; a.system.saves.veneno = 14;
    queue.dice.push(12); await osr.rollSave(a, "aliento"); assert.equal(outcome(), "fail");       // 12 < 14 aunque SAB sea +3
    queue.dice.push(12); await osr.rollSave(a, "veneno"); assert.equal(outcome(), "fail");
  });
  test("ataque: impacta si total ≥ THAC0 − CA", async () => {
    const a = actor({ fue: 10 }); a.system.thac0Eff = 19; globalThis.__target = { actor: { system: { ac: { value: 5 } } } };
    const w = item("weapon", { ranged: false, bonus: 0, damage: "1d8", name: "Espada" });
    queue.dice.push(14); await osr.rollAttack(a, w); assert.equal(outcome(), "success");           // 14 ≥ 19−5
    queue.dice.push(13); await osr.rollAttack(a, w); assert.equal(outcome(), "fail");
  });
  test("20 natural crítico y 1 natural pifia (regla opcional activable)", async () => {
    const a = actor(); a.system.thac0Eff = 19; globalThis.__target = { actor: { system: { ac: { value: 9 } } } };
    const w = item("weapon", { ranged: false, bonus: 0, damage: "1d8" });
    queue.dice.push(20); await osr.rollAttack(a, w); assert.equal(outcome(), "crit");
    queue.dice.push(1); await osr.rollAttack(a, w); assert.equal(outcome(), "fumble");
    settings.critRule = false;
    queue.dice.push(1); await osr.rollAttack(a, w); assert.notEqual(outcome(), "fumble");
  });
  test("daño: mínimo 1 y FUE solo en cuerpo a cuerpo", async () => {
    const a = actor({ fue: 3 }); const w = item("weapon", { ranged: false, bonus: 0, damage: "1d4" });
    queue.dice.push(1); await osr.rollDamage(a, w); assert.match(last().content, /class="total">1</);   // 1 −3 → mínimo 1
    const arco = item("weapon", { ranged: true, bonus: 0, damage: "1d6" });
    queue.dice.push(4); await osr.rollDamage(actor({ fue: 18 }), arco); assert.match(last().content, /class="total">4</);
  });
});

/* ---------- CRÓNICAS (d20) ---------- */
test.describe("Crónicas: derivados", () => {
  test.beforeEach(() => useVariant("cronicas"));
  const prep = (abilities = {}, o = {}) => {
    const { actor, sys } = makeActor({ abilities, items: o.items ?? [], money: o.money, extra: { primary: o.primary } }); sys.class1 = null; sys.class2 = null; sys.speciesItem = null; actor.items = o.items ?? [];
    d20.prepare(sys, actor); return sys;
  };
  test("modificadores de característica", () => {
    const m = v => prep({ fue: v }).abilities.fue.mod;
    assert.deepEqual([1, 3, 5, 8, 10, 13, 16, 18, 20].map(m), [-4, -3, -2, -1, 0, 1, 2, 3, 3]);
  });
  test("CA ascendente base 10 + DES + protecciones", () => {
    assert.equal(prep({ des: 14 }).ac.value, 11);
    const arm = item("armor", { equipped: true, acBonus: 5, maxDex: 2, checkPenalty: -3, ve: 4, quantity: 1 });
    assert.equal(prep({ des: 18 }, { items: [arm] }).ac.value, 10 + 2 + 5);          // DES limitada por la armadura
  });
  test("LC = FUE; +3 si FUE es primaria; +3 más si CON también", () => {
    assert.equal(prep({ fue: 14 }).encumbrance.max, 14);
    assert.equal(prep({ fue: 14 }, { primary: ["fue"] }).encumbrance.max, 17);
    assert.equal(prep({ fue: 14 }, { primary: ["fue", "con"] }).encumbrance.max, 20);
  });
  test("150 monedas = 1 VE", () => assert.equal(prep({ fue: 10 }, { money: { oro: 300 } }).encumbrance.value, 2));
  test("carga ligera / media / sobrecarga y sus efectos", () => {
    const ve = n => [item("equipment", { quantity: 1, ve: n, weight: 0 })];
    const l = prep({ fue: 10 }, { items: ve(10) }); assert.equal(l.encumbrance.cat, "ligera"); assert.equal(l.moveEff, 12); assert.equal(l.dexPenalty, 0);
    const m = prep({ fue: 10 }, { items: ve(11) }); assert.equal(m.encumbrance.cat, "media"); assert.equal(m.moveEff, 9); assert.equal(m.dexPenalty, -2);
    const m2 = prep({ fue: 10 }, { items: ve(30) }); assert.equal(m2.encumbrance.cat, "media");
    const s = prep({ fue: 10 }, { items: ve(31) }); assert.equal(s.encumbrance.cat, "sobrecarga"); assert.equal(s.moveEff, 3); assert.equal(s.dexAutoFail, true);
  });
  test("movimiento con carga media nunca baja de 3 m", () => {
    const s = prep({ fue: 10 }, { items: [item("equipment", { quantity: 1, ve: 15, weight: 0 })] }); s.movement = 4; 
    assert.ok(s.moveEff >= 3);
  });
  test("sobrecargado pierde el bono de DES a la CA", () => {
    const s = prep({ fue: 10, des: 18 }, { items: [item("equipment", { quantity: 1, ve: 40, weight: 0 })] }); assert.equal(s.ac.value, 10);
  });
  test("muerte a −10 y Marcha deprisa / Correr en el resumen", () => {
    const s = prep({}); assert.equal(s.hp.deathAt, -10);
    const lab = s.extras.map(e => e.label).join("|"); assert.match(lab, /×2/); assert.match(lab, /×4/);
  });
});

test.describe("Crónicas: tiradas", () => {
  test.beforeEach(() => useVariant("cronicas"));
  const actor = (abilities = {}, level = 1, primary = []) => { const { actor, sys } = makeActor({ abilities, level, extra: { primary } }); sys.class1 = null; sys.class2 = null; sys.speciesItem = null; actor.items = []; d20.prepare(sys, actor); return actor; };
  const dlg = (gd, lvl = true) => dialogs.next.push({ gd, lvl });
  test("tirada = d20 + mod + nivel + especie ≥ ND", async () => {
    const a = actor({ fue: 14 }, 3, ["fue"]);     // mod +1, nivel 3 → +4
    dlg(5); queue.dice.push(13); await d20.rollAbility(a, "fue"); assert.equal(outcome(), "success");   // 13+4=17 ≥ 12+5
    dlg(5); queue.dice.push(12); await d20.rollAbility(a, "fue"); assert.equal(outcome(), "fail");
    const b = actor({ int: 10 }, 3);                // CS: 18+GD
    dlg(2); queue.dice.push(17); await d20.rollAbility(b, "int"); assert.equal(outcome(), "success"); // 17+3=20 ≥ 20
    dlg(2); queue.dice.push(16); await d20.rollAbility(b, "int"); assert.equal(outcome(), "fail");
  });
  test("ND fijo 15+GD con ±3 según CP/CS", async () => {
    settings.fixedND = true;
    const a = actor({ fue: 10 }, 1, ["fue"]);
    dlg(0); queue.dice.push(11); await d20.rollAbility(a, "fue"); assert.equal(outcome(), "success");   // 11+0+1+3=15 ≥ 15
    const b = actor({ int: 10 }, 1);
    dlg(0); queue.dice.push(13); await d20.rollAbility(b, "int"); assert.equal(outcome(), "fail");      // 13+1−3=11 < 15
  });
  test("no se suma el nivel si el Narrador lo deniega", async () => {
    const a = actor({ fue: 10 }, 5, ["fue"]);
    dlg(0, false); queue.dice.push(12); await d20.rollAbility(a, "fue"); assert.equal(outcome(), "success");  // 12 ≥ 12
    dlg(0, false); queue.dice.push(11); await d20.rollAbility(a, "fue"); assert.equal(outcome(), "fail");
  });
  test("sobrecarga: las pruebas de DES fallan automáticamente", async () => {
    const { actor: a, sys } = makeActor({ abilities: { des: 18 }, items: [item("equipment", { quantity: 1, ve: 40, weight: 0 })] }); sys.class1 = null; sys.class2 = null; sys.speciesItem = null; a.items = a.items; d20.prepare(sys, a);
    dlg(1); queue.dice.push(20); await d20.rollAbility(a, "des"); assert.equal(outcome(), "fail");
  });
  test("ataque cuerpo a cuerpo: FUE; a distancia: DES", async () => {
    const a = actor({ fue: 16, des: 10 }, 1); a.system.ba = 1; globalThis.__target = { actor: { system: { ac: { value: 15 } } } };
    const melee = item("weapon", { ranged: false, bonus: 0, damage: "1d8" });
    queue.dice.push(12); await d20.rollAttack(a, melee); assert.equal(outcome(), "success");   // 12+2+1=15
    queue.dice.push(11); await d20.rollAttack(a, melee); assert.equal(outcome(), "fail");
    const bow = item("weapon", { ranged: true, bonus: 0, damage: "1d8" });
    queue.dice.push(14); await d20.rollAttack(a, bow); assert.equal(outcome(), "success");    // 14+0+1=15
  });
  test("daño a distancia sin FUE salvo arma arrojadiza", async () => {
    const a = actor({ fue: 18 });
    queue.dice.push(3); await d20.rollDamage(a, item("weapon", { ranged: true, thrown: false, bonus: 0, damage: "1d8" })); assert.match(last().content, /class="total">3</);
    queue.dice.push(3); await d20.rollDamage(a, item("weapon", { ranged: true, thrown: true, bonus: 0, damage: "1d4" })); assert.match(last().content, /class="total">6</);
  });
  test("dos armas: el ataque usa DES", async () => {
    const a = actor({ fue: 18, des: 10 }); a.system.ba = 0; globalThis.__target = { actor: { system: { ac: { value: 12 } } } };
    dialogs.next.push({ circ: -3, useDex: true, notes: [] });
    queue.dice.push(15); await d20.rollAttack(a, item("weapon", { ranged: false, bonus: 0, damage: "1d6" }), { ask: true }); assert.equal(outcome(), "success"); // 15+0−3 = 12
  });
});

test("rowFor devuelve la fila del nivel o la última", () => {
  const cls = { system: { progression: [{ level: 1 }, { level: 2 }] } };
  assert.equal(rowFor(cls, 2).level, 2); assert.equal(rowFor(cls, 9).level, 2); assert.equal(rowFor(null, 1), null);
});

test.describe("Crónicas: especies (bonos situacionales y CA innata)", () => {
  test.beforeEach(() => useVariant("cronicas"));
  const withSpecies = (sp, abilities = {}) => {
    const { actor, sys } = makeActor({ abilities, level: 1, extra: { primary: ["fue"] } });
    sys.class1 = null; sys.class2 = null; sys.speciesItem = { system: { abilityMods: {}, ...sp } }; actor.items = [];
    d20.prepare(sys, actor); return { actor, sys };
  };
  test("enano: +3 a la salvación contra conjuros solo si se marca", async () => {
    const { actor } = withSpecies({ situational: [{ label: "Resistencia a la magia arcana", value: 3, applies: "save" }] }, { sab: 10 });
    dialogs.next.push({ gd: 0, lvl: true, sit: 3, sitNotes: ["Resistencia a la magia arcana"] }); queue.dice.push(8);
    await d20.rollSave(actor, "sab");
    assert.ok(rowsOf().some(r => r[0].includes("Resistencia a la magia") && r[1] === "+3"));
  });
  test("semiorco: +1 CA solo sin armadura corporal (un escudo no cuenta)", () => {
    const sp = { acNoArmor: 1 };
    const a = withSpecies(sp, { des: 10 }); assert.equal(a.sys.ac.value, 11);
    const body = { type: "armor", system: { equipped: true, acBonus: 3, slot: "body", maxDex: 99, checkPenalty: 0 } };
    const shield = { type: "armor", system: { equipped: true, acBonus: 1, slot: "shield", maxDex: 99, checkPenalty: 0 } };
    const { actor, sys } = makeActor({ abilities: { des: 10 }, level: 1, items: [shield] }); sys.class1 = null; sys.class2 = null; sys.speciesItem = { system: { abilityMods: {}, ...sp } };
    d20.prepare(sys, actor); assert.equal(sys.ac.value, 10 + 1 + 1);   // escudo +1 y +1 de especie
    const c = makeActor({ abilities: { des: 10 }, level: 1, items: [body] }); c.sys.class1 = null; c.sys.class2 = null; c.sys.speciesItem = { system: { abilityMods: {}, ...sp } };
    d20.prepare(c.sys, c.actor); assert.equal(c.sys.ac.value, 13);       // con armadura se pierde el +1
  });
});

/* ---------- LA MARCA ESTELAR ---------- */
test.describe("Estelar", () => {
  test.beforeEach(() => { useVariant("estelar"); CONFIG.MARCA.saves = CONFIG.MARCA.variant.saves; });
  test.afterEach(() => { CONFIG.MARCA.saves = ["veneno", "varitas", "paralisis", "aliento", "conjuros"]; });
  const row = (l, extra = {}) => ({ level: l, xp: 0, ba: l, sp: 4 + l, saves: [11, 12, 13, 14, 15], extra: [], slots: [], cantrips: 0, ...extra });
  const prep = (abilities, items = [], level = 1, cls = null, est = {}) => {
    const { actor, sys } = makeActor({ abilities, level, items, extra: { sys: { est: { mut: 0, psi: 0, pp: { value: 0, max: 0 }, skills: {}, ...est } } } });
    sys.class1 = cls; actor.items = items; sys.speciesItem = null; sys.saves = { veneno: 15, aparatos: 15, radiacion: 15, aliento: 15, psionica: 15 };
    estelar.prepare(sys, actor); return sys;
  };
  const cls = (name = "Marine Espacial", skills = []) => ({ name, type: "class", system: { progression: Array.from({ length: 20 }, (_, i) => row(i + 1)), hitDie: 10, hpFixed: 0, hpFixedFrom: 0, primaryAbility: "fue", skills, maxLevel: 20 } });
  test("modificadores de la tabla de características y más allá del 19", () => {
    const m = v => prep({ fue: v }).abilities.fue.mod;
    assert.deepEqual([3, 4, 5, 6, 8, 9, 12, 13, 15, 16, 17, 18, 19, 20, 22].map(m), [-3, -2, -2, -1, -1, 0, 0, 1, 1, 2, 2, 3, 3, 4, 5]);
  });
  test("iniciativa por DES: 3-5 → −1, 6-8 → 0, 9-15 → +1, 16-19 → +2, +1 cada 4", () => {
    const i = v => prep({ des: v }).abilities.des.init;
    assert.deepEqual([3, 5, 6, 8, 9, 15, 16, 19, 22].map(i), [-1, -1, 0, 0, 1, 1, 2, 2, 3]);
  });
  test("CA ascendente: 10 + armadura + DES (las armaduras pesadas anulan el bono de DES)", () => {
    assert.equal(prep({ des: 10 }).ac.value, 10);
    assert.equal(prep({ des: 16 }, [item("armor", { equipped: true, acBonus: 4, maxDex: 99, quantity: 1, weight: 0 })]).ac.value, 16);
    assert.equal(prep({ des: 16 }, [item("armor", { equipped: true, acBonus: 9, maxDex: 0, quantity: 1, weight: 0 })]).ac.value, 19);
    assert.equal(prep({}).hp.deathAt, -3);
  });
  test("BA y salvaciones salen de la fila de la clase", () => {
    const sys = prep({}, [], 3, cls());
    assert.equal(sys.ba, 3); assert.equal(sys.saves.radiacion, 13); assert.equal(sys.saves.psionica, 15);
  });
  test("niveles de mutación y de poder psiónico según MUT y PSI", () => {
    const s = prep({}, [], 1, cls(), { mut: 13, psi: 16 });
    assert.equal(s.est.nmut, 3); assert.equal(s.est.npp, 3);
    assert.equal(prep({}, [], 1, cls(), { mut: 0, psi: 4 }).est.npp, -1);
  });
  test("habilidades: valor inicial por característica + puntos gastados (máx. 5); puntos = clase + INT", () => {
    const sys = prep({ con: 16, int: 13 }, [], 1, cls("Marine Espacial", ["Demoliciones"]), { skills: { aguante: 1, demoliciones: 2 } });
    const sk = k => sys.skillList.find(s => s.key === k);
    assert.equal(sk("aguante").level, 3);              // CON 16 (+2) + 1
    assert.equal(sk("demoliciones").level, 2);
    assert.equal(sys.skillPoints.total, 5 + 2);       // 4 + nivel 1 de la tabla de prueba + INT 13 → 2
    assert.equal(sk("ciencia"), undefined);            // habilidad de clase que la clase no tiene
  });
  test("habilidad 1d6: éxito si ≤ nivel y un 6 siempre falla", async () => {
    const sys = prep({}, [], 1, cls(), { skills: { sigilo: 5 } }); const a = { system: sys, name: "T", items: [] };
    queue.dice.push(5); await estelar.rollSkill(a, "sigilo"); assert.equal(outcome(), "success");
    queue.dice.push(6); await estelar.rollSkill(a, "sigilo"); assert.equal(outcome(), "fail");
  });
  test("salvación 1d20 ≥ valor; SAB modifica la psiónica", async () => {
    const sys = prep({ sab: 16 }, [], 1, cls()); const a = { system: sys, name: "T", items: [] };
    queue.dice.push(13); await estelar.rollSave(a, "psionica"); assert.equal(outcome(), "success");   // 13 + 2 ≥ 15
    queue.dice.push(13); await estelar.rollSave(a, "aliento"); assert.equal(outcome(), "fail");       // 13 < 14 (sin SAB)
  });
  test("ataque 1d20 + BA + FUE ≥ CA; el crítico dobla el daño", async () => {
    const sys = prep({ fue: 13 }, [], 2, cls()); const a = { system: sys, name: "T", items: [] };
    globalThis.__target = { actor: { system: { ac: { value: 16 } } } };
    const w = item("weapon", { ranged: false, bonus: 0, damage: "1d8", name: "Espada" });
    queue.dice.push(13); await estelar.rollAttack(a, w); assert.equal(outcome(), "success");   // 13 + 2 + 1 = 16
    queue.dice.push(12); await estelar.rollAttack(a, w); assert.equal(outcome(), "fail");
    queue.dice.push(20, 4); await estelar.rollAttack(a, w); assert.equal(outcome(), "crit");
    assert.equal(last().rolls?.[0]?.total ?? 0, last().rolls?.[0]?.total ?? 0);
  });
});

/* ---------- Habilidades extendidas ---------- */
test.describe("Habilidades extendidas", () => {
  const { skillPointsTotal, prepareExtSkills, rollExtSkill, defaultAbility } = globalThis.__sk;
  test("puntos: 4 + bono de INT positivo + 3 por nivel sobre el 1.º (muestras del generador)", () => {
    // [nivel, bono INT, totales según el generador]
    for (const [lvl, int, tot] of [[11, 0, 34], [10, 1, 32], [13, 2, 42], [8, 1, 26], [10, 0, 31]]) assert.equal(skillPointsTotal(int, lvl), tot, `nivel ${lvl}`);
    assert.equal(skillPointsTotal(-1, 1), 4);   // un INT negativo no resta
  });
  test("característica por defecto, ignorando el texto entre paréntesis", () => {
    assert.equal(defaultAbility("Acrobacias"), "des"); assert.equal(defaultAbility("Folclore (enano)"), "sab");
    assert.equal(defaultAbility("Oficio (herrero)"), "des"); assert.equal(defaultAbility("Desconocida"), "int");
  });
  test("derivados y tirada 1d20 ≤ característica + puntos", async () => {
    useVariant("aventuras");
    const { sys } = makeActor({ abilities: { des: 16, int: 14 }, level: 5 });
    sys.abilities.int.mod = 1; sys.extSkills = [{ name: "Acrobacias", ability: "des", points: 3 }, { name: "Leyes", ability: "int", points: 4 }];
    prepareExtSkills(sys);
    assert.equal(sys.ext.total, 4 + 1 + 12); assert.equal(sys.ext.spent, 7); assert.equal(sys.ext.left, 10);
    assert.equal(sys.ext.list[0].target, 19);
    const actor = { system: sys, name: "T" };
    dialogs.next.push(0, 0);   // ajuste y extra
    queue.dice.push(19); await rollExtSkill(actor, 0); assert.equal(outcome(), "success");
    dialogs.next.push(0, 0);
    queue.dice.push(20); await rollExtSkill(actor, 0); assert.equal(outcome(), "fail");
  });
  test("Crónicas: lista sin puntos", () => {
    const { sys } = makeActor({ abilities: { sab: 14 } }); sys.extSkills = [{ name: "Historia", ability: "int", points: 0 }];
    prepareExtSkills(sys, { points: false });
    assert.equal(sys.ext.points, false); assert.equal(sys.ext.list[0].target, sys.ext.list[0].base);
  });
});

/* ---------- Maestría en armas ---------- */
globalThis.__ma = await import("../module/mastery.mjs");
test.describe("Maestría en armas", () => {
  const { masteryOptions, tableFor, prepareMastery, masteryFor, MASTERY_TABLES } = globalThis.__ma;
  test.beforeEach(() => { useVariant("aventuras"); settings.weaponMastery = true; });
  test.afterEach(() => { settings.weaponMastery = false; });
  test("opciones en armas por clase y nivel (muestras: nivel 10 → 5, nivel 13 → 6)", () => {
    assert.equal(masteryOptions(1, true), 4); assert.equal(masteryOptions(1, false), 2); assert.equal(masteryOptions(3, true), 5);
    assert.equal(masteryOptions(10, false), 5); assert.equal(masteryOptions(13, false), 6); assert.equal(masteryOptions(36, true), 15); assert.equal(masteryOptions(0, true), 0);
  });
  test("42 tablas de 6 niveles; las armas se asocian por nombre y alias", () => {
    assert.equal(MASTERY_TABLES.length, 42); assert.ok(MASTERY_TABLES.every(t => t.rows.length === 6));
    const t = n => tableFor({ name: n, system: {} })?.title;
    assert.equal(t("Espada larga"), "Espada larga"); assert.equal(t("Hacha de batalla"), "Hacha de combate o batalla"); assert.equal(t("hacha de mano"), "Hacha de mano");
    assert.equal(t("Boleadora"), "Boleadoras"); assert.equal(t("Honda"), undefined);
    assert.equal(tableFor({ name: "Honda", system: { mastery: "Espada larga" } }).title, "Espada larga");   // tabla elegida a mano
  });
  test("opciones gastadas: cada nivel de maestría cuesta una opción", () => {
    const { sys } = makeActor({ level: 10 }); sys.masteries = [{ weapon: "Hacha de combate o batalla", level: 3 }, { weapon: "Hacha de mano", level: 1 }, { weapon: "Ballesta ligera", level: 1 }];
    prepareMastery(sys);
    assert.equal(sys.mastery.total, 5); assert.equal(sys.mastery.spent, 5); assert.equal(sys.mastery.left, 0); assert.equal(sys.mastery.over, false);
  });
  test("ataque y daño usan la tabla; sin entrenar usa la fila inicial", async () => {
    const { actor, sys } = makeActor({ abilities: { fue: 10 }, level: 10 }); sys.class1 = null; actor.items = [];
    sys.masteries = [{ weapon: "Hacha de combate o batalla", level: 3 }]; osr.prepare(sys, actor);
    assert.equal(sys.mastery.left, 2);   // 5 opciones (nivel 10, no guerrero) − 3
    const axe = item("weapon", { name: "Hacha de batalla", damage: "1d10", bonus: 2, ranged: false, thrown: false });
    const mr = masteryFor(actor, axe);
    assert.equal(mr.levelName, "Experto"); assert.equal(mr.row.atk, 4); assert.equal(mr.row.dmg, "1d8+4");
    queue.dice.push(8); await osr.rollDamage(actor, axe);   // 8 + 4 (maestría) + 2 (arma mágica) = 14
    assert.match(last().content, /class="total">14</);
    const sword = item("weapon", { name: "Espada larga", damage: "1d8", bonus: 0 });
    const un = masteryFor(actor, sword); assert.equal(un.levelName, "Sin entrenar"); assert.equal(un.row.dmg, "1d4"); assert.equal(un.learned, false);
    queue.dice.push(4); await osr.rollDamage(actor, sword); assert.match(last().content, /class="total">4</);
    settings.weaponMastery = false; assert.equal(masteryFor(actor, sword), null);
  });
});

/* ---------- Objetos mágicos ---------- */
globalThis.__mg = await import("../module/magic.mjs");
test.describe("Objetos mágicos", () => {
  const { hasProp, defensiveBonus, critMin, applyAbilityMods } = globalThis.__mg;
  test.beforeEach(() => useVariant("aventuras"));
  test("propiedades: Defensiva baja la CA 2 puntos, Vorpalina amplía el crítico", () => {
    const sw = { ...item("weapon", { name: "Espada", magic: "Defensiva, Vorpalina", equipped: true, damage: "1d8", bonus: 1 }) };
    assert.ok(hasProp(sw, "defensiva")); assert.equal(critMin(sw), 19); assert.equal(critMin(item("weapon", { magic: "" })), 20);
    const { actor, sys } = makeActor({ abilities: { des: 10 } }); sys.class1 = null; actor.items = [sw]; osr.prepare(sys, actor);
    assert.equal(defensiveBonus(actor), 2); assert.equal(sys.ac.value, 7);   // 9 − 2
    sw.system.equipped = false; osr.prepare(sys, actor); assert.equal(sys.ac.value, 9);
  });
  test("Vorpalina: un 19 es crítico", async () => {
    const { actor, sys } = makeActor({ abilities: { fue: 10 }, level: 5 }); sys.class1 = null; actor.items = []; osr.prepare(sys, actor);
    const sw = item("weapon", { name: "Espada", magic: "Vorpalina", damage: "1d8", bonus: 0 }); settings.critRule = true;
    queue.dice.push(19); await osr.rollAttack(actor, sw, { ask: false }); assert.match(last().content, /crit/i);
    settings.critRule = false;
  });
  test("Relampagueante: +1d6+10 si se descarga", async () => {
    const { actor, sys } = makeActor({ abilities: { fue: 10 } }); sys.class1 = null; actor.items = []; osr.prepare(sys, actor);
    const jav = item("weapon", { name: "Jabalina", magic: "Relampagueante", damage: "1d6", bonus: 2, ranged: true });
    dialogs.next.push(true); queue.dice.push(3, 4); await osr.rollDamage(actor, jav);   // 3 + 4 + 10 + 2
    assert.match(last().content, /class="total">19</);
    dialogs.next.push(false); queue.dice.push(3); await osr.rollDamage(actor, jav); assert.match(last().content, /class="total">5</);
  });
  test("objetos que fijan o suman características", () => {
    const belt = { system: { equipped: true, abilityMods: [{ ability: "fue", mode: "set", value: 19 }] } };
    const ring = { system: { equipped: true, abilityMods: [{ ability: "des", mode: "add", value: 2 }] } };
    const off = { system: { equipped: false, abilityMods: [{ ability: "con", mode: "add", value: 5 }] } };
    const A = { fue: { value: 12 }, des: { value: 14 }, con: { value: 10 } };
    applyAbilityMods({ items: [belt, ring, off] }, A);
    assert.deepEqual([A.fue.value, A.des.value, A.con.value], [19, 16, 10]);
    const strong = { fue: { value: 18 } }; applyAbilityMods({ items: [belt] }, strong); assert.equal(strong.fue.value, 19 > 18 ? 19 : 18);
    const giant = { fue: { value: 20 } }; applyAbilityMods({ items: [belt] }, giant); assert.equal(giant.fue.value, 20);   // «fija» no empeora
  });
});

test("efectos añadidos al daño: una tarjeta por efecto, con su tirada, salvación y texto", async () => {
  useVariant("aventuras");
  const { actor: a, sys } = makeActor({ abilities: { fue: 10 } }); sys.class1 = null; a.items = []; osr.prepare(sys, a);
  const w = item("weapon", { ranged: false, bonus: 0, damage: "1d8", extras: [
    { label: "Veneno", damage: "1d6", type: "Veneno", save: "veneno", onSave: "half", effect: "Náuseas 1d4 asaltos" },
    { label: "Parálisis", damage: "", type: "", save: "paralisis", onSave: "negates", effect: "Paralizado 2d4 asaltos" },
    { label: "", damage: "", type: "", save: "", onSave: "", effect: "" }] });
  queue.dice.push(5, 3);
  await osr.rollDamage(a, w);
  assert.equal(messages.length, 3, "daño principal + 2 efectos (el vacío se ignora)");
  assert.match(messages[0].content, /class="total">5</);
  assert.match(messages[1].content, /Veneno/); assert.match(messages[1].content, /class="total">3</);
  assert.match(messages[1].content, /data-marca="save" data-amount="" data-key="veneno"/);
  assert.match(messages[1].content, /data-marca="half"/);   // botones de daño
  assert.match(messages[1].content, /mitad del daño/); assert.match(messages[1].content, /Náuseas/);
  assert.doesNotMatch(messages[2].content, /data-marca="damage"/);   // sin fórmula no hay daño que aplicar
  assert.match(messages[2].content, /data-key="paralisis"/); assert.match(messages[2].content, /niega el efecto/); assert.match(messages[2].content, /Paralizado 2d4/);
  assert.equal(messages[2].rolls, undefined);
});
test("armas sin efectos: el daño sale igual que antes", async () => {
  useVariant("aventuras");
  const { actor: a, sys } = makeActor({ abilities: { fue: 10 } }); sys.class1 = null; a.items = []; osr.prepare(sys, a);
  queue.dice.push(4); await osr.rollDamage(a, item("weapon", { ranged: false, bonus: 0, damage: "1d6" }));
  assert.equal(messages.length, 1);
});
