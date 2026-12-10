/* Registro y resumen de sesión del Director: enemigos derrotados, PX, botín, dinero y niveles */
import { card, ICONS } from "./chat.mjs";
import { LOOT_TYPES, newLog, push, snapshot, diffSnapshot, summarize, summaryHtml, formatCopper } from "./session-log.mjs";
const ID = "marca-del-este", L = k => game.i18n.localize(k);

export const getLog = () => { const l = game.settings.get(ID, "sessionLog"); return l?.events ? l : newLog(); };
const isRecorder = () => game.users.activeGM?.isSelf === true;   // solo el Director activo anota (así no se duplican los sucesos)
let queue = Promise.resolve();
const record = ev => (queue = queue.then(() => game.settings.set(ID, "sessionLog", push(getLog(), { t: Date.now(), ...ev }))).catch(e => console.error("La Marca del Este | registro de sesión", e)));

const cache = new Map(), dead = new Set();
const snap = a => snapshot({ xp: a.system.details?.xp?.value, level: a.system.details?.level, money: a.system.money });
const coinsOf = () => CONFIG.MARCA.variant.coins;

export function registerSessionHooks() {
  Hooks.once("ready", () => { for (const a of game.actors) if (a.type === "character") cache.set(a.id, snap(a));
    for (const e of getLog().events) if (e.type === "kill" && e.uuid) dead.add(e.uuid); });
  Hooks.on("createActor", a => { if (a.type === "character") cache.set(a.id, snap(a)); });
  Hooks.on("deleteActor", a => cache.delete(a.id));
  Hooks.on("updateActor", (actor, changes) => {
    if (actor.type === "character") {   // PX, nivel y dinero: se comparan con la última foto
      const prev = cache.get(actor.id), next = snap(actor); cache.set(actor.id, next);
      if (!isRecorder()) return;
      for (const ev of diffSnapshot(prev, next, { actor: actor.name, id: actor.id, coins: coinsOf() })) record(ev);
    } else if (actor.type === "npc" && isRecorder() && foundry.utils.getProperty(changes, "system.hp.value") !== undefined) {
      const hp = actor.system.hp.value, key = actor.uuid;
      if (hp > 0) return void dead.delete(key);
      if (dead.has(key) || ["hireling", "companion", "mount"].includes(actor.system.role)) return;   // los ayudantes que caen no cuentan como enemigos
      dead.add(key);
      record({ type: "kill", name: actor.name, uuid: key, xp: Number(actor.system.xp) || 0 });
    }
  });
  Hooks.on("createItem", item => {
    const a = item.parent;
    if (!isRecorder() || !a || a.type !== "character" || !LOOT_TYPES.includes(item.type)) return;
    if (Date.now() - (a._stats?.createdTime ?? 0) < 8000) return;   // objetos de un personaje recién creado o importado
    record({ type: "item", actor: a.name, id: a.id, name: item.name, qty: Math.max(1, Number(item.system.quantity) || 1) });
  });
}

const dateOf = t => new Date(t).toLocaleString(game.i18n.lang || "es", { dateStyle: "short", timeStyle: "short" });
const texts = () => ({ xp: L("MARCA.XP"), level: L("MARCA.Level"), items: L("MARCA.Session.Items"), foes: L("MARCA.Session.Foes"), chars: L("MARCA.Session.Chars") });
export const currentSummary = () => summarize(getLog());

function buildSummary(s) {
  const coins = coinsOf(), mins = Math.max(1, Math.round((s.end - s.start) / 60000)), dur = mins >= 60 ? `${Math.floor(mins / 60)} h ${mins % 60} min` : `${mins} min`;
  return { title: L("MARCA.Session.Title"), subtitle: `${dateOf(s.start)} · ${dur}`, icon: ICONS.note, cls: "session-summary",
    rows: [[L("MARCA.Session.Defeated"), String(s.killCount)], [L("MARCA.Session.FoeXP"), String(s.foeXP)], [L("MARCA.Session.XPShared"), String(s.xpAwarded)],
      [L("MARCA.Session.Loot"), String(s.itemCount)], [L("MARCA.Session.MoneyIn"), s.gain ? "+" + formatCopper(s.gain, coins) : "—"],
      ...(s.spent ? [[L("MARCA.Session.MoneyOut"), "−" + formatCopper(s.spent, coins)]] : [])],
    outcome: s.pendingXP ? { type: "info", label: game.i18n.format("MARCA.Session.PendingXP", { n: s.pendingXP }) } : undefined,
    body: summaryHtml(s, coins, texts()) };
}
/** Publica el resumen en el chat (a todos) o solo para el Director */
export async function postSummary({ whisper = false } = {}) {
  const s = currentSummary();
  if (s.empty) return ui.notifications.info(L("MARCA.Session.Empty"));
  const opts = buildSummary(s);
  if (!whisper) return card(opts);
  const { buildCard } = await import("./chat.mjs");
  return ChatMessage.implementation.create({ content: buildCard(opts), whisper: ChatMessage.getWhisperRecipients("GM").map(u => u.id), flags: { [ID]: { theme: CONFIG.MARCA.variant.theme } } });
}
/** Guarda el resumen como entrada de diario */
export async function summaryToJournal() {
  const s = currentSummary();
  if (s.empty) return ui.notifications.info(L("MARCA.Session.Empty"));
  const coins = coinsOf(), head = [[L("MARCA.Session.Defeated"), s.killCount], [L("MARCA.Session.FoeXP"), s.foeXP], [L("MARCA.Session.XPShared"), s.xpAwarded],
    [L("MARCA.Session.Loot"), s.itemCount], [L("MARCA.Session.MoneyIn"), s.gain ? "+" + formatCopper(s.gain, coins) : "—"]];
  const html = `<ul>${head.map(([k, v]) => `<li><b>${k}:</b> ${v}</li>`).join("")}</ul>` + summaryHtml(s, coins, texts());
  const doc = await JournalEntry.create({ name: `${L("MARCA.Session.Title")} · ${dateOf(s.start)}`, pages: [{ name: L("MARCA.Session.Title"), type: "text", text: { content: html, format: 1 } }] });
  ui.notifications.info(game.i18n.format("MARCA.Session.Saved", { name: doc.name }));
  return doc;
}
/** Empieza una sesión nueva (borra el registro). */
export async function resetSession({ confirm = true } = {}) {
  if (confirm && !(await foundry.applications.api.DialogV2.confirm({ window: { title: L("MARCA.Session.New") }, content: `<p>${L("MARCA.Session.NewConfirm")}</p>`, rejectClose: false, modal: true }))) return false;
  dead.clear();
  await game.settings.set(ID, "sessionLog", newLog());
  return true;
}
