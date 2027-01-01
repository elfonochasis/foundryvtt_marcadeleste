import "./i18n-simulado.mjs";
/* Incidencias de GitHub: #3 (CA y movimiento del elfo ladrón) y #4 (PG al cambiar la CON) */
import test from "node:test";
import assert from "node:assert/strict";
import { install, makeActor, useVariant } from "./harness.mjs";
install();
const U = globalThis.foundry.utils;
U.getProperty = (o, p) => p.split(".").reduce((x, k) => x?.[k], o);
U.setProperty = (o, p, v) => { const ks = p.split("."); const l = ks.pop(); let c = o; for (const k of ks) c = c[k] ??= {}; c[l] = v; return true; };
const { d20, osr } = await import("../module/rules.mjs");
const { conHpChange } = await import("../module/macros.mjs");

const ladron = { system: { hitDie: 6, progression: [], hpFixed: 0, hpFixedFrom: 0 } };
const prep = (engine, { abilities, level = 1, sp = null, cls = ladron, move } = {}) => {
  const { actor, sys } = makeActor({ abilities, level });
  sys.class1 = cls; sys.class2 = null; sys.speciesItem = sp && { system: { abilityMods: {}, ...sp } }; actor.items = [];
  if (move) sys.movement = move;
  engine.prepare(sys, actor);
  for (const a of Object.values(sys.abilities)) { a.base = a.value; }
  actor.type = "character"; actor.system.details.xp ??= { value: 0 };
  return { actor, sys };
};

test.describe("#3 Crónicas: elfo ladrón", () => {
  test.beforeEach(() => useVariant("cronicas"));
  test("CA visible en la cabecera (sin armadura: 10 + DES) y movimiento 10 del elfo", () => {
    const { sys } = prep(d20, { abilities: { des: 17 }, sp: { movement: 10 } });
    assert.equal(sys.ac.value, 12); assert.equal(sys.acShown, 12); assert.equal(sys.movement, 10); assert.equal(sys.moveEff, 10);
  });
  test("enanos y halflings 6 m; un valor puesto a mano se respeta", () => {
    assert.equal(prep(d20, { sp: { movement: 6 } }).sys.moveEff, 6);
    assert.equal(prep(d20, { sp: { movement: 10 }, move: 8 }).sys.moveEff, 8);
  });
});

test.describe("#4 los PG siguen a la CON", () => {
  test.beforeEach(() => { useVariant("cronicas"); CONFIG.MARCA.engine = d20; });
  const hpOf = (con, level = 1) => { const p = prep(d20, { abilities: { con }, level }); p.sys.hp = { value: 7, max: 7 }; p.sys.hdEff = [6, null, 11]; return p; };
  test("CON 13 → 8 con ladrón nivel 1: 7 → 5 PG (actuales y máximos)", () => {
    const { actor, sys } = hpOf(13); assert.equal(sys.abilities.con.mod, 1);
    const ch = { system: { abilities: { con: { value: 8 } } } };
    assert.equal(conHpChange(actor, ch), -2); assert.deepEqual([ch.system.hp.max, ch.system.hp.value], [5, 5]);
  });
  test("sube la CON: suben los PG; el actual conserva el daño sufrido", () => {
    const { actor, sys } = hpOf(10, 3); sys.hp = { value: 10, max: 15 };
    const ch = { system: { abilities: { con: { value: 14 } } } };   // +0 → +1, 3 niveles
    assert.equal(conHpChange(actor, ch), 3); assert.deepEqual([ch.system.hp.max, ch.system.hp.value], [18, 13]);
  });
  test("sin cambio de bonificador, sin clase o con PG editados a la vez no se toca nada", () => {
    const { actor } = hpOf(13); const a = { system: { abilities: { con: { value: 14 } } } };
    assert.equal(conHpChange(actor, a), 0); assert.equal(a.system.hp, undefined);
    const b = { system: { abilities: { con: { value: 8 } }, hp: { max: 9 } } }; assert.equal(conHpChange(actor, b), 0); assert.equal(b.system.hp.max, 9);
    actor.system.class1 = null; const c = { system: { abilities: { con: { value: 8 } } } }; assert.equal(conHpChange(actor, c), 0);
  });
  test("los PG máximos nunca bajan de 1 y los niveles con PG fijos no cuentan", () => {
    const { actor, sys } = hpOf(18, 12); sys.hp = { value: 4, max: 4 }; sys.hdEff = [6, 2, 11];
    const ch = { system: { abilities: { con: { value: 3 } } } };   // +3 → −3, 10 niveles con dado
    assert.equal(conHpChange(actor, ch), -3); assert.equal(ch.system.hp.max, 1);
  });
  test("Aventuras usa la misma regla", () => {
    useVariant("aventuras"); CONFIG.MARCA.engine = osr;
    const { actor, sys } = prep(osr, { abilities: { con: 13 } }); sys.hp = { value: 7, max: 7 }; sys.hdEff = [6, null, 10];
    const ch = { system: { abilities: { con: { value: 8 } } } }; assert.equal(conHpChange(actor, ch), -2);
  });
});
