import "./i18n-simulado.mjs";
import test from "node:test"; import assert from "node:assert/strict";
import { install, useVariant, makeActor, messages, queue, dialogs, rowsOf, outcome, last } from "./harness.mjs";
install(); globalThis.Actor = class {}; globalThis.Item = class {};
const { turnEntry, turnerLevel, turnDestroys, turnMax, turnND, tableRefFor, turnUndead, TURN_TABLE } = await import("../module/spelltables.mjs");
const mk = (cls, level, mods = {}) => { const { actor } = makeActor({ level }); actor.system.class1 = { name: cls };
  for (const k of Object.keys(actor.system.abilities)) Object.assign(actor.system.abilities[k], { mod: mods[k] ?? 0, speciesTotal: 0 }); return actor; };
test.beforeEach(() => { messages.length = 0; queue.dice.length = 0; dialogs.next.length = 0; useVariant("aventuras"); });

test("tabla de expulsar muertos vivientes (Caja Roja)", () => {
  assert.equal(turnEntry(1, 1), 7); assert.equal(turnEntry(1, 4), "T"); assert.equal(turnEntry(1, 6), "D"); assert.equal(turnEntry(1, 20), "D");
  assert.equal(turnEntry(4, 1), "-"); assert.equal(turnEntry(4, 2), 11); assert.equal(turnEntry(9, 13), "T"); assert.equal(turnEntry("I", 8), 11); assert.equal(turnEntry("I", 14), "T");
  for (const r of Object.values(TURN_TABLE)) assert.equal(r.split(" ").length, 14);
  assert.equal(turnEntry(1, 0), "-");
});
test("el paladín expulsa como un clérigo de dos niveles menos", () => {
  assert.equal(turnerLevel("Paladín", 3), 1); assert.equal(turnerLevel("Clérigo", 3), 3); assert.equal(turnerLevel("Paladín", 2), 0);
});
test("reglas de Crónicas: ND y destrucción", () => {
  assert.equal(turnND(4), 16); assert.equal(turnDestroys(7, 2), true); assert.equal(turnDestroys(6, 2), false); assert.equal(turnMax(12, 2), true); assert.equal(turnMax(11, 2), false);
});
test("Aventuras: expulsión con éxito tira 2d6 de DG", async () => {
  const a = mk("Clérigo", 1);
  dialogs.next.push("1"); queue.dice.push(4, 4, 2, 3);        // 8 ≥ 7 ; 5 DG
  await turnUndead(a, null);
  assert.equal(outcome(), "success"); assert.ok(rowsOf().some(([k, v]) => k === "Expulsados" && v === "5 DG"));
});
test("Aventuras: fallo, T automático y sin poder", async () => {
  const a = mk("Clérigo", 1);
  dialogs.next.push("1"); queue.dice.push(1, 2); await turnUndead(a, null); assert.equal(outcome(), "fail");
  dialogs.next.push("4"); await turnUndead(a, null); assert.equal(outcome(), "fail"); assert.match(last().content, /Sin poder/);
  const b = mk("Clérigo", 4);
  dialogs.next.push("1"); queue.dice.push(3, 3); await turnUndead(b, null); assert.equal(outcome(), "success");
  const c = mk("Clérigo", 6);
  dialogs.next.push("1"); queue.dice.push(2, 2); await turnUndead(c, null); assert.ok(rowsOf().some(([k, v]) => k === "Destruidos" && v === "4 DG"));
});
test("Crónicas: SAB contra ND 12 + DG, 1d12 + CAR", async () => {
  useVariant("cronicas");
  const a = mk("Clérigo", 3, { sab: 2, car: 2 });
  dialogs.next.push("2"); queue.dice.push(10, 6);   // 10+2+3 = 15 ≥ 14 ; 1d12=6 → 8
  await turnUndead(a, null);
  assert.equal(outcome(), "success"); assert.ok(rowsOf().some(([k, v]) => k === "Expulsados" && v.startsWith("8 ")));
  dialogs.next.push("2"); queue.dice.push(1); await turnUndead(a, null); assert.equal(outcome(), "fail");
});
test("tabla asociada a un conjuro: la del manual o la indicada", () => {
  assert.equal(tableRefFor({ name: "Encontrar Familiar", system: {} }, "aventuras"), "Familiares (Encontrar familiar)");
  assert.equal(tableRefFor({ name: "Confusión", system: {} }, "cronicas"), "Efectos del conjuro Confusión");
  assert.equal(tableRefFor({ name: "Confusión", system: { table: "Mi tabla" } }, "cronicas"), "Mi tabla");
  assert.equal(tableRefFor({ name: "Bola de fuego", system: {} }, "aventuras"), "");
});
