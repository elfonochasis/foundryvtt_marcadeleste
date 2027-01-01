import { rowFor, askNumber, extraMod } from "./rules.mjs";
import { currentTargets } from "./damage.mjs";
import { usesUpdate } from "./uses.mjs";
import { turnUndead, isTurnFeature, tableButton } from "./spelltables.mjs";
import { restHealFormula, startingMoney } from "./manual.mjs";
const opt = k => game.settings.get("marca-del-este", k);
const E = () => CONFIG.MARCA.engine;
import { xpAdjust, rewardDialog, restoreSanity, sanityOn } from "./optional.mjs";
import { battleDialog } from "./battle.mjs";
export { rollSanity, loseSanity, restoreSanity } from "./optional.mjs";
export const battle = () => battleDialog();
import { card, ICONS, damageButtons, healButton, saveButton } from "./chat.mjs";
import { t as tr } from "./i18n.mjs";
const speaker = a => ChatMessage.getSpeaker({ actor: a });
const L = k => game.i18n.localize(k);
const Dialog = () => foundry.applications.api.DialogV2;

export const rollAbility = (a, k) => E().rollAbility(a, k);
export const rollSave = (a, k) => E().rollSave(a, k);
export const rollAttack = (a, i, o) => E().rollAttack(a, i, o);
export const rollDamage = (a, i) => E().rollDamage(a, i);

