import "./i18n-simulado.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import { install, makeActor, queue, messages, last, outcome, rowsOf, useVariant, settings, dialogs } from "./harness.mjs";
install();
const O = await import("../module/optional.mjs");
const B = await import("../module/battle.mjs");
test.beforeEach(() => { messages.length = 0; queue.dice.length = 0; dialogs.next.length = 0; settings.xpRules = false; settings.sanity = false; useVariant("aventuras"); });

test.describe("Experiencia opcional", () => {
  const mk = (v, pr = true) => { const { actor } = makeActor({ abilities: { fue: v }, extra: { primary: pr ? ["fue"] : [] } }); return actor; };
  test("modificador por característica principal (tabla del manual)", () => {
    assert.deepEqual([5, 6, 7, 8, 9, 12, 13, 14, 15, 18].map(v => O.xpPrimeMod(mk(v).system)), [-20, -20, -10, -10, 0, 0, 5, 5, 10, 10]);
    assert.equal(O.xpPrimeMod(mk(15, false).system), 0);
  });
  test("solo se aplica con la regla activa", () => {
    const a = mk(15); assert.equal(O.xpAdjust(a, 1000), 1000);
    settings.xpRules = true; assert.equal(O.xpAdjust(a, 1000), 1100);
  });
  test("con varias principales cuenta la más alta", () => {
    const { actor } = makeActor({ abilities: { fue: 7, des: 16 }, extra: { primary: ["fue", "des"] } }); assert.equal(O.xpPrimeMod(actor.system), 10);
  });
  test("interpretación: 1/20 de los PX del siguiente nivel; ayudantes cuentan medio", () => {
    assert.equal(O.roleplayXP({ xpNext: 4000 }), 200); assert.equal(O.roleplayXP({ xpNext: 400000 }), 20000);
    assert.equal(O.partyShares(4, 2), 5);
  });
});

test.describe("Cordura", () => {
  const mk = (sab = 12, sanity) => { const { actor } = makeActor({ abilities: { sab } }); actor.flags = { "marca-del-este": sanity === undefined ? {} : { sanity } };
    actor.update = async d => { for (const [k, v] of Object.entries(d)) { const p = k.split("."); let o = actor; while (p.length > 1) o = o[p.shift()] ??= {}; o[p[0]] = v; } }; return actor; };
  test("empieza igual a la Sabiduría", () => assert.deepEqual(O.sanityOf(mk(13)), { value: 13, max: 13 }));
  test("pierde 1d6 y llega a cero", async () => {
    const a = mk(5); queue.dice.push(4); await O.loseSanity(a); assert.equal(O.sanityOf(a).value, 1);
    queue.dice.push(6); await O.loseSanity(a); assert.equal(O.sanityOf(a).value, 0);
    assert.match(rowsOf().at(-1)[1], /Narrador/);
  });
  test("a cero la pérdida es permanente en SAB", async () => {
    const a = mk(10, 0); queue.dice.push(3); const r = await O.loseSanity(a); assert.equal(r.permanent, 3); assert.equal(a.system.abilities.sab.value, 7);
  });
  test("se recupera 1 por descanso y todo con sanar", async () => {
    const a = mk(10, 2); await O.restoreSanity(a, 1); assert.equal(O.sanityOf(a).value, 3); await O.restoreSanity(a, null); assert.equal(O.sanityOf(a).value, 10);
  });
});

test.describe("Lucha de masas", () => {
  test("puntuación de batalla (tabla de calidad)", () => {
    assert.equal(B.battleScore("pobre"), 10); assert.equal(B.battleScore("normal", ["mount20", "move10"]), 91); assert.equal(B.battleScore("elite", ["fly1"]), 154);
  });
  test("nivel de ejército por dados de golpe", () => {
    assert.deepEqual([0.5, 1, 2, 3, 4, 6, 8, 10].map(B.levelFromHD), ["pobre", "novato", "inexperto", "correcto", "normal", "bueno", "excelente", "elite"]);
  });
  test("superioridad numérica", () => {
    assert.deepEqual([[100, 100], [150, 100], [200, 100], [300, 100], [1100, 100], [5100, 100]].map(([a, b]) => B.ratioPV(a, b)), [0, 15, 30, 45, 110, 160]);
  });
  test("tácticas enfrentadas: no se traba combate", () => {
    const r = B.resolveBattle({ level: "normal", size: 100, tactic: "mantener" }, { level: "normal", size: 100, tactic: "retirada" }); assert.equal(r.noCombat, true);
  });
  test("resultado: gana el de mayor puntuación y la diferencia da las bajas", () => {
    const A = { level: "normal", size: 100, tactic: "avance", quality: [], factors: [] }, Bb = { level: "pobre", size: 100, tactic: "avance", quality: [], factors: [] };
    const r = B.resolveBattle(A, Bb, [50, 50]);
    assert.equal(r.winner, "A"); assert.equal(r.diff, 75);     // 75 vs 10 + 10 por calidad superior en dos escalones
    assert.equal(r.win.bajas, 30 + 10); assert.equal(r.lose.situacion, "Retirada 5"); // +10 % bajas por Avance contra Avance
  });
  test("mantener posición limita la diferencia a 50", () => {
    assert.equal(B.resultFor(120, { winnerTactic: "mantener" })[0], 50);
  });
  test("enclave fortificado: cuenta ×4, mitad de bajas y no se retira", () => {
    const A = { level: "normal", size: 100, tactic: "ataque", quality: [], factors: [] }, F = { level: "normal", size: 100, tactic: "mantener", fortified: true, quality: [], factors: ["fort"] };
    const r = B.resolveBattle(A, F, [1, 100]);
    assert.equal(r.winner, "B");
    const row = B.resultFor(r.diff, { winnerTactic: "mantener" }); assert.equal(r.win.bajas, row[1] / 2);   // mitad de las bajas por la fortificación
  });
  test("tarjeta en el chat", async () => {
    await B.postBattle({ name: "Marcus", level: "elite", size: 200, tactic: "mantener", quality: [], factors: [] }, { name: "Orcos", level: "novato", size: 2000, tactic: "ataque", quality: [], factors: [] }, [10, 10]);
    assert.match(last().content, /Marcus/);
  });
});
