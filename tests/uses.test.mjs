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