export { turnUndead };
export async function castSpell(actor, item, { free = false } = {}) {
  const s = item.system;
  if (s.type === "psi" && opt("powerPoints")) {   // La Marca Estelar: cada poder cuesta tantos puntos como el nivel de poder (NPP) con el que se usa
    const pp = actor.system.est?.pp;
    const lv = await askNumber(item.name, L("MARCA.Est.PowerLevel"), 1); if (lv === null) return;
    const cost = Math.max(1, Math.round(lv));
    if (pp && pp.value < cost) return ui.notifications.warn(game.i18n.format("MARCA.Est.NoPP", { name: item.name, cost, have: pp.value }));
    if (pp) await actor.update({ "system.est.pp.value": pp.value - cost });
    s._ppCost = cost;
  }
  if (!free && s.level > 0 && s.used >= s.prepared) return ui.notifications.warn(game.i18n.format("MARCA.NotPrepared", { name: item.name }));
  if (!free && s.level > 0) await item.update({ "system.used": s.used + 1 });
  const rows = [...(s.range ? [[L("MARCA.Range"), s.range]] : []), ...(s.duration ? [[L("MARCA.Duration"), s.duration]] : [])];
  if (/concentraci/i.test(s.duration)) rows.push([L("MARCA.Man.Concentration"), L("MARCA.Man.KeepConcentration")]);
  const sv = saveButton(item), buttons = [];
  let r = null;
  if (s.formula) {
    const xm = await extraMod(item.name); if (xm === null) return;
    r = await new Roll(xm ? `${s.formula} + ${xm}` : s.formula, actor.getRollData()).evaluate();
    if (/cura|sana|restaur/i.test(item.name)) { const hb = healButton(r.total); if (hb) buttons.push(hb); } else buttons.push(...damageButtons(r.total));
  }
  if (sv) buttons.push(sv);
  const tb = await tableButton(item); if (tb) buttons.push(tb);
  return card({ actor, item, title: item.name, subtitle: s.type === "psi" ? L("MARCA.Est.Power") : `${L("MARCA.Level")} ${s.level}`, icon: ICONS.spell, roll: r ?? undefined, rows: s._ppCost ? [...rows, [L("MARCA.Est.PP"), `−${s._ppCost}`]] : rows, body: s.description, buttons, targets: currentTargets() });
}
/** Concede PX; avisa si ya puede subir de nivel */
export async function awardXP(actor, amount, { silent = false } = {}) {
  amount = Math.round(amount);
  if (!amount) return 0;
  const base = amount; amount = xpAdjust(actor, amount);
  await actor.update({ "system.details.xp.value": actor.system.details.xp.value + amount });
  if (!silent) await card({ actor, title: L("MARCA.XPGain"), icon: ICONS.level, rows: [[L("MARCA.XP"), `+${amount}`], ...(amount !== base ? [[L("MARCA.XPRules.adjust"), `${base} → ${amount}`]] : [])],
    outcome: actor.system.canLevel ? { type: "success", label: L("MARCA.CanLevelUp") } : undefined });
  return amount;
}
export const rewardXP = actor => rewardDialog(actor, { award: awardXP });
export async function xpDialog(actor) {
  const n = await askNumber(L("MARCA.XPGain"), L("MARCA.XPAmount"), 0);
  if (n) return awardXP(actor, n);
}
/** Recalcula máximos de usos de los rasgos según el nivel (solo los marcados como automáticos o sin configurar). */
export async function refreshUses(actor) {
  if (!opt("limitedUses")) return 0;
  const lvl = actor.system.details?.level ?? 1, engine = CONFIG.MARCA.variant.like;
  const ups = actor.items.filter(i => i.type === "feature").map(i => { const u = usesUpdate(i, lvl, engine); return u && { _id: i.id, ...u }; }).filter(Boolean);
  if (ups.length) await actor.updateEmbeddedDocuments("Item", ups);
  return ups.length;
}
export async function useFeature(actor, item) {
  if (opt("spellTables") && isTurnFeature(item)) return turnUndead(actor, item);
  const u = item.system.uses;
  if (u.max > 0) {
    if (u.value <= 0) return ui.notifications.warn(game.i18n.format("MARCA.NoUses", { name: item.name }));
    await item.update({ "system.uses.value": u.value - 1 });
  }
  return card({ actor, item, title: item.name.replace(/\s*\([^)]*\)\s*$/, "") || item.name, subtitle: item.system.source || L("MARCA.Features"), icon: ICONS.note,
    rows: u.max > 0 ? [[L("MARCA.UsesLeft"), `${u.value - 1} / ${u.max} ${L(u.per === "encounter" ? "MARCA.PerEncounter" : "MARCA.PerDay")}`]] : [], body: item.system.description,
    buttons: [await tableButton(item)].filter(Boolean) });
}
/** Recupera conjuros, usos de rasgos y (opcionalmente) PG. `heal`: fórmula de PG recuperados o vacío. */
export async function applyRest(actor, { heal = "" } = {}) {
  await refreshUses(actor);
  const ups = actor.items.filter(i => i.type === "spell" && i.system.used).map(i => ({ _id: i.id, "system.used": 0 }));
  for (const i of actor.items) if (i.type === "feature" && i.system.uses.max > 0 && i.system.uses.value < i.system.uses.max) ups.push({ _id: i.id, "system.uses.value": i.system.uses.max });
  if (ups.length) await actor.updateEmbeddedDocuments("Item", ups);
  let roll = null;
  if (heal) { roll = await new Roll(heal, actor.getRollData()).evaluate(); await actor.applyHealing(roll.total); }
  if (sanityOn()) await restoreSanity(actor, 1);
  return card({ actor, title: L("MARCA.Chat.Rest"), subtitle: L("MARCA.RestDone"), icon: ICONS.rest, roll: roll ?? undefined,
    rows: roll ? [[L("MARCA.HP"), `+${Math.max(0, roll.total)}`]] : [] });
}
/** Fin de combate: recupera los usos "por encuentro". */
export async function resetEncounterUses(actor) {
  const ups = actor.items.filter(i => i.type === "feature" && i.system.uses.per === "encounter" && i.system.uses.value < i.system.uses.max).map(i => ({ _id: i.id, "system.uses.value": i.system.uses.max }));
  if (ups.length) await actor.updateEmbeddedDocuments("Item", ups);
}
export async function rest(actor) {
  const osr = CONFIG.MARCA.variant.like === "osr";
  const res = await Dialog().prompt({ window: { title: L("MARCA.Chat.Rest") }, rejectClose: false,
    content: `<div class="form-group"><label>${L("MARCA.RestHeal")}</label><input type="text" name="heal" value="${opt("restHeal") ? restHealFormula(CONFIG.MARCA.variant.engine === "estelar" ? "estelar" : osr ? "osr" : "d20") : ""}"></div><p class="hint">${L("MARCA.RestHealHint")}</p>`,
    ok: { label: L("MARCA.Accept"), callback: (ev, b) => ({ heal: b.form.elements.heal.value.trim() }) } });
  if (!res) return;
  return applyRest(actor, res);
}

