import "./i18n-simulado.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import { install, makeActor, item, queue, messages, last, outcome, useVariant, settings, dialogs } from "./harness.mjs";
install();
globalThis.Actor = class {}; globalThis.Item = class {};
const { osr, d20 } = await import("../module/rules.mjs");
const { MarcaActor } = await import("../module/documents.mjs");
const fx = (...ids) => ids.map(id => ({ disabled: false, statuses: new Set([id]) }));
const target = (ac, ...st) => { globalThis.__target = { actor: { system: { ac: { value: ac } }, effects: fx(...st) } }; };
const sword = item("weapon", { ranged: false, bonus: 0, damage: "1d8", name: "Espada" });
const mk = (variant, st = [], ab = {}) => {
  useVariant(variant); const { actor, sys } = makeActor({ abilities: ab }); sys.class1 = null; sys.class2 = null; sys.speciesItem = null; actor.items = []; actor.effects = fx(...st);
  (variant === "aventuras" ? osr : d20).prepare(sys, actor); return actor;
};
test.beforeEach(() => { messages.length = 0; queue.dice.length = 0; dialogs.next.length = 0; settings.critRule = true; });

test("Aventuras: atacante ciego −4", async () => {
  const a = mk("aventuras", ["ciego"]); a.system.thac0Eff = 19; target(9);
  queue.dice.push(10); await osr.rollAttack(a, sword); assert.equal(outcome(), "fail");     // 10−4=6 < 10
  queue.dice.push(14); await osr.rollAttack(a, sword); assert.equal(outcome(), "success");  // 14−4=10 ≥ 19−9
});
test("Aventuras: cargar da +2 al ataque y empeora la CA en 4", async () => {
  const a = mk("aventuras", ["carga"]); assert.equal(a.system.ac.value, 9 + 4);
  a.system.thac0Eff = 19; target(9); queue.dice.push(8); await osr.rollAttack(a, sword); assert.equal(outcome(), "success");   // 8+2=10 ≥ 19−9
  queue.dice.push(7); await osr.rollAttack(a, sword); assert.equal(outcome(), "fail");
});
test("Crónicas: defensiva = −4 al ataque y +2 a la CA", async () => {
  const a = mk("cronicas", ["defensiva"]); assert.equal(a.system.ac.value, 12);
  a.system.ba = 0; target(10); queue.dice.push(13); await d20.rollAttack(a, sword); assert.equal(outcome(), "fail");     // 13−4=9 < 10
  queue.dice.push(14); await d20.rollAttack(a, sword); assert.equal(outcome(), "success");
});
test("Crónicas: defensor postrado +5, indefenso +10 (no se acumulan), aturdido +2", async () => {
  const a = mk("cronicas"); a.system.ba = 0;
  target(15, "postrado"); queue.dice.push(10); await d20.rollAttack(a, sword); assert.equal(outcome(), "success");              // 10+5=15
  target(15, "postrado", "indefenso"); queue.dice.push(5); await d20.rollAttack(a, sword); assert.equal(outcome(), "success");   // 5+10=15 (no 5+5+10)
  target(15, "postrado", "indefenso"); queue.dice.push(4); await d20.rollAttack(a, sword); assert.equal(outcome(), "fail");
  target(15, "aturdido"); queue.dice.push(13); await d20.rollAttack(a, sword); assert.equal(outcome(), "success");              // 13+2
});
test("Crónicas: paralizado cuenta como indefenso; invisible −10; atacante ciego −10", async () => {
  const a = mk("cronicas"); a.system.ba = 0;
  target(15, "paralizado"); queue.dice.push(5); await d20.rollAttack(a, sword); assert.equal(outcome(), "success");
  target(10, "invisible"); queue.dice.push(19); await d20.rollAttack(a, sword); assert.equal(outcome(), "fail");              // 19−10=9 < 10
  const b = mk("cronicas", ["ciego"]); b.system.ba = 0; target(10); queue.dice.push(19); await d20.rollAttack(b, sword); assert.equal(outcome(), "fail");
});
test("apuntar: +4 (+8 con ballesta) y se consume al atacar", async () => {
  let removed = 0;
  const a = mk("cronicas", ["apuntando"]); a.system.ba = 0; a.toggleStatusEffect = async () => { removed++; };
  const arco = item("weapon", { ranged: true, bonus: 0, damage: "1d6", name: "Arco corto" }), bal = item("weapon", { ranged: true, bonus: 0, damage: "1d8", name: "Ballesta ligera" });
  target(14); queue.dice.push(10); await d20.rollAttack(a, arco); assert.equal(outcome(), "success"); assert.equal(removed, 1);   // 10+4
  queue.dice.push(6); await d20.rollAttack(a, bal); assert.equal(outcome(), "success");                                       // 6+8
});
test("daño atenuado: deja a 0 PG y no mata ni desangra", async () => {
  const upd = []; const act = Object.assign(new MarcaActor(), { system: { hp: { value: 3, max: 10, deathAt: -10 } }, update: async d => upd.push(d) });
  await act.applyDamage(8, { nonlethal: true }); assert.equal(upd.at(-1)["system.hp.value"], 0);
  act.system.hp.value = -2; await act.applyDamage(5, { nonlethal: true }); assert.equal(upd.at(-1)["system.hp.value"], -2);  // ya inconsciente: no baja más
  act.system.hp.value = 3; await act.applyDamage(8); assert.equal(upd.at(-1)["system.hp.value"], -5);                           // daño normal sí
});

