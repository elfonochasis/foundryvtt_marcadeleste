/* Herramientas del Director: hoja de grupo, exploración, tiradas de grupo y generadores */
import * as M from "./macros.mjs";
import { card, ICONS, buildCard } from "./chat.mjs";
import { aplicarModo } from "./compat.mjs";
import { assignSelected, SIDES } from "./combat.mjs";
import { askNumber } from "./rules.mjs";
import { splitAmount } from "./util.mjs";
import { EXPLORATION } from "./manual.mjs";
import * as S from "./session.mjs";
import { formatCopper } from "./session-log.mjs";
const { HandlebarsApplicationMixin, ApplicationV2, DialogV2 } = foundry.applications.api;
const L = k => game.i18n.localize(k);
const ID = "marca-del-este";

export const party = () => game.actors.filter(a => a.type === "character" && a.hasPlayerOwner);
const getExp = () => foundry.utils.mergeObject({ turns: 0, light: 0, lightName: "", every: 2, since: 0 }, game.settings.get(ID, "exploration") ?? {});
const setExp = v => game.settings.set(ID, "exploration", v);

const opt = k => game.settings.get(ID, k);
const tkEngine = () => EXPLORATION[CONFIG.MARCA.variant.like];
export async function advanceTurn(n = 1) {
  const X = tkEngine();
  for (let i = 0; i < n; i++) {
    const e = getExp(); e.turns++; e.since++;
    const notes = [];
    if (e.light > 0) { e.light--; if (e.light === 0) notes.push(game.i18n.format("MARCA.Tk.LightOut", { name: e.lightName || L("MARCA.Tk.Light") })); }
    const every = opt("wanderingEvery");   // el manual deja la frecuencia al Narrador: solo se recuerda cada N turnos (0 = nunca)
    if (every > 0 && e.since >= every) { e.since = 0; notes.push(L("MARCA.Tk.WanderingReminder")); }
    await setExp(e);
    if (game.time?.advance) await game.time.advance(X.turnSeconds);
    await card({ title: L("MARCA.Tk.Turn"), subtitle: `${L("MARCA.Tk.TurnN")} ${e.turns}`, icon: ICONS.distance,
      rows: [...(e.light > 0 ? [[e.lightName || L("MARCA.Tk.Light"), `${e.light} ${L("MARCA.Tk.TurnsLeft")}`]] : [])],
      outcome: notes.length ? { type: "info", label: notes.join(" · ") } : undefined });
  }
}
export async function lightSource(name, turns) { const e = getExp(); e.light = turns; e.lightName = name; await setExp(e); }
/** Enciende una antorcha o una linterna con la duración del manual (para macros). */
export async function light(kind = "torch") { const X = tkEngine(); return lightSource(L(kind === "lantern" ? "MARCA.Tk.Lantern" : "MARCA.Tk.Torch"), kind === "lantern" ? X.lantern : X.torch); }

/** Tirada de grupo: cada actor tira su salvación (Aventuras) o prueba (Crónicas) */
export async function groupRoll(actors, kind, key, { secret = false } = {}) {
  const E = CONFIG.MARCA.engine, rows = [], title = kind === "save" ? L("MARCA.Saves." + key) : L("MARCA.Abilities." + key);
  CONFIG.MARCA.messageMode = secret ? "gm" : null;
  try {
    for (const a of actors) {
      const msg = await (kind === "save" ? E.rollSave(a, key) : E.rollAbility(a, key));
      const out = msg?.flags?.["marca-del-este"]?.outcome, total = msg?.rolls?.[0]?.total;
      if (msg) rows.push([a.name, `${total ?? "—"} ${out === "success" ? "✔" : out === "fail" ? "✘" : ""}`]);
    }
  } finally { CONFIG.MARCA.messageMode = null; }
  if (!rows.length) return;
  const ok = rows.filter(r => r[1].includes("✔")).length;
  const data = { content: buildCard({ title: L("MARCA.Tk.GroupSummary"), subtitle: title, icon: ICONS.save, rows, outcome: { type: "info", label: `${ok} / ${rows.length} ✔` } }) };
  if (secret) aplicarModo(data, "gm");
  return ChatMessage.implementation.create(data);
}