/* Consumibles y cantidades */
/** Busca un conjuro por UUID o por nombre en los compendios de conjuros de la variante activa. */
export async function findSpell(ref) {
  if (!ref) return null;
  if (/^(Compendium|Actor|Item)\./.test(ref)) return (await fromUuid(ref)) ?? null;
  const norm = x => String(x).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/\s*\(.*\)\s*$/, "").trim(), want = norm(ref);
  for (const p of game.packs.filter(p => p.documentName === "Item" && /conjuros|hechizos|spells/i.test(p.collection))) {
    const e = (await p.getIndex()).find(i => norm(i.name) === want && (!i.type || i.type === "spell")); if (e) return p.getDocument(e._id);
  }
  return null;
}
/** Objeto con un conjuro (varita, bastón, pergamino, anillo…): lanza el conjuro sin preparar y gasta una carga (o una unidad). */
export async function useSpellItem(actor, item) {
  const s = item.system, spell = await findSpell(s.spell);
  if (!spell) return ui.notifications.warn(game.i18n.format("MARCA.Magic.SpellNotFound", { name: s.spell }));
  if (s.charges?.enabled) {
    if (s.charges.value <= 0) return ui.notifications.warn(game.i18n.format("MARCA.NoCharges", { name: item.name }));
    await item.update({ "system.charges.value": s.charges.value - 1 });
  } else if (typeof s.quantity === "number" && item.type === "consumable") {
    if (s.quantity <= 0) return ui.notifications.warn(game.i18n.format("MARCA.NoUnits", { name: item.name }));
    await item.update({ "system.quantity": s.quantity - 1 });
  }
  return castSpell(actor, spell, { free: true });
}
export async function consume(actor, item) {
  if (item.system.spell) return useSpellItem(actor, item);
  const s = item.system;
  if (s.charges.enabled) {
    if (s.charges.value <= 0) return ui.notifications.warn(game.i18n.format("MARCA.NoCharges", { name: item.name }));
    await item.update({ "system.charges.value": s.charges.value - 1 });
  } else {
    if (s.quantity <= 0) return ui.notifications.warn(game.i18n.format("MARCA.NoUnits", { name: item.name }));
    await item.update({ "system.quantity": s.quantity - 1 });
  }
  if (s.formula) {
    const xm = await extraMod(item.name); if (xm === null) return;
    const r = await new Roll(xm ? `${s.formula} + ${xm}` : s.formula, actor.getRollData()).evaluate();
    await card({ actor, item, title: item.name, subtitle: s.heals ? L("MARCA.Healing") : L("MARCA.Chat.Use"), icon: s.heals ? ICONS.heal : ICONS.item, roll: r,
      body: s.heals ? `<em>${L("MARCA.Chat.Healed")}</em>` : "" });
    if (s.heals) await actor.applyHealing(r.total);
  } else await card({ actor, item, title: item.name, subtitle: L("MARCA.Chat.Use"), icon: ICONS.item, body: `<em>${game.i18n.format("MARCA.Uses", { name: item.name })}</em>` });
}
/** Divide una pila: crea una copia con la cantidad indicada y se la resta al original */
export async function splitStack(actor, item) {
  const have = item.system.quantity;
  if (have < 2) return ui.notifications.warn(L("MARCA.CannotSplit"));
  const n = await askNumber(L("MARCA.Split"), L("MARCA.SplitAmount"), Math.floor(have / 2));
  if (!n || n < 1 || n >= have) return;
  const data = item.toObject(); delete data._id; data.system.quantity = Math.round(n);
  await item.update({ "system.quantity": have - Math.round(n) });
  return actor.createEmbeddedDocuments("Item", [data]);
}
export const changeQty = (item, d) => item.update({ "system.quantity": Math.max(0, item.system.quantity + d) });

/* Monedas */
export async function moneyDialog(actor, mode) {
  const opts = actor.coinDefs.map(c => `<option value="${c.key}" ${c.key === "oro" ? "selected" : ""}>${c.label} (${c.short})</option>`).join("");
  const res = await Dialog().prompt({ window: { title: L(mode === "pay" ? "MARCA.Pay" : "MARCA.Receive") }, rejectClose: false,
    content: `<div class="form-group"><label>${L("MARCA.Amount")}</label><input type="number" name="n" value="1" step="any" min="0" autofocus><select name="c">${opts}</select></div>`,
    ok: { label: L("MARCA.Accept"), callback: (ev, b) => ({ n: Number(b.form.elements.n.value), c: b.form.elements.c.value }) } });
  if (!res || !(res.n > 0)) return;
  if (mode === "receive") return actor.addCoins(res.c, Math.round(res.n));
  const ok = await actor.spendCopper(Math.round(res.n * actor.coinValue(res.c)));
  if (!ok) ui.notifications.warn(L("MARCA.NotEnoughMoney"));
  else card({ actor, title: L("MARCA.Pay"), icon: ICONS.coins, rows: [[L("MARCA.Paid"), `${res.n} ${actor.coinDefs.find(c => c.key === res.c).short}`]] });
}

