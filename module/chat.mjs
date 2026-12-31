/* Tarjetas de chat con el estilo de la hoja y del juego activo */
import { resolveTargets, applyTo } from "./damage.mjs";
import { aplicarModo } from "./compat.mjs";
const L = k => game.i18n.localize(k);
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const sgn = n => (n < 0 ? "−" : "+") + Math.abs(n);

export const ICONS = { check: "check", save: "save", attack: "attack", damage: "damage", spell: "spell", item: "item", heal: "heal", rest: "rest", coins: "coins",
  level: "levelup", init: "init", hp: "hp", reaction: "reaction", distance: "distance", surprise: "surprise", note: "note" };

/* Dados sueltos + modificador + total */
export function diceLine(roll) {
  const chips = []; let sum = 0;
  for (const d of roll.dice) for (const r of d.results) {
    const live = r.active !== false && !r.discarded;
    const cls = ["die", `d${d.faces}`];
    if (!live) cls.push("dropped");
    else { sum += r.result; if (r.result === d.faces) cls.push("max"); else if (r.result === 1) cls.push("min"); }
    chips.push(`<span class="${cls.join(" ")}">${r.result}</span>`);
  }
  const mod = roll.total - sum;
  if (mod) chips.push(`<span class="mod">${sgn(mod)}</span>`);
  return `<div class="dice-line"><div class="chips">${chips.join("")}</div><span class="eq">=</span><b class="total">${roll.total}</b></div>
    <div class="formula">${esc(roll.formula)}</div>`;
}

/* Construye el HTML de una tarjeta */
export function buildCard({ actor, item, title, subtitle, icon = ICONS.note, roll, rows = [], outcome, body, buttons = [], theme, cls = "" } = {}) {
  const th = theme ?? CONFIG.MARCA.variant.theme;
  const img = item?.img ?? actor?.img;
  const out = outcome ? `<div class="outcome ${outcome.type ?? "info"}">${esc(outcome.label)}</div>` : "";
  const rws = rows.length ? `<ul class="rows">${rows.map(([k, v]) => `<li><span>${esc(k)}</span><b>${esc(v)}</b></li>`).join("")}</ul>` : "";
  const btn = buttons.length ? `<div class="actions">${buttons.map(b => `<button type="button" data-marca="${b.action}" data-amount="${b.amount ?? ""}"${Object.entries(b.data ?? {}).map(([k, v]) => ` data-${k}="${esc(v)}"`).join("")}><i class="gi gi-${b.icon}"></i> ${esc(b.label)}</button>`).join("")}</div>` : "";
  return `<div class="marca-card th-${th} ${outcome?.type ?? ""} ${cls}">
    <header>${img ? `<img src="${img}" alt="">` : ""}<div class="head-text"><h4>${esc(title)}</h4>${subtitle ? `<small>${esc(subtitle)}</small>` : ""}</div><i class="kind gi gi-${icon}"></i></header>
    ${roll ? diceLine(roll) : ""}${out}${rws}${body ? `<div class="body">${body}</div>` : ""}${btn}</div>`;
}

/* Crea el mensaje; si hay tirada, la adjunta para que Dice So Nice la anime */
export function card(opts) {
  const { actor, roll } = opts;
  const tg = (opts.targets ?? []).filter(t => t.actor);
  if (tg.length) opts = { ...opts, rows: [[L("MARCA.Chat.TargetName"), tg.map(t => t.name).join(", ")], ...(opts.rows ?? [])] };
  const data = { content: buildCard(opts), flags: { "marca-del-este": { theme: CONFIG.MARCA.variant.theme, outcome: opts.outcome?.type ?? null, targets: tg.map(t => t.document?.uuid).filter(Boolean) } } };
  if (CONFIG.MARCA.messageMode) aplicarModo(data, CONFIG.MARCA.messageMode);
  if (actor) data.speaker = ChatMessage.getSpeaker({ actor });
  if (roll) { data.rolls = [roll]; data.sound = CONFIG.sounds.dice; }
  return ChatMessage.implementation.create(data);
}

