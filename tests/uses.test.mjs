import "./i18n-simulado.mjs";
import test from "node:test"; import assert from "node:assert/strict";
import { usesFor, usesUpdate } from "../module/uses.mjs";
test("tabla de usos", () => {
  assert.deepEqual(usesFor("Imposición de manos (Paladín)", 3, "osr"), { max: 1, per: "day" });
  assert.deepEqual(usesFor("Furia desatada (Bárbaro)", 4, "osr"), { max: 1, per: "encounter" });
  assert.deepEqual(usesFor("Furia desatada (Bárbaro)", 4, "d20"), { max: 1, per: "day" });
  assert.equal(usesFor("Hechizar persona (Semielfo)", 10, "osr").max, 3);
  assert.equal(usesFor("Hechizar persona (Semielfo)", 15, "osr").max, 4);
  assert.equal(usesFor("Exaltar (CAR) (Bardo)", 6, "d20").max, 6);
  assert.equal(usesFor("Espada larga", 1), null);
});
test("usesUpdate conserva usos y sube el máximo", () => {
  const it = { name: "Hechizar persona (Semielfo)", system: { uses: { value: 0, max: 1, per: "day", auto: true } } };
  const u = usesUpdate(it, 5, "osr");
  assert.equal(u["system.uses.max"], 2); assert.equal(u["system.uses.value"], 1);
  assert.equal(usesUpdate({ name: "X", system: { uses: { value: 0, max: 0, per: "", auto: false } } }, 5, "osr"), null);
  assert.equal(usesUpdate({ name: "Aguante (Bárbaro)", system: { uses: { value: 1, max: 1, per: "day", auto: true } } }, 6, "osr"), null);
});
import { install } from "./harness.mjs";
install(); globalThis.Actor = class {}; globalThis.Item = class {};
const { arrangeScores } = await import("../module/macros.mjs");
test("reparto de características del asistente", () => {
  const a = arrangeScores([8, 15, 11, 17, 9, 12], "best", ["fue"]);
  assert.equal(a.fue, 17); assert.equal(a.con, 15); assert.equal(Object.keys(a).length, 6);
  const o = arrangeScores([8, 15, 11, 17, 9, 12], "order");
  assert.equal(o.fue, 8); assert.equal(o.car, 12);
});
const { splitAmount } = await import("../module/util.mjs");
test("reparto equitativo", () => { assert.deepEqual(splitAmount(10, 3), [4, 3, 3]); assert.deepEqual(splitAmount(0, 2), [0, 0]); });
const { memorize } = await import("../module/macros.mjs");
test("memorizar respeta las ranuras", async () => {
  const mk = (prep, max) => { const up = []; const sp = { type: "spell", system: { level: 1, prepared: prep, used: 0 }, update: async d => up.push(d) };
    return { actor: { system: { spells: { slots: { 1: { max } } } }, items: [sp] }, sp, up }; };
  let { actor, sp, up } = mk(1, 2); await memorize(actor, sp, 1); assert.equal(up.length, 1);
  ({ actor, sp, up } = mk(2, 2)); globalThis.ui = { notifications: { warn() {} } }; await memorize(actor, sp, 1); assert.equal(up.length, 0);
  ({ actor, sp, up } = mk(2, 2)); await memorize(actor, sp, -1); assert.equal(up[0]["system.prepared"], 1);
});

const man = await import("../module/manual.mjs");
test("reglas de los manuales", () => {
  assert.equal(man.restHealFormula("osr"), "1d4");
  assert.match(man.restHealFormula("d20"), /con\.mod/);
  assert.deepEqual(man.startingMoney("osr", "Guerrero"), { formula: "3d8*10" });
  assert.deepEqual(man.startingMoney("osr", "Bárbaro"), { formula: "3d6", twiceLowest: true });
  assert.equal(man.startingMoney("d20", "Mago").formula, "1d10*10");
  assert.equal(man.startingMoney("d20", "Caballero").formula, "6d4*10");
  assert.equal(man.startingMoney("d20", "Inventada"), null);
  assert.equal(man.EXPLORATION.osr.turnSeconds, 600); assert.equal(man.EXPLORATION.d20.turnSeconds, 60);
  assert.equal(man.EXPLORATION.osr.torch, 6); assert.equal(man.EXPLORATION.d20.lantern, 240);
  const it = d => [{ name: "Infravisión", system: { description: d } }];
  assert.equal(man.infravisionRange(it("<p>habilidad de ver en la oscuridad (infravisión 18 metros).</p>"), "osr"), 18);
  assert.equal(man.infravisionRange(it("<p>Infravisión.</p>"), "osr"), 30);
  assert.equal(man.infravisionRange(it(""), "d20"), 18);
  assert.equal(man.infravisionRange([{ name: "Otro", system: {} }], "osr"), 0);
});
const { disarmDC, grappleDC } = await import("../module/maneuvers.mjs");
test("maniobras de Crónicas", () => {
  assert.equal(disarmDC(5), 23);                                           // ejemplo del manual: orco de 5 DG
  assert.equal(grappleDC({ fuePrimary: true, ba: 2, sizeDiff: 0 }), 20);
  assert.equal(grappleDC({ fuePrimary: false, ba: 0, sizeDiff: 2 }), 8);  // halfling apresado por un trol: −4 a su CA
});
test("tamaño de token según la criatura", () => {
  assert.deepEqual(man.tokenSizeFor("Grande"), { dim: 2, scale: 1 });
  assert.deepEqual(man.tokenSizeFor("Pequeño"), { dim: 1, scale: 0.8 });
  assert.deepEqual(man.tokenSizeFor("Pequeña"), { dim: 1, scale: 0.8 });
  assert.deepEqual(man.tokenSizeFor("Enorme"), { dim: 3, scale: 1 });
  assert.deepEqual(man.tokenSizeFor("Mediano"), { dim: 1, scale: 1 });
  assert.deepEqual(man.tokenSizeFor("Especial"), { dim: 1, scale: 1 });
});
