import "./i18n-simulado.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import { install, useVariant, item, messages } from "./harness.mjs";
install();
globalThis.Actor = class {}; globalThis.Item = class {};
const { saveButton, damageButtons } = await import("../module/chat.mjs");
test("botón de salvación según el juego", () => {
  useVariant("aventuras");
  assert.equal(saveButton(item("spell", { save: "TS contra conjuros (ver texto)" })).data.key, "conjuros");
  assert.equal(saveButton(item("spell", { save: "" })), null);
  useVariant("cronicas");
  assert.equal(saveButton(item("spell", { save: "DES mitad" })).data.key, "des");
  assert.equal(saveButton(item("spell", { save: "No" })), null);
  assert.equal(saveButton(item("spell", { save: "Ver texto" })), null);
});
test("botones de daño: normal, mitad, atenuado", () => {
  assert.deepEqual(damageButtons(9).map(b => b.action), ["damage", "half", "nonlethal"]);
});
