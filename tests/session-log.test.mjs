import "./i18n-simulado.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import { install, messages, last } from "./harness.mjs";
const S = await import("../module/session-log.mjs");
const COINS = [{ key: "oro", short: "mo", value: 100 }, { key: "plata", short: "mp", value: 10 }, { key: "cobre", short: "mc", value: 1 }];

test("diferencias de PX, nivel y dinero entre fotos", () => {
  const a = S.snapshot({ xp: 100, level: 1, money: { oro: 5, plata: 0, cobre: 0 } }), b = S.snapshot({ xp: 350, level: 2, money: { oro: 3, plata: 12, cobre: 0 } });
  const ev = S.diffSnapshot(a, b, { actor: "Ana", id: "a1", t: 1, coins: COINS });
  assert.deepEqual(ev.map(e => e.type), ["xp", "level", "coin"]);
  assert.equal(ev[0].amount, 250); assert.deepEqual([ev[1].from, ev[1].to], [1, 2]);
  assert.equal(ev[2].copper, -200 + 120); assert.deepEqual(ev[2].delta, { oro: -2, plata: 12 });
  assert.deepEqual(S.diffSnapshot(null, b, { actor: "x", coins: COINS }), []);      // sin foto previa no se inventa nada
  assert.deepEqual(S.diffSnapshot(a, a, { actor: "x", coins: COINS }), []);
});
test("cambios que se compensan en cobre siguen anotándose (cambio de monedas) sin sumar dinero", () => {
  const a = S.snapshot({ money: { oro: 1, plata: 0 } }), b = S.snapshot({ money: { oro: 0, plata: 10 } });
  const [e] = S.diffSnapshot(a, b, { actor: "x", coins: COINS });
  assert.equal(e.copper, 0);
  assert.equal(S.summarize({ start: 0, events: [e] }).net, 0);
});
test("formato de monedas", () => {
  assert.equal(S.formatCopper(1250, COINS), "12 mo 5 mp");
  assert.equal(S.formatCopper(-7, COINS), "7 mc");
  assert.equal(S.formatCopper(0, COINS), "0 mo");
});
test("resumen: enemigos agrupados, PX, objetos y dinero por personaje", () => {
  let log = S.newLog(1000);
  const add = ev => (log = S.push(log, { t: 2000, ...ev }));
  add({ type: "kill", name: "Trasgo", xp: 10 }); add({ type: "kill", name: "Trasgo", xp: 10 }); add({ type: "kill", name: "Ogro", xp: 90 });
  add({ type: "xp", actor: "Ana", id: "a1", amount: 60 }); add({ type: "xp", actor: "Bruno", id: "b1", amount: 60 });
  add({ type: "item", actor: "Ana", id: "a1", name: "Espada larga", qty: 1 }); add({ type: "item", actor: "Ana", id: "a1", name: "Flechas", qty: 20 }); add({ type: "item", actor: "Ana", id: "a1", name: "Flechas", qty: 5 });
  add({ type: "coin", actor: "Bruno", id: "b1", copper: 5000, delta: { oro: 50 } }); add({ type: "coin", actor: "Bruno", id: "b1", copper: -300, delta: { oro: -3 } });
  add({ type: "level", actor: "Ana", id: "a1", from: 1, to: 2 });
  const s = S.summarize(log, { now: 5000 });
  assert.deepEqual([s.killCount, s.foeXP, s.xpAwarded, s.pendingXP, s.itemCount, s.gain, s.spent, s.net], [3, 110, 120, 0, 26, 5000, 300, 4700]);
  assert.deepEqual(s.kills.map(k => [k.name, k.count, k.xp]), [["Trasgo", 2, 20], ["Ogro", 1, 90]]);
  const ana = s.chars.find(c => c.id === "a1");
  assert.deepEqual(ana.items, [{ name: "Espada larga", qty: 1 }, { name: "Flechas", qty: 25 }]); assert.deepEqual(ana.levels, ["1 → 2"]);
  assert.equal(S.summarize(S.newLog(1), { now: 2 }).empty, true);
  assert.equal(S.summarize({ start: 0, events: [{ type: "kill", name: "Orco", xp: 30 }] }).pendingXP, 30);   // PX de enemigos sin repartir
});
test("el registro se limita al máximo y conserva lo más reciente", () => {
  let log = S.newLog(0);
  for (let i = 0; i < 12; i++) log = S.push(log, { t: i, type: "kill", name: "k" + i, xp: 1 }, 10);
  assert.equal(log.events.length, 10); assert.equal(log.events[0].name, "k2");
});
test("el HTML escapa nombres y omite personajes sin cambios", () => {
  const s = S.summarize({ start: 0, events: [{ type: "kill", name: "<b>Rata</b>", xp: 0 }, { type: "item", actor: "Ana", id: "a", name: "Poción", qty: 2 }, { type: "coin", actor: "Zed", id: "z", copper: 0, delta: { oro: 1, plata: -10 } }] });
  const html = S.summaryHtml(s, COINS, { xp: "PX", level: "Nivel", items: "Objetos", foes: "Enemigos", chars: "Personajes" });
  assert.ok(!html.includes("<b>Rata")); assert.ok(html.includes("&lt;b&gt;Rata")); assert.ok(html.includes("Poción ×2")); assert.ok(!html.includes("Zed"));
});
test("tarjeta de resumen y diario (con Foundry simulado)", async () => {
  install();
  const log = S.push(S.push(S.newLog(0), { t: 1, type: "kill", name: "Orco", xp: 30 }), { t: 2, type: "xp", actor: "Ana", id: "a", amount: 10 });
  globalThis.game.settings.get = (_, k) => k === "sessionLog" ? log : undefined;
  globalThis.game.users = { activeGM: { isSelf: true } };
  globalThis.Hooks = { on() {}, once() {} };
  const { postSummary } = await import("../module/session.mjs");
  await postSummary();
  const html = last().content;
  assert.ok(html.includes("Resumen de sesión") && html.includes("session-summary") && html.includes("Orco") && html.includes("PX de enemigos aún sin repartir: 20"));
  messages.length = 0; globalThis.game.settings.get = () => ({}); globalThis.ui = { notifications: { info() {} } };
  await postSummary(); assert.equal(messages.length, 0);   // sin sucesos no se publica nada
});
