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
import { install, useVariant } from "./harness.mjs";
install(); globalThis.Actor = class {}; globalThis.Item = class {};
const { xpBonusPct } = await import("../module/rules.mjs");
test("bono de PX por característica principal", () => {
  const sys = v => ({ class1: { system: { primaryAbility: "FUE" } }, abilities: { fue: { value: v, primary: false }, des: { value: 18, primary: false } } });
  assert.equal(xpBonusPct(sys(12), "osr"), 0);
  assert.equal(xpBonusPct(sys(13), "osr"), 5);
  assert.equal(xpBonusPct(sys(16), "osr"), 10);
  assert.equal(xpBonusPct(sys(18), "d20"), 0);
});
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
