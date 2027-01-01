import "./i18n-simulado.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import { install, makeActor, last, messages } from "./harness.mjs";
install();
const { aplicarModo } = await import("../module/compat.mjs");
globalThis.Combat ??= class {};
Object.assign(foundry.applications.api, { ApplicationV2: class {}, HandlebarsApplicationMixin: Base => class extends Base {} });
const { groupRoll } = await import("../module/toolkit.mjs");
const { ENGINES } = await import("../module/rules.mjs");

/** Imita la visibilidad de cada versión: la 13 usa roll modes y la 14, modos de mensaje. */
const v13 = () => { delete ChatMessage.applyMode; ChatMessage.applyRollMode = (d, m) => { d.modo = m; return d; }; };
const v14 = () => { delete ChatMessage.applyRollMode; ChatMessage.applyMode = (d, m) => { d.modo = m; return d; }; };

test("el modo se traduce a la versión de Foundry", () => {
  v13(); assert.equal(aplicarModo({}, "gm").modo, "gmroll");
  v14(); assert.equal(aplicarModo({}, "gm").modo, "gm");
});

test("sin modo se usa el elegido en el chat, con el ajuste de cada versión", () => {
  const get = game.settings.get, pedidos = [];
  game.settings.get = (a, k) => { pedidos.push(k); return "x"; };
  v13(); aplicarModo({}); v14(); aplicarModo({});
  game.settings.get = get;
  assert.deepEqual(pedidos, ["rollMode", "messageMode"]);
});

test("la tirada de grupo secreta sale solo para el director; la normal, no", async () => {
  CONFIG.MARCA.engine = ENGINES.osr;
  const { actor, sys } = makeActor(); sys.saveBonus = 0;
  for (const [prepara, modo] of [[v13, "gmroll"], [v14, "gm"]]) {
    prepara();
    let n = messages.length;
    await groupRoll([actor], "save", "veneno", { secret: true });
    assert.ok(messages.length > n + 1);
    assert.ok(messages.slice(n).every(m => m.modo === modo), "todas las tarjetas, también el resumen");
    n = messages.length;
    await groupRoll([actor], "save", "veneno");
    assert.ok(messages.slice(n).every(m => m.modo === undefined));
  }
});