/* PG y niveles */
/** Niveles que recibieron el bonificador de CON a los PG (hasta que los PG pasan a ser fijos) */
export function conLevels(s) {
  const [, fixed, from = 10] = s.hdEff ?? [], lvl = s.details.level;
  const cap = fixed ? from - 1 : CONFIG.MARCA.variant.like === "d20" ? 12 : lvl;
  return Math.max(0, Math.min(lvl, cap));
}
/** Si la actualización cambia la CON y con ello su bonificador, ajusta PG máximos y actuales (Manual: se reajustan al momento). Devuelve el cambio en PG o 0. */
export function conHpChange(actor, changes) {
  const path = "system.abilities.con.value", s = actor.system, E = CONFIG.MARCA.engine;
  if (actor.type !== "character" || !E?.modOf || foundry.utils.getProperty(changes, path) === undefined) return 0;
  if (foundry.utils.getProperty(changes, "system.hp.max") !== undefined || !s.class1 || !s.hdEff?.[0] || !(s.hp.max > 0)) return 0;
  const con = s.abilities.con, next = E.modOf(con.value + (Number(foundry.utils.getProperty(changes, path)) - con.base));
  const diff = (next - con.mod) * conLevels(s);
  if (!diff) return 0;
  const max = Math.max(1, s.hp.max + diff), real = max - s.hp.max;
  foundry.utils.setProperty(changes, "system.hp.max", max);
  foundry.utils.setProperty(changes, "system.hp.value", Math.min(max, s.hp.value + real));
  return real;
}
export async function initialHP(actor) {
  const s = actor.system, die = s.hdEff[0], con = s.abilities.con.mod;
  if (!die) return ui.notifications.warn(L("MARCA.NoHitDie"));
  const hp = Math.max(1, die + con);
  await actor.update({ "system.hp.max": hp, "system.hp.value": hp });
  return card({ actor, title: L("MARCA.InitialHP"), subtitle: `d${die} ${con >= 0 ? "+" : "−"} ${Math.abs(con)} CON`, icon: ICONS.hp, rows: [[L("MARCA.HP"), hp]], outcome: { type: "info", label: `${hp} ${L("MARCA.HP")}` } });
}
export async function levelUp(actor) {
  const s = actor.system, lvl = s.details.level + 1, [die, fixed, from = 10] = s.hdEff;
  if (!die) return ui.notifications.warn(L("MARCA.NoHitDie"));
  if (s.maxLevel && lvl > s.maxLevel) return ui.notifications.warn(game.i18n.format("MARCA.MaxLevel", { max: s.maxLevel }));
  if (s.xpNext && s.details.xp.value < s.xpNext) {
    const go = await Dialog().confirm({ window: { title: L("MARCA.LevelUp") }, content: `<p>${game.i18n.format("MARCA.NotEnoughXP", { have: s.details.xp.value, need: s.xpNext })}</p>` });
    if (!go) return;
  }
  let gain;
  if (CONFIG.MARCA.variant.like === "d20" && lvl > 12) {   // Crónicas: a partir del nivel 13 no aumentan PG ni BA
    gain = 0;
    await card({ actor, title: L("MARCA.LevelUp"), subtitle: `${L("MARCA.Level")} ${lvl}`, icon: ICONS.level, rows: [[L("MARCA.HP"), "—"]] });
  } else if (fixed && lvl >= from) {
    gain = fixed;
    await card({ actor, title: L("MARCA.LevelUp"), subtitle: `${L("MARCA.Level")} ${lvl}`, icon: ICONS.level, rows: [[L("MARCA.FixedHP"), `+${fixed}`]] });
  } else {
    const r = await new Roll(`max(1, 1d${die} + @c)`, { c: s.abilities.con.mod }).evaluate();
    gain = r.total;
    await card({ actor, title: L("MARCA.LevelUp"), subtitle: `${L("MARCA.Level")} ${lvl} · d${die} ${s.abilities.con.mod >= 0 ? "+" : "−"} ${Math.abs(s.abilities.con.mod)} CON`, icon: ICONS.level, roll: r });
  }
  await actor.update({ "system.details.level": lvl, "system.hp.max": s.hp.max + gain, "system.hp.value": s.hp.value + gain });
  const news = [], granted = await syncFeatures(actor, { announce: false, auto: true });
  if (granted.length) news.push(`<p><b>${L("MARCA.NewFeatures")}:</b></p><ul>${granted.map(f => `<li><b>${f.name}</b> — <em>${f.system.source}</em></li>`).join("")}</ul>`);
  for (const [cls, l] of [[s.class1, lvl], [s.class2, Math.floor(lvl / 2)]]) {
    const row = cls && rowFor(cls, l), prev = cls && rowFor(cls, l - 1);
    if (row?.features) news.push(`<h4>${cls.name} ${l}</h4>${row.features}`);
    if (row?.slots?.length && prev && JSON.stringify(prev.slots) !== JSON.stringify(row.slots)) news.push(`<p><b>${L("MARCA.NewSlots")}:</b> ${row.slots.filter(n => n).join(" / ")}</p>`);
    if (row && prev && row.ba !== prev.ba) news.push(`<p><b>BA:</b> ${row.ba >= 0 ? "+" : ""}${row.ba}</p>`);
    if (row?.thac0 && prev?.thac0 !== row.thac0) news.push(`<p><b>THAC0:</b> ${row.thac0}</p>`);
  }
  if (news.length) card({ actor, title: L("MARCA.LevelImprovements"), subtitle: `${L("MARCA.Level")} ${lvl}`, icon: ICONS.level, body: news.join("") });
}