const norm = x => String(x ?? "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/\s+/g, " ").trim();
/** Tira en una tabla y crea los objetos obtenidos (de los compendios, o gemas/joyas/arte con su valor) en el actor indicado (o en el mundo) */
export async function drawAndCreate(table, actor) {
  const draw = await table.draw({ displayChat: true }), made = [];
  const index = new Map();
  for (const pack of game.packs.filter(p => p.documentName === "Item")) for (const e of await pack.getIndex({ fields: ["system.ruleset"] })) {
    if (e.system?.ruleset && e.system.ruleset !== CONFIG.MARCA.variantKey) continue;
    if (!index.has(norm(e.name))) index.set(norm(e.name), e.uuid);
  }
  for (const r of draw.results) {
    const text = (r.name || r.text || "").trim(), m = text.match(/^(.*?)\s*\((\d+)\s*mo\)\s*$/i), name = (m ? m[1] : text).trim();
    let data = null;
    const uuid = index.get(norm(name)) ?? index.get(norm(text));
    if (uuid) data = (await fromUuid(uuid))?.toObject();
    else if (m) data = { name: text, type: "equipment", img: "icons/svg/item-bag.svg", system: { ruleset: CONFIG.MARCA.variantKey, cost: Number(m[2]), quantity: 1 } };
    if (!data) continue;
    delete data._id; made.push(data);
  }
  if (!made.length) { ui.notifications.info(L("MARCA.Tk.NothingToCreate")); return []; }
  const created = actor ? await actor.createEmbeddedDocuments("Item", made) : await Item.createDocuments(made);
  await card({ title: L("MARCA.Tk.Created"), subtitle: actor?.name ?? L("MARCA.World"), icon: ICONS.item, body: `<ul>${created.map(i => `<li>${i.name}</li>`).join("")}</ul>` });
  return created;
}

class Toolkit extends HandlebarsApplicationMixin(ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "marca-toolkit", classes: ["marca", "toolkit"], position: { width: 560, height: "auto" }, window: { title: "MARCA.Tk.Title", resizable: true },
    actions: {
      giveXP: async function () { return this.#share("xp"); },
      giveCoins: async function () { return this.#share("coins"); },
      restAll: async function () { for (const a of party()) await M.applyRest(a, {}); },
      turn: async function () { await advanceTurn(1); this.render(); },
      turn6: async function () { await advanceTurn(CONFIG.MARCA.variant.like === "osr" ? 6 : 60); this.render(); },
      torch: async function () { await lightSource(L("MARCA.Tk.Torch"), tkEngine().torch); this.render(); },
      lantern: async function () { await lightSource(L("MARCA.Tk.Lantern"), tkEngine().lantern); this.render(); },
      resetExp: async function () { await setExp({ turns: 0, light: 0, lightName: "", every: getExp().every, since: 0 }); this.render(); },
      groupRoll: async function () {
        const f = this.element, v = f.querySelector("[name=roll]").value, [kind, key] = v.split(":");
        const sel = canvas.tokens?.controlled.map(t => t.actor).filter(Boolean), actors = sel?.length ? sel : party();
        return groupRoll(actors, kind, key, { secret: f.querySelector("[name=secret]").checked });
      },
      drawTable: async function () { const t = await fromUuid(this.element.querySelector("[name=table]").value); return t?.draw(); },
      drawCreate: async function () {
        const t = await fromUuid(this.element.querySelector("[name=table]").value), id = this.element.querySelector("[name=target]").value;
        return t && drawAndCreate(t, id ? game.actors.get(id) : null);
      },
      encounterReaction: async function () {
        const adj = CONFIG.MARCA.variant.like === "osr" ? await askNumber(L("MARCA.Reaction"), L("MARCA.Man.ReactionAdj"), 0) : 0;
        if (adj !== null) return M.encounterReaction(adj);
      },
      sessionPost: async function () { await S.postSummary(); },
      sessionWhisper: async function () { await S.postSummary({ whisper: true }); },
      sessionJournal: async function () { await S.summaryToJournal(); },
      sessionNew: async function () { if (await S.resetSession()) this.render(); },
      sessionFill: function () { const n = S.currentSummary().pendingXP; if (n > 0) this.element.querySelector("[name=xp]").value = n; },
      sessionRefresh: function () { this.render(); },
      setSide: function (e, t) { return assignSelected(t.dataset.side); },
      openActor: function (e, t) { return game.actors.get(t.dataset.id)?.sheet.render({ force: true }); }
    }
  };
  static PARTS = { body: { template: "systems/marca-del-este/templates/toolkit/toolkit.hbs" } };
  async #share(what) {
    const sel = [...this.element.querySelectorAll("input.pick:checked")].map(i => game.actors.get(i.value)).filter(Boolean);
    const n = Number(this.element.querySelector(`[name=${what}]`).value);
    if (!sel.length || !(n > 0)) return ui.notifications.warn(L("MARCA.Tk.PickMembers"));
    const parts = splitAmount(Math.round(n), sel.length);
    for (const [i, a] of sel.entries()) {
      if (what === "xp") await M.awardXP(a, parts[i]);
      else await a.addCoins(this.element.querySelector("[name=coin]").value, parts[i]);
    }
    await card({ title: L(what === "xp" ? "MARCA.Tk.XPShared" : "MARCA.Tk.LootShared"), icon: ICONS.coins, rows: sel.map((a, i) => [a.name, `+${parts[i]}`]) });
  }
  async _prepareContext() {
    const v = CONFIG.MARCA.variant, osr = v.like === "osr", e = getExp();
    const tables = [];
    for (const p of game.packs.filter(p => p.documentName === "RollTable" && p.metadata.name.startsWith(CONFIG.MARCA.variantKey))) for (const x of await p.getIndex()) tables.push({ uuid: x.uuid, name: x.name });
    tables.sort((a, b) => a.name.localeCompare(b.name, "es"));
    const ss = S.currentSummary(), coins = v.coins;
    return {
      session: { ...ss, money: ss.gain ? "+" + formatCopper(ss.gain, coins) : "—", since: new Date(ss.start).toLocaleString(game.i18n.lang || "es", { dateStyle: "short", timeStyle: "short" }) },
      members: party().map(a => ({ id: a.id, name: a.name, img: a.img, hp: a.system.hp.value, max: a.system.hp.max, ac: a.system.acShown ?? a.system.ac?.value, xp: a.system.details.xp.value,
        gold: a.system.wealth?.gold ?? 0, cls: a.system.class1?.name ?? "" })),
      sides: SIDES.map(k => ({ key: k, label: L(`MARCA.Side.${k}`) })), coins: v.coins, exp: e, tables, isOSR: osr,
      rolls: osr ? CONFIG.MARCA.saves.map(k => ({ v: `save:${k}`, label: L("MARCA.Saves." + k) })) : CONFIG.MARCA.abilities.map(k => ({ v: `check:${k}`, label: L("MARCA.Abilities." + k) }))
    };
  }
}
let app = null;
export const openToolkit = () => { if (!game.user.isGM) return ui.notifications.warn(L("MARCA.Tk.GMOnly")); (app ??= new Toolkit()).render({ force: true }); return app; };
