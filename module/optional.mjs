/* Reglas opcionales de la Caja Verde: experiencia (cap. 4) y cordura (cap. 4). Se activan en los ajustes. */
import { card, ICONS } from "./chat.mjs";
const ID = "marca-del-este";
const L = k => game.i18n.localize(k);
const opt = k => { try { return game.settings.get(ID, k); } catch { return false; } };

/* ---------- Experiencia ---------- */
export const xpRulesOn = () => opt("xpRules");
/** Porcentaje sobre los PX de la partida según la característica principal más alta (tabla del manual). */
export function xpPrimeMod(sys) {
  const A = sys.abilities ?? {}, p = Object.entries(A).filter(([, a]) => a.primary).map(([, a]) => a.value);
  if (!p.length) return 0;
  const v = Math.max(...p);
  return v <= 6 ? -20 : v <= 8 ? -10 : v <= 12 ? 0 : v <= 14 ? 5 : 10;
}
/** PX base para el siguiente nivel (sirve de base para la recompensa de interpretación: 1/20). */
export const roleplayXP = sys => Math.floor((sys.xpNext || sys.details?.xp?.next || 0) / 20);
/** Aplica el modificador del manual a una cantidad de PX (solo si la regla está activa). */
export function xpAdjust(actor, amount) {
  if (!xpRulesOn() || amount <= 0) return amount;
  return Math.round(amount * (1 + xpPrimeMod(actor.system) / 100));
}
/** Cada ayudante o mercenario cuenta como medio aventurero al repartir PX. */
export const partyShares = (pcs, npcs = 0) => pcs + npcs / 2;
/** Recompensas sugeridas del manual (PX por defecto; rangos en la etiqueta). */
export const REWARDS = [
  { key: "idea", xp: 50, label: "MARCA.XPRules.idea" }, { key: "ideaSave", xp: 100, label: "MARCA.XPRules.ideaSave" },
  { key: "skill", xp: 100, label: "MARCA.XPRules.skill" }, { key: "roleplay", xp: null, label: "MARCA.XPRules.roleplay" },
  { key: "raised", xp: 1000, label: "MARCA.XPRules.raised" }];
/** Diálogo de recompensa: elige un concepto y concede los PX (con el ajuste por característica). */
export async function rewardDialog(actor, { award } = {}) {
  const sys = actor.system;
  const opts = REWARDS.map(r => `<option value="${r.key}">${L(r.label)} (${r.xp ?? roleplayXP(sys)})</option>`).join("");
  const res = await foundry.applications.api.DialogV2.prompt({ window: { title: L("MARCA.XPRules.title") }, rejectClose: false,
    content: `<div class="form-group"><label>${L("MARCA.XPRules.concept")}</label><select name="k">${opts}</select></div><div class="form-group"><label>${L("MARCA.XPRules.amount")}</label><input type="number" name="n" value="0" min="0"></div>`,
    ok: { label: L("MARCA.Accept"), callback: (e, b) => ({ k: b.form.elements.k.value, n: Number(b.form.elements.n.value) }) } });
  if (!res) return 0;
  const def = REWARDS.find(r => r.key === res.k), base = res.n > 0 ? res.n : (def.xp ?? roleplayXP(sys));
  return award ? award(actor, base) : base;
}

/* ---------- Cordura ---------- */
export const sanityOn = () => opt("sanity");
export const sanityMax = sys => Math.max(0, sys.abilities?.sab?.value ?? 0);
export function sanityOf(actor) {
  const f = actor.flags?.[ID]?.sanity, max = sanityMax(actor.system);
  return { value: f === undefined || f === null ? max : Math.min(f, max), max };
}
async function setSanity(actor, v) { await actor.update({ [`flags.${ID}.sanity`]: v }); }
/** Pierde cordura (por defecto 1d6). A cero, el personaje pasa al Narrador; si ya estaba a cero, la pérdida es permanente en SAB. */
export async function loseSanity(actor, formula = "1d6") {
  const roll = await new Roll(formula).evaluate(), { value } = sanityOf(actor), loss = Math.max(0, roll.total);
  let permanent = 0, rows = [];
  if (value <= 0) {
    permanent = loss;
    await actor.update({ "system.abilities.sab.value": Math.max(0, actor.system.abilities.sab.value - loss) });
    rows.push([L("MARCA.Sanity.permanent"), `−${loss} ${L("MARCA.Abilities.sab")}`]);
  } else {
    const now = Math.max(0, value - loss); await setSanity(actor, now);
    rows.push([L("MARCA.Sanity.name"), `${value} → ${now}`]);
    if (now === 0) rows.push([L("MARCA.Sanity.state"), L("MARCA.Sanity.insane")]);
  }
  await card({ actor, title: L("MARCA.Sanity.loss"), icon: ICONS.check, roll, rows,
    outcome: { type: "fail", label: permanent ? L("MARCA.Sanity.permanent") : L("MARCA.Sanity.lost") } });
  return { loss, permanent };
}
/** Recupera cordura (1 por día de descanso completo; null = todo). */
export async function restoreSanity(actor, n = 1) {
  const { value, max } = sanityOf(actor), now = n === null ? max : Math.min(max, value + n);
  if (now !== value) await setSanity(actor, now);
  return now - value;
}
/** Tirada de cordura: salvación (contra conjuros / SAB en d20) y, si falla, pierde 1d6. */
export async function rollSanity(actor, { key } = {}) {
  const E = CONFIG.MARCA.engine, osr = CONFIG.MARCA.variant.like === "osr";
  key ??= osr ? "conjuros" : "sab";
  const msg = await (CONFIG.MARCA.saves.includes(key) ? E.rollSave(actor, key) : E.rollAbility(actor, key));
  let out = msg?.flags?.[ID]?.outcome;
  if (!out) out = (await foundry.applications.api.DialogV2.confirm({ window: { title: L("MARCA.Sanity.name") }, content: `<p>${L("MARCA.Sanity.failed")}</p>`, rejectClose: false })) ? "fail" : "success";
  if (out === "fail") return loseSanity(actor);
  return { loss: 0, permanent: 0 };
}
/** Ajuste manual de la cordura actual (Narrador o jugador). */
export async function editSanity(actor) {
  const { value, max } = sanityOf(actor);
  const res = await foundry.applications.api.DialogV2.prompt({ window: { title: L("MARCA.Sanity.name") }, rejectClose: false,
    content: `<div class="form-group"><label>${L("MARCA.Sanity.name")} (0–${max})</label><input type="number" name="n" value="${value}" min="0" max="${max}"></div>`,
    ok: { label: L("MARCA.Accept"), callback: (e, b) => Number(b.form.elements.n.value) } });
  if (res === null || res === undefined || Number.isNaN(res)) return;
  await setSanity(actor, Math.clamp(res, 0, max));
}