/* Clases y especies como objetos */
export async function gatherChoices(type) {
  const rs = CONFIG.MARCA.variantKey, out = new Map();
  for (const pack of game.packs) {
    if (pack.documentName !== "Item") continue;
    const idx = await pack.getIndex({ fields: ["system.ruleset"] });
    for (const e of idx) if (e.type === type && e.system?.ruleset === rs) out.set(e.name, { uuid: e.uuid, name: e.name, src: pack.title });
  }
  for (const i of game.items) if (i.type === type && i.system.ruleset === rs) out.set(i.name, { uuid: i.uuid, name: i.name, src: L("MARCA.World") });
  return [...out.values()].sort((a, b) => a.name.localeCompare(b.name, "es"));
}
export async function chooseFromList(slot, actor) {
  const list = await gatherChoices(slot === "species" ? "species" : "class");
  if (!list.length) return ui.notifications.warn(L("MARCA.NoChoices"));
  const content = `<div class="form-group"><label>${L("MARCA.Choose")}</label><select name="u">${list.map(c => `<option value="${c.uuid}">${c.name} — ${c.src}</option>`).join("")}</select></div>`;
  const uuid = await Dialog().prompt({ window: { title: L(`MARCA.Slot.${slot}`) }, content, rejectClose: false, ok: { label: L("MARCA.Accept"), callback: (e, b) => b.form.elements.u.value } });
  if (uuid) return assignItem(actor, await fromUuid(uuid), slot === "class2");
}
export function requirementWarnings(actor, cls) {
  const A = actor.system.abilities;
  return Object.entries(cls.system.requirements).filter(([k, v]) => v && A[k].value < v).map(([k, v]) => `${L("MARCA.Abilities." + k)} ${v}`);
}
/* Rasgos y habilidades de clase/especie -> objetos "feature" en el personaje (se pueden enviar al chat) */
const FLAG = "marca-del-este";
const normName = x => String(x ?? "").toLowerCase().replace(/\s+/g, " ").trim();
const ownerLevel = (actor, owner) => owner.type === "class" && owner.system.secondary ? (actor.system.level2 ?? 0) : actor.system.details.level;
/** Crea en el personaje los rasgos de la clase/especie que ya le corresponden por nivel y aún no tiene. Devuelve los nuevos. */
/** Nombre sin el sufijo "(Clase)" que llevan los rasgos del compendio; conserva paréntesis propios como "(DES)". */
const baseNameOf = owner => n => normName(String(n ?? "")).replace(new RegExp(`\\s*\\(${normName(owner.name).replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}\\)$`), "");
const asHTML = t => (/[<>]/.test(t ?? "") ? t : `<p>${t ?? ""}</p>`);
export async function grantFeatures(actor, owner) {
  const prefix = owner.type === "class" ? "Clase: " : "Especie: ", src = prefix + owner.name, lvl = ownerLevel(actor, owner);
  const pack = game.packs.get(`${FLAG}.${CONFIG.MARCA.variantKey}-rasgos`);
  const same = d => normName(d.system.source) === normName(src);
  const found = [...(pack ? (await pack.getDocuments()).filter(same) : []), ...game.items.filter(i => i.type === "feature" && same(i))].map(d => d.toObject());
  // rasgos escritos en la propia clase/especie (clases propias, copias de las del compendio…)
  const own = (owner.system.features ?? []).filter(f => f.name).map(f => ({ name: f.name, type: "feature", img: ICONS_FEATURE,
    system: { ruleset: owner.system.ruleset, description: asHTML(f.description), source: src, level: f.level || 1 } }));
  const baseName = baseNameOf(owner), seen = new Set(), data = [];
  for (const d of [...found, ...own]) { const k = baseName(d.name); if (seen.has(k)) continue; seen.add(k); data.push(d); }
  const have = new Set(actor.items.filter(i => i.type === "feature" && i.getFlag(FLAG, "grantedBy") === owner.id).map(i => baseName(i.name)));
  const todo = data.filter(d => (d.system.level ?? 1) <= lvl && !have.has(baseName(d.name)));
  if (!todo.length) return [];
  for (const d of todo) { delete d._id; d.flags = { ...(d.flags ?? {}), [FLAG]: { grantedBy: owner.id } }; }
  return actor.createEmbeddedDocuments("Item", todo);
}
/** Concede los rasgos que falten a todas las clases y a la especie del personaje (p. ej. personajes creados antes). */
export async function syncFeatures(actor, { announce = true, auto = false } = {}) {
  if (auto && !opt("autoFeatures")) return [];
  const owners = actor.items.filter(i => ["class", "species"].includes(i.type)), made = [];
  for (const o of owners) made.push(...await grantFeatures(actor, o));
  await refreshUses(actor);
  if (announce) {
    if (made.length) await card({ actor, title: L("MARCA.NewFeatures"), subtitle: `${L("MARCA.Level")} ${actor.system.details.level}`, icon: ICONS.level,
      body: `<ul>${made.map(f => `<li><b>${f.name}</b></li>`).join("")}</ul>` });
    else ui.notifications.info(L("MARCA.NoNewFeatures"));
  }
  return made;
}
const ICONS_FEATURE = "icons/svg/book.svg";
export async function removeGranted(actor, ownerId) {
  const ids = actor.items.filter(i => i.type === "feature" && i.getFlag(FLAG, "grantedBy") === ownerId).map(i => i.id);
  if (ids.length) await actor.deleteEmbeddedDocuments("Item", ids);
}
/* Envía un rasgo o habilidad al chat para que lo vean todos */
export function chatFeature(actor, item) {
  const src = item.system.source;
  return card({ actor, item, title: item.name.replace(/\s*\([^)]*\)\s*$/, "") || item.name, subtitle: src || L("MARCA.Features"), icon: ICONS.note, body: item.system.description });
}
export async function assignItem(actor, item, secondary = false) {
  if (!item) return;
  const rs = item.system.ruleset;
  if (rs && rs !== CONFIG.MARCA.variantKey) return ui.notifications.warn(L("MARCA.WrongRuleset"));
  const data = item.toObject();
  if (item.type === "class") {
    data.system.secondary = secondary;
    const old = actor.items.find(i => i.type === "class" && !!i.system.secondary === secondary);
    if (old) await old.delete();
    const [created] = await actor.createEmbeddedDocuments("Item", [data]);
    const bad = requirementWarnings(actor, created);
    if (bad.length) ui.notifications.warn(game.i18n.format("MARCA.ReqWarn", { cls: created.name, req: bad.join(", ") }));
    if (opt("autoFeatures")) await grantFeatures(actor, created);
    if (!secondary && actor.system.hp.max <= 1 && actor.system.hdEff?.[0]) await initialHP(actor);
    return created;
  }
  if (item.type === "species") {
    await actor.deleteEmbeddedDocuments("Item", actor.items.filter(i => i.type === "species").map(i => i.id));
    const [created] = await actor.createEmbeddedDocuments("Item", [data]);
    if (CONFIG.MARCA.variant.like === "d20" && created.system.movement > 0) await actor.update({ "system.movement": created.system.movement });   // Crónicas: el rango de movimiento lo da la especie
    if (opt("autoFeatures")) await grantFeatures(actor, created);
    return created;
  }
}
export function checkRestrictions(actor, item) {
  if (item.type !== "armor") return true;
  const strict = CONFIG.MARCA.variant.like === "osr";   // Aventuras bloquea; Crónicas solo avisa (el Narrador puede conceder excepciones)
  const cls = actor.system.class1?.name; if (!cls) return true;
  const list = s => s.split(",").map(x => x.trim()).filter(Boolean);
  const { onlyFor, forbidden } = item.system;
  const bad = (onlyFor && !list(onlyFor).includes(cls)) || list(forbidden).includes(cls);
  if (bad) ui.notifications.warn(game.i18n.format(strict ? "MARCA.ArmorRestricted" : "MARCA.ArmorRestrictedWarn", { cls, item: item.name }));
  return strict ? !bad : true;
}