test("registerStatuses funciona con CONFIG.statusEffects como array (v13) y como objeto por id (v14)", async () => {
  const S = await import("../module/status.mjs");
  const core = [{ id: "dead", name: "x", img: "a.svg" }, { id: "unconscious", name: "y", img: "b.svg" }, { id: "burning", name: "z", img: "c.svg" }];
  CONFIG.statusEffects = core.map(s => ({ ...s })); S.registerStatuses();
  assert.ok(Array.isArray(CONFIG.statusEffects)); assert.equal(S.statusList().length, 2 + S.STATUS_IDS.length);
  CONFIG.statusEffects = Object.fromEntries(core.map(({ id, ...r }) => [id, r])); S.registerStatuses();
  assert.ok(!Array.isArray(CONFIG.statusEffects)); assert.ok(CONFIG.statusEffects.ciego && CONFIG.statusEffects.dead && !CONFIG.statusEffects.burning);
  const ids = S.statusList().map(s => s.id); assert.ok(ids.includes("ciego") && ids.includes("unconscious") && ids.length === 2 + S.STATUS_IDS.length);
  CONFIG.statusEffects = [];
});

for (const [variant, engine] of [["aventuras", osr], ["cronicas", d20]]) {
  test(`${variant}: flujo del ataque con arma (solo ataque / daño al impactar / siempre)`, async () => {
    const run = async (mode, atk, ac) => {
      settings.attackFlow = mode; messages.length = 0; queue.dice.length = 0; queue.dice.push(atk, 5);
      const a = mk(variant); target(ac); await engine.rollAttack(a, sword); return messages.length;
    };
    assert.equal(await run("attackOnly", 18, 5), 1);
    assert.equal(await run("always", 2, 5), 2);
    assert.equal(await run("onHit", 18, variant === "aventuras" ? 9 : 5), 2);   // impacta: ataque + daño
    assert.equal(await run("onHit", 3, variant === "aventuras" ? 0 : 25), 1);   // falla: solo ataque
    delete settings.attackFlow;
  });
}
test("Aventuras: CA ascendente es 19 − CA descendente y no cambia la tirada", () => {
  settings.acMode = "asc"; const a = mk("aventuras");
  assert.equal(a.system.ac.value, 9); assert.equal(a.system.acShown, 10); assert.equal(a.system.ascAC, true);
  settings.acMode = "desc"; const b = mk("aventuras"); assert.equal(b.system.acShown, 9); delete settings.acMode;
});

test("daño automático al objetivo, salvo tras un fallo", async () => {
  settings.autoDamage = true;
  const hits = [];
  const run = async (mode, atk, ac) => {
    settings.attackFlow = mode; messages.length = 0; queue.dice.length = 0; queue.dice.push(atk, 5); hits.length = 0;
    const a = mk("aventuras"); target(ac);
    globalThis.__target.actor.isOwner = true; globalThis.__target.actor.applyDamage = async n => { hits.push(n); };
    await osr.rollAttack(a, sword); return hits.length;
  };
  assert.equal(await run("always", 18, 5), 1);     // impacta: se descuenta
  assert.equal(await run("always", 2, 5), 0);      // falla: no se descuenta aunque se tire el daño
  settings.autoDamage = false; assert.equal(await run("always", 18, 5), 0);
  delete settings.attackFlow; delete settings.autoDamage;
});

test("bando por defecto", async () => {
  globalThis.Combat ??= class {};
  const { defaultSide } = await import("../module/combat.mjs");
  assert.equal(defaultSide({ type: "character" }, -1), "pc");
  assert.equal(defaultSide({ type: "npc", system: { role: "mount" } }, -1), "pc");
  assert.equal(defaultSide({ type: "npc", system: {} }, -1), "foe");
  assert.equal(defaultSide({ type: "npc", system: {} }, 0), "other");
  assert.equal(defaultSide({ type: "npc", system: {} }, 1), "pc");
});