/** Tirada de salvación pedida desde una tarjeta: clave de salvación (Aventuras) o característica (Crónicas) */
async function saveFor(actor, key) {
  const E = CONFIG.MARCA.engine;
  return CONFIG.MARCA.saves.includes(key) ? E.rollSave(actor, key) : E.rollAbility(actor, key);
}
/** Botones de aplicar daño: normal, mitad y atenuado */
export const damageButtons = total => !game.settings.get("marca-del-este", "chatButtons") ? [] : [
  { action: "damage", amount: total, icon: "damage", label: L("MARCA.Chat.ApplyDamage") },
  { action: "half", amount: total, icon: "damage", label: L("MARCA.Chat.HalfDamage") },
  { action: "nonlethal", amount: total, icon: "rest", label: L("MARCA.Chat.NonLethal") }];
export const healButton = total => !game.settings.get("marca-del-este", "chatButtons") ? null : ({ action: "heal", amount: total, icon: "heal", label: L("MARCA.Chat.ApplyHeal") });
/** Botón de salvación según el texto del conjuro. Aventuras: TS contra conjuros; Crónicas: «DES mitad», «INT niega»… */
export function saveButton(spell) {
  if (!game.settings.get("marca-del-este", "chatButtons")) return null;
  const t = spell.system.save ?? "";
  if (!t || /^(no|ninguna)/i.test(t)) return null;
  if (CONFIG.MARCA.variant.like === "osr") return /TS|salvaci/i.test(t) ? { action: "save", icon: "save", label: L("MARCA.Chat.RollSave"), data: { key: CONFIG.MARCA.saves.at(-1) } } : null;
  const m = t.match(/\b(FUE|DES|CON|INT|SAB|CAR)\b/);
  return m ? { action: "save", icon: "save", label: `${L("MARCA.Chat.RollSave")} (${m[1]})`, data: { key: m[1].toLowerCase() } } : null;
}

export function registerChatHooks() {
  Hooks.on("renderChatMessageHTML", (msg, html) => {
    if (!html.querySelector(".marca-card")) return;
    html.classList.add("marca-msg");
    html.querySelectorAll("button[data-marca]").forEach(b => b.addEventListener("click", async ev => {
      ev.preventDefault();
      const mode = b.dataset.marca, amount = Number(b.dataset.amount);
      if (mode === "undo") {
        const actor = await fromUuid(b.dataset.actor);
        if (!actor?.isOwner) return ui.notifications.warn(game.i18n.format("MARCA.Chat.NoPermission", { name: actor?.name ?? "?" }));
        b.disabled = true;
        return actor.update({ "system.hp.value": Number(b.dataset.hp) });
      }
      if (mode === "table") return (await fromUuid(b.dataset.uuid))?.draw();
      const list = await resolveTargets(msg, mode);
      if (!list.length) return ui.notifications.warn(L("MARCA.Chat.NoTargets"));
      for (const t of list) {
        if (mode === "save") { if (t.actor.isOwner) await saveFor(t.actor, b.dataset.key); else ui.notifications.warn(game.i18n.format("MARCA.Chat.NoPermission", { name: t.name })); }
        else await applyTo(t.actor, mode, amount);
      }
    }));
  });
  // La tirada de iniciativa del combate se muestra con el mismo estilo
  Hooks.on("preCreateChatMessage", msg => {
    if (!msg.flags?.core?.initiativeRoll) return;
    const roll = msg.rolls?.[0]; if (!roll) return;
    const actor = ChatMessage.getSpeakerActor(msg.speaker);
    msg.updateSource({ flavor: "", content: buildCard({ actor, title: L("MARCA.Initiative"), subtitle: L("MARCA.Chat.InCombat"), icon: ICONS.init, roll }),
      flags: { "marca-del-este": { theme: CONFIG.MARCA.variant.theme } } });
  });
}

/* Iniciativa: con combate activo usa el combate; sin él, tira igualmente en el chat */
export async function rollInitiative(actor) {
  if (game.combat) return actor.rollInitiative({ createCombatants: true });
  const roll = await new Roll(CONFIG.Combat.initiative.formula, actor.getRollData()).evaluate();
  return card({ actor, title: L("MARCA.Initiative"), subtitle: L("MARCA.Chat.NoCombat"), icon: ICONS.init, roll });
}