/* Utilidades de narrador */
export async function reaction() {
  const osr = CONFIG.MARCA.variant.like === "osr";
  const tok = canvas.tokens?.controlled[0]?.actor ?? game.user.character;
  const adj = osr ? await askNumber(L("MARCA.Reaction"), "Ajuste de reacción (CAR del grupo; negativo = mejor)", tok?.system.abilities?.car?.react ?? 0) : 0;
  if (adj === null) return;
  const r = await new Roll("2d6 + @a", { a: adj }).evaluate();
  const t = Math.clamp(r.total, 2, 12);
  return card({ title: L("MARCA.Reaction"), subtitle: "2d6", icon: ICONS.reaction, roll: r, outcome: { type: "info", label: CONFIG.MARCA.reaction.find(([m]) => t <= m)[1] } });
}
/* Moral (regla opcional): 2d6 superior a la Moral → huye o se rinde. Moral 2 nunca lucha; 12 no chequea */
export async function morale(value, actor) {
  const m = value ?? await askNumber(L("MARCA.Morale"), tr("marca-del-este.UI.MoralDeLaCriatura212"), 7);
  if (m === null) return;
  if (m >= 12 || m <= 2) return card({ actor, title: L("MARCA.Morale"), icon: ICONS.reaction, outcome: { type: "info", label: m >= 12 ? tr("marca-del-este.UI.LuchaHastaLaMuerte") : tr("marca-del-este.UI.NuncaLucha") } });
  const r = await new Roll("2d6").evaluate(), flee = r.total > m;
  return card({ actor, title: L("MARCA.Morale"), subtitle: "2d6 > " + m, icon: ICONS.reaction, roll: r, outcome: { type: flee ? "success" : "fail", label: flee ? tr("marca-del-este.UI.HuyeOSeRinde") : tr("marca-del-este.UI.SigueLuchando") } });
}
export async function distance() { const r = await new Roll("2d6 * 3").evaluate(); return card({ title: L("MARCA.InitialDistance"), subtitle: "2d6 × 3 m", icon: ICONS.distance, roll: r, outcome: { type: "info", label: `${r.total} m` } }); }
export async function surprise() {
  if (CONFIG.MARCA.variant.like === "osr") {
    const a = await new Roll("1d6").evaluate(), b = await new Roll("1d6").evaluate();
    const f = r => (r.total <= 2 ? L("MARCA.Surprised") : "—");
    return card({ title: L("MARCA.Surprise"), subtitle: "1d6 · 1–2", icon: ICONS.surprise,
      rows: [[L("MARCA.SideA"), `${a.total} — ${f(a)}`], [L("MARCA.SideB"), `${b.total} — ${f(b)}`]] });
  }
  // Crónicas: tirada de SAB del personaje con mayor percepción; el bando que falla no actúa el primer asalto
  const actor = canvas.tokens?.controlled[0]?.actor ?? game.user.character;
  if (!actor) return ui.notifications.info(L("MARCA.SurpriseD20"));
  return CONFIG.MARCA.engine.roll(actor, "sab", "check");
}
export async function useItem(uuid) {
  const item = await fromUuid(uuid);
  if (!item?.actor) return ui.notifications.warn(L("MARCA.ItemNotFound"));
  if (item.type === "spell") return castSpell(item.actor, item);
  if (item.type === "weapon") return rollAttack(item.actor, item);
  if (item.type === "consumable") return consume(item.actor, item);
  return item.sheet.render({ force: true });
}

/* Asistente de creación de personaje (reglas de los manuales) */
const ABIL = ["fue", "des", "con", "int", "sab", "car"];
/** Reparte los seis valores. «order»: en el orden de las características (Aventuras). «best»: asignación sugerida de mayor a menor según la característica principal de la clase (Crónicas deja asignar a voluntad). */
export function arrangeScores(values, method, primary = []) {
  if (method === "order") return Object.fromEntries(ABIL.map((k, i) => [k, values[i]]));
  const sorted = [...values].sort((a, b) => b - a);
  const prio = [...new Set([...primary, "con", "des", "sab", "int", "car", "fue"])].filter(k => ABIL.includes(k));
  return Object.fromEntries(prio.map((k, i) => [k, sorted[i]]));
}
export async function createWizard(actor) {
  const osr = CONFIG.MARCA.variant.like === "osr";
  const classes = await gatherChoices("class"), species = osr ? [] : await gatherChoices("species");
  if (!classes.length) return ui.notifications.warn(L("MARCA.NoChoices"));
  const optList = l => l.map(c => `<option value="${c.uuid}">${c.name}</option>`).join("");
  const methods = osr ? `<option value="3d6:order">${L("MARCA.Wiz.3d6order")}</option><option value="4d6:order">${L("MARCA.Wiz.4d6order")}</option>`
    : `<option value="3d6:best">${L("MARCA.Wiz.3d6best")}</option><option value="3d6:free">${L("MARCA.Wiz.3d6free")}</option>`;
  const res = await Dialog().prompt({ window: { title: L("MARCA.Wizard") }, rejectClose: false, content: `
    <div class="form-group"><label>${L("MARCA.WizardMethod")}</label><select name="m">${methods}</select></div>
    <div class="form-group"><label>${L("MARCA.Slot.class1")}</label><select name="c">${optList(classes)}</select></div>
    ${species.length ? `<div class="form-group"><label>${L("MARCA.Slot.species")}</label><select name="s">${optList(species)}</select></div>` : ""}
    <div class="form-group"><label>${L("MARCA.WizardMoney")}</label><input type="checkbox" name="g" checked></div>`,
    ok: { label: L("MARCA.WizardGo"), callback: (e, b) => { const f = b.form.elements; return { m: f.m.value, c: f.c.value, s: f.s?.value, g: f.g.checked }; } } });
  if (!res) return;
  const [dice, how] = res.m.split(":"), vals = [];
  for (let i = 0; i < 6; i++) vals.push((await new Roll(dice === "4d6" ? "4d6kh3" : "3d6").evaluate()).total);
  const cls = await fromUuid(res.c), primary = (cls.system.primaryAbility ?? "").toLowerCase().split(/[^a-z]+/).filter(Boolean);
  let scores = null;
  if (how === "free") await card({ actor, title: L("MARCA.Wizard"), subtitle: L("MARCA.Wiz.3d6free"), icon: ICONS.level, rows: [[L("MARCA.Wiz.Values"), vals.join(", ")]] });
  else { scores = arrangeScores(vals, how, primary); await actor.update(Object.fromEntries(ABIL.map(k => [`system.abilities.${k}.value`, scores[k]]))); }
  await assignItem(actor, cls);
  if (res.s) await assignItem(actor, await fromUuid(res.s));
  await initialHP(actor);
  let money = "";
  if (res.g) {
    const rule = startingMoney(CONFIG.MARCA.variant.like, cls.name);
    if (!rule) ui.notifications.warn(L("MARCA.Wiz.NoMoneyRule"));
    else {
      let total = (await new Roll(rule.formula).evaluate()).total;
      if (rule.twiceLowest) total = Math.min(total, (await new Roll(rule.formula).evaluate()).total);
      await actor.update({ "system.money.oro": (actor.system.money.oro ?? 0) + total });
      money = `${total} ${actor.coinDefs.find(c => c.key === "oro")?.short ?? ""}`;
    }
  }
  return card({ actor, title: L("MARCA.Wizard"), subtitle: cls.name, icon: ICONS.level, rows: [...(scores ? ABIL.map(k => [L("MARCA.Abilities." + k), scores[k]]) : []), ...(money ? [[L("MARCA.WizardMoney"), money]] : [])] });
}
/* Ayuda rápida dentro del juego */
export function help() {
  return foundry.applications.api.DialogV2.prompt({ window: { title: L("MARCA.Help.Title") }, rejectClose: false, position: { width: 520 },
    content: `<div class="marca-help">${L("MARCA.Help.Body")}</div>`, ok: { label: L("MARCA.Accept") } });
}

/** Memoriza (+1) o desmemoriza (−1) un conjuro respetando las ranuras del nivel. */
export async function memorize(actor, spell, delta = 1) {
  const s = spell.system, lvl = s.level;
  if (lvl < 1) return;
  if (delta > 0) {
    const max = actor.system.spells.slots[lvl]?.max ?? 0;
    const used = actor.items.filter(i => i.type === "spell" && i.system.level === lvl).reduce((t, i) => t + i.system.prepared, 0);
    if (opt("slotLimit") && (max > 0 || actor.system.slotsAuto) && used >= max) return ui.notifications.warn(game.i18n.format("MARCA.NoSlots", { level: lvl }));
    return spell.update({ "system.prepared": s.prepared + 1 });
  }
  const n = Math.max(0, s.prepared - 1);
  return spell.update({ "system.prepared": n, "system.used": Math.min(s.used, n) });
}

export { disarm, grapple, concentration, encounterReaction } from "./maneuvers.mjs";

/* Diario del personaje */
export function worldDate() {
  const t = game.time?.worldTime ?? 0;
  try { const c = game.time.calendar?.timeToComponents?.(t); if (c && c.year !== undefined) return `${(c.dayOfMonth ?? c.day ?? 0) + 1}/${(c.month ?? 0) + 1}/${c.year}`; } catch (e) { /* calendario sin componentes */ }
  return new Date(t * 1000).toISOString().slice(0, 10);
}
export async function journalDialog(actor) {
  const res = await Dialog().prompt({ window: { title: L("MARCA.AddJournal") }, rejectClose: false,
    content: `<div class="form-group"><label>${L("MARCA.Name")}</label><input type="text" name="t" autofocus></div>
      <div class="form-group"><label>${L("MARCA.Tags")}</label><input type="text" name="g" placeholder="${tr("marca-del-este.UI.Sesion3Mazmorra")}"></div>
      <div class="form-group"><textarea name="x" rows="6"></textarea></div>`,
    ok: { label: L("MARCA.Accept"), callback: (e, b) => ({ title: b.form.elements.t.value, tags: b.form.elements.g.value, text: b.form.elements.x.value }) } });
  if (!res) return;
  const list = foundry.utils.deepClone(actor.system.journal ?? []);
  list.push({ ...res, world: worldDate(), real: new Date().toISOString().slice(0, 10) });
  return actor.update({ "system.journal": list });
}
export function deleteJournal(actor, index) {
  const list = foundry.utils.deepClone(actor.system.journal ?? []); list.splice(index, 1);
  return actor.update({ "system.journal": list });
}
