/** Motores de reglas ("osr" = Caja Roja, "d20" = Crónicas). Las tablas salen de los objetos Clase. */
const L = k => game.i18n.localize(k);
const sgn = n => (n >= 0 ? `+${n}` : `${n}`);
import { card, ICONS, damageButtons } from "./chat.mjs";
import { currentTargets, noteAttack, autoApply } from "./damage.mjs";
import { attackModifiers, acStance, consumeAim } from "./status.mjs";
import { prepareExtSkills } from "./skills.mjs";
import { rollExtras } from "./extras.mjs";
import { defensiveBonus, critMin, attackNotes, hasProp } from "./magic.mjs";
import { prepareMastery, masteryFor, summaryOf } from "./mastery.mjs";
import { t as tr, registraDatos } from "./i18n.mjs";
const band = v => (v <= 3 ? 0 : v <= 5 ? 1 : v <= 8 ? 2 : v <= 12 ? 3 : v <= 15 ? 4 : v <= 17 ? 5 : 6);
const BX = [-3, -2, -1, 0, 1, 2, 3];
const d20mod = v => (v <= 1 ? -4 : v <= 3 ? -3 : v <= 5 ? -2 : v <= 8 ? -1 : v <= 12 ? 0 : v <= 15 ? 1 : v <= 17 ? 2 : v <= 19 ? 3 : 3 + Math.floor((v - 19) / 2));

export const rowFor = (cls, level) => {
  const p = cls?.system.progression;
  if (!p?.length || level < 1) return null;
  return p.find(r => r.level === level) ?? p.at(-1);
};
const physical = a => a.items.filter(i => typeof i.system.quantity === "number");
const equipped = (a, t) => a.items.filter(i => i.type === t && i.system.equipped);
/** Anillos y capas de protección no se acumulan (cuenta el mejor); la capa solo mejora la CA con ropa o armadura de cuero no mágica (Compendio). */
const isProt = i => /protecci[oó]n/i.test(i.name) && i.system.acBonus > 0;
const armorSum = a => {
  const body = equipped(a, "armor").filter(i => (i.system.slot || "body") === "body"), plainLeather = !body.length || body.every(i => /cuero/i.test(i.name) && !/\+\d/.test(i.name) && i.system.acBonus <= 2);
  const prot = equipped(a, "equipment").filter(isProt).filter(i => !/^capa/i.test(i.name) || plainLeather);
  return equipped(a, "armor").reduce((t, i) => t + i.system.acBonus, 0) + equipped(a, "equipment").filter(i => !isProt(i)).reduce((t, i) => t + i.system.acBonus, 0)
    + Math.max(0, ...prot.map(i => i.system.acBonus)) + defensiveBonus(a);
};
/** Bonificadores situacionales (de especie y clase): «+3 contra conjuros», «+1 al atacar a goblins»… */
export const situational = (actor, applies) => [actor.system, actor.system.class1, actor.system.class2, actor.system.speciesItem].filter(Boolean)
  .flatMap(i => ((i.system ?? i).situational ?? []).map(s => ({ label: s.label, value: s.value, applies: s.applies }))).filter(s => s.applies === applies);
const sitRows = list => list.map((s, i) => `<label class="circ"><input type="checkbox" name="s${i}"> <span>${s.label}</span> <b>${sgn(s.value)}</b></label>`).join("");
const sitPick = (list, f) => { let total = 0; const notes = []; list.forEach((s, i) => { if (f[`s${i}`]?.checked) { total += s.value; notes.push(s.label); } }); return { total, notes }; };
const saveBonus = a => equipped(a, "equipment").reduce((t, i) => t + i.system.saveBonus, 0);

export function deriveSlots(sys) {
  sys.slotsAuto = false; sys.cantrips = 0;
  sys.canCast = !!(sys.class1?.system.casting || sys.class2?.system.casting);
  const cands = [[sys.class1, sys.details.level]];
  if (sys.class2) cands.push([sys.class2, sys.level2 ?? Math.floor(sys.details.level / 2)]);
  for (const [cls, lvl] of cands) {
    if (!cls?.system.casting) continue;
    const row = rowFor(cls, lvl);
    if (!row?.slots?.length) continue;
    for (let l = 1; l <= 9; l++) sys.spells.slots[l].max = row.slots[l - 1] ?? 0;
    sys.slotsAuto = true; sys.cantrips = row.cantrips;
    return;
  }
}
function nextXP(sys) {
  const lvl = sys.details.level + 1;
  const r1 = sys.class1?.system.progression.find(r => r.level === lvl)?.xp;
  if (r1 && sys.class2) {
    const r2 = sys.class2.system.progression.find(r => r.level === Math.floor(lvl / 2))?.xp;
    if (r2) return r1 + Math.floor(r2 / 2);
  }
  return r1 || sys.details.xp.next || 0;
}
export async function askNumber(title, label, initial = 0) {
  return foundry.applications.api.DialogV2.prompt({ window: { title }, rejectClose: false,
    content: `<div class="form-group"><label>${label}</label><input type="number" name="n" value="${initial}" autofocus></div>`,
    ok: { label: L("MARCA.Roll"), callback: (ev, btn) => Number(btn.form.elements.n.value) } });
}
const CIRC = {
  osr: [["Cambio de arma", -2], ["Apuntar un asalto completo (proyectil)", 4], ["Apuntar un asalto completo (ballesta)", 8], ["Carga (CA −4 al atacante)", 2],
    ["Oscuridad o ceguera", -4], ["Cobertura ligera", -1], ["Cobertura media", -2], ["Cobertura pesada", -4], ["Correr en exceso sin descanso", -2], ["Objetivo buscando en mochila", 2]],
  estelar: [["Atacar por la espalda (pierde DES y escudo)", 2], ["Atacar a distancia desde montura", -2], ["Atacar cuerpo a cuerpo desde montura", 1], ["Apuntar un asalto completo (arma a distancia)", 4],
    ["Apuntar con francotirador, visor o sensor", 8], ["Luchar a la defensiva (CA +2)", -4], ["Carga (CA −4)", 2]],
  d20: [["Defensor cegado o postrado", 5], ["Defensor postrado e indefenso", 10], ["Atacante en posición elevada", 1], ["Defensor aturdido o acobardado", 2],
    ["Defensor invisible o atacante ciego", -10], ["Atacante en superficie inestable", -2], ["A distancia desde montura/superficie inestable", -4],
    ["Cobertura 1/4 o niebla ligera", -2], ["Cobertura 1/2 o niebla densa", -4], ["Cobertura 3/4 o penumbra", -6], ["Cobertura casi completa", -10],
    ["Apuntar un asalto completo (proyectil)", 4], ["Apuntar un asalto completo (ballesta)", 8], ["Ataque por el flanco", 1],
    ["Carga montada (daño doble si impacta)", 0], ["Dos armas: arma principal (usa DES)", -3, true], ["Dos armas: arma secundaria (usa DES)", -6, true], ["Luchar a la defensiva (CA +2)", -4]]
};
/* Diálogo de circunstancias: casillas con el modificador de cada situación + ajuste libre */
async function circDialog(title, engine, extra = []) {
  const list = CIRC[engine];
  const rows = list.map(([l, v], i) => `<label class="circ"><input type="checkbox" name="p${i}"> <span>${l}</span> <b>${sgn(v)}</b></label>`).join("");
  return foundry.applications.api.DialogV2.prompt({ window: { title }, rejectClose: false, position: { width: 420 },
    content: `<div class="marca-circ">${rows}${sitRows(extra)}<div class="form-group"><label>${L("MARCA.Circumstance")}</label><input type="number" name="n" value="0"></div></div>`,
    ok: { label: L("MARCA.Roll"), callback: (ev, btn) => {
      const f = btn.form.elements; let total = Number(f.n.value) || 0, useDex = false; const notes = [];
      list.forEach(([l, v, dex], i) => { if (f[`p${i}`].checked) { total += v; notes.push(l); if (dex) useDex = true; } });
      const sp = sitPick(extra, f); total += sp.total; notes.push(...sp.notes);
      return { circ: total, useDex, notes };
    } } });
}
const critOn = () => game.settings.get("marca-del-este", "critRule");
const opt = (k, d) => { try { return game.settings.get("marca-del-este", k) ?? d; } catch { return d; } };
/** CA ascendente opcional en Aventuras: internamente la CA es descendente (base 9) y la ascendente es 19 − CA, como el valor entre corchetes del manual. */
const ascAC = () => CONFIG.MARCA.variant.like === "osr" && opt("acMode", "desc") === "asc";
const acShow = v => (v === undefined ? v : ascAC() ? 19 - v : v);
/** Flujo del ataque con arma: "attackOnly" (solo ataque), "onHit" (daño solo si impacta), "always" (ataque y daño siempre). */
async function followUp(engine, actor, item, msg, hit) {
  noteAttack(actor, hit);
  const mode = opt("attackFlow", "attackOnly");
  if (mode === "always" || (mode === "onHit" && hit === true)) await engine.rollDamage(actor, item);
  else if (mode === "onHit" && hit === undefined) ui.notifications.info(L("MARCA.NoTargetDamage"));
  return msg;
}
const targetActor = () => game.user.targets.first()?.actor;
/* Mayús + clic en cualquier tirada: pide un modificador adicional */
let shiftAt = 0;
export const markShift = () => { shiftAt = Date.now(); };
export const takeShift = () => { const ok = Date.now() - shiftAt < 1500; shiftAt = 0; return ok; };
/** 0 si no se pulsó Mayús; el número escrito si se pulsó; null si se cancela */
export async function extraMod(title) { return takeShift() ? await askNumber(title, L("MARCA.ExtraMod"), 0) : 0; }
const extraRow = x => (x ? [[L("MARCA.ExtraMod"), (x < 0 ? "−" : "+") + Math.abs(x)]] : []);
const targetAC = () => targetActor()?.system.ac?.value;
const hitTxt = ok => (ok ? L("MARCA.Hit") : L("MARCA.Miss"));

function common(sys, actor) {
  sys.xpNext = nextXP(sys);
  sys.classXpKnown = !!sys.class1?.system.progression.find(r => r.level === sys.details.level + 1)?.xp;
  sys.xpPct = sys.xpNext ? Math.clamp(Math.round(100 * sys.details.xp.value / sys.xpNext), 0, 100) : 0;
  sys.canLevel = !!sys.xpNext && sys.details.xp.value >= sys.xpNext && !(sys.maxLevel && sys.details.level >= sys.maxLevel);
  sys.coinCount = Object.values(sys.money).reduce((t, n) => t + n, 0);
  return physical(actor);
}

export const osr = {
  id: "osr", modOf: v => BX[band(v)],
  prepare(sys, actor) {
    const A = sys.abilities, v = CONFIG.MARCA.variant;
    for (const a of Object.values(A)) { a.mod = BX[band(a.value)]; a.isPrimary = a.primary; a.speciesTotal = 0; }
    const b = k => band(A[k].value);
    A.des.acMod = -BX[b("des")];
    A.des.init = [-2, -1, -1, 0, 1, 1, 2][b("des")];
    A.car.react = [2, 1, 1, 0, -1, -1, -2][b("car")];
    const lit = [tr("marca-del-este.UI.NoPuedeHablarLeerNiEscribir"), tr("marca-del-este.UI.NoPuedeLeerNiEscribir"), tr("marca-del-este.UI.NoPuedeEscribir"), tr("marca-del-este.UI.SabeLeerYEscribir")];
    sys.extras = [
      { label: tr("marca-del-este.UI.AtaqueDanoYForzarPuertasFue"), value: sgn(A.fue.mod) }, { label: tr("marca-del-este.UI.AtaqueADistanciaDes"), value: sgn(A.des.mod) },
      { label: tr("marca-del-este.UI.ModificadorALaCaDes"), value: sgn(A.des.acMod) }, { label: tr("marca-del-este.UI.IniciativaOpcionalDes"), value: sgn(A.des.init) },
      { label: tr("marca-del-este.UI.PgPorDgCon"), value: sgn(A.con.mod) }, { label: "TS contra magia (SAB)", value: sgn(A.sab.mod) },
      { label: tr("marca-del-este.UI.IdiomasAdicionalesInt"), value: `+${[0, 0, 0, 0, 1, 2, 3][b("int")]}` }, { label: tr("marca-del-este.UI.ComunicacionInt"), value: lit[Math.min(b("int"), 3)] },
      { label: tr("marca-del-este.UI.ReaccionCar"), value: sgn([2, 1, 1, 0, -1, -1, -2][b("car")]) }, { label: tr("marca-del-este.UI.AyudantesMaxCar"), value: [1, 2, 3, 4, 5, 6, 7][b("car")] },
      { label: tr("marca-del-este.UI.MoralAyudantesCar"), value: [4, 5, 6, 7, 8, 9, 10][b("car")] }];
    sys.level2 = 0;
    sys.ac.value = (sys.class1?.system.acTable ? rowFor(sys.class1, sys.details.level).ac : 9) - armorSum(actor) - sys.ac.bonus + A.des.acMod + acStance(actor, "osr");
    sys.hp.deathAt = -3;
    sys.saveBonus = saveBonus(actor);
    const row = rowFor(sys.class1, sys.details.level);
    sys.savesAuto = !!row?.saves?.length;
    if (sys.savesAuto) CONFIG.MARCA.saves.forEach((k, i) => (sys.saves[k] = row.saves[i]));
    sys.thac0Auto = !!row?.thac0;
    sys.thac0Eff = sys.thac0Auto ? row.thac0 : sys.thac0;
    sys.ascAC = ascAC(); sys.altAC = sys.ascAC; sys.acShown = acShow(sys.ac.value); sys.baShown = 19 - sys.thac0Eff + 0;
    const c1 = sys.class1?.system, hasFix = c1?.hpFixed > 0;
    sys.hdEff = [c1?.hitDie || sys.details.hd, hasFix ? c1.hpFixed : null, hasFix ? c1.hpFixedFrom : 10];
    sys.maxLevel = c1?.maxLevel || 0;
    const w = common(sys, actor);
    const value = Math.round((w.reduce((s, i) => s + i.system.weight * i.system.quantity, 0) + sys.coinCount / v.coinsPerUnit) * 100) / 100;
    // Caja Roja, «Carga soportable»: carga pesada desde 30 kg (elfos y halflings), 40 (humanos) o 50 (enanos); más de 80 kg es excesiva.
    const cls = (c1?.name || "").toLowerCase();
    const auto = /elfo|halfling|gnomo/.test(cls) ? 30 : /enano/.test(cls) ? 50 : 40;
    const heavy = sys.capacity > 0 ? sys.capacity : auto, hardMax = 80;
    const cat = value >= heavy ? "pesada" : "ligera";
    sys.encumbrance = { value, max: hardMax, heavy, cat, over: value > hardMax, pct: Math.min(100, Math.round(100 * value / hardMax)) };
    sys.moveEff = cat === "pesada" ? Math.floor(sys.movement / 2) : sys.movement; sys.dexAutoFail = false; sys.dexPenalty = 0; sys.armorPenalty = 0;
    prepareExtSkills(sys); prepareMastery(sys);
  },
  async rollAbility(actor, key) {
    const adj = await askNumber(L(`MARCA.Abilities.${key}`), L("MARCA.Difficulty"), 0);
    if (adj === null) return;
    const A = actor.system.abilities, val = A[key].value;
    // Regla 1.3: los ajustes de CA (DES) y de reacción (CAR) son negativos si benefician y se aplican a la tirada
    const auto = key === "des" ? A.des.acMod : key === "car" ? A.car.react : 0;
    const roll = await new Roll("1d20 + @a + @m", { a: adj, m: auto }).evaluate();
    const ok = roll.total <= val;
    return card({ actor, title: L("MARCA.Abilities." + key), subtitle: L("MARCA.Chat.CheckOSR"), icon: ICONS.check, roll,
      rows: [[L("MARCA.Chat.Target"), `≤ ${val}`], ...(adj ? [[L("MARCA.Chat.Adjust"), sgn(adj)]] : []), ...(auto ? [[key === "des" ? tr("marca-del-este.UI.AjusteCaDes") : tr("marca-del-este.UI.ReaccionCar"), sgn(auto)]] : [])],
      outcome: { type: ok ? "success" : "fail", label: ok ? L("MARCA.Success") : L("MARCA.Failure") } });
  },
  async rollSave(actor, key) {
    const s = actor.system, target = s.saves[key];
    const magic = ["varitas", "paralisis", "conjuros"].includes(key) ? s.abilities.sab.mod : 0; // SAB: varitas, petrificación y conjuros; no aliento
    const sit = situational(actor, "save"); let extra = 0, notes = [];
    if (sit.length) {
      const pick = await foundry.applications.api.DialogV2.prompt({ window: { title: L("MARCA.Saves." + key) }, rejectClose: false,
        content: `<div class="marca-circ">${sitRows(sit)}</div>`, ok: { label: L("MARCA.Roll"), callback: (ev, btn) => sitPick(sit, btn.form.elements) } });
      if (!pick) return; extra = pick.total; notes = pick.notes;
    }
    const xm = await extraMod(L("MARCA.Saves." + key)); if (xm === null) return;
    extra += xm;
    const roll = await new Roll("1d20 + @m + @e + @x", { m: magic, e: s.saveBonus, x: extra }).evaluate();
    const ok = roll.total >= target;
    return card({ actor, title: L("MARCA.Saves." + key), subtitle: L("MARCA.Chat.SaveOSR"), icon: ICONS.save, roll,
      rows: [[L("MARCA.Chat.Target"), `${target}+`], ...(magic ? [[L("MARCA.Abilities.sab"), sgn(magic)]] : []), ...(s.saveBonus ? [[L("MARCA.Chat.Bonus"), sgn(s.saveBonus)]] : []), ...(extra ? [[notes.join(", "), sgn(extra)]] : [])],
      outcome: { type: ok ? "success" : "fail", label: ok ? L("MARCA.Success") : L("MARCA.Failure") } });
  },
  async rollAttack(actor, item, { ask } = {}) {
    takeShift();
    const s = actor.system, w = item.system, A = s.abilities;
    let circ = 0, useDex = false, notes = [];
    if (ask) { const r = await circDialog(item.name, "osr", situational(actor, "attack")); if (!r) return; ({ circ, useDex, notes } = r); }
    const mod = (w.ranged || useDex) ? A.des.mod : A.fue.mod;
    const sm = attackModifiers(actor, targetActor(), "osr", item); notes = [...notes, ...sm.notes];
    notes.push(...attackNotes(item));
    const mr = masteryFor(actor, item); if (mr) notes.push(`${L("MARCA.Mastery.Title")}: ${mr.levelName}${mr.row.extra && Object.keys(mr.row.extra).length ? " — " + summaryOf({ atk: 0, dmg: "", extra: mr.row.extra }) : ""}`);
    const roll = await new Roll("1d20 + @mod + @b + @c", { mod, b: w.bonus + s.attackBonus + (mr?.row.atk ?? 0), c: circ + sm.mod }).evaluate();
    await consumeAim(actor);
    const crit = critOn(), nat = roll.dice[0].total, ac = targetAC(), hitAC = s.thac0Eff - roll.total, isCrit = nat >= critMin(item);
    const hit = (crit && isCrit) || (!(crit && nat === 1) && ac !== undefined && roll.total >= s.thac0Eff - ac);
    const outcome = crit && isCrit ? { type: "crit", label: L("MARCA.Chat.Crit") } : crit && nat === 1 ? { type: "fumble", label: L("MARCA.Chat.Fumble") }
      : ac !== undefined ? { type: hit ? "success" : "fail", label: hitTxt(hit) } : { type: "info", label: `${L("MARCA.HitsAC")} ${Math.max(hitAC, s.thac0Eff - 20)}` };
    const msg = await card({ actor, item, title: item.name, subtitle: L("MARCA.Chat.Attack"), icon: ICONS.attack, roll, targets: currentTargets(),
      rows: [ascAC() ? ["BA", sgn(19 - s.thac0Eff)] : ["THAC0", s.thac0Eff], ...(ac !== undefined ? [[L("MARCA.Chat.TargetAC"), acShow(ac)], [tr("marca-del-este.UI.TiradaMinima"), s.thac0Eff - ac]] : []), ...(circ ? [[L("MARCA.Circumstance"), sgn(circ)]] : []), ...notes.map(n => ["•", n])], outcome });
    return followUp(osr, actor, item, msg, crit && isCrit ? true : crit && nat === 1 ? false : ac !== undefined ? hit : undefined);
  },
  async rollDamage(actor, item) {
    const mod = item.system.ranged ? 0 : actor.system.abilities.fue.mod;
    const xm = await extraMod(item.name); if (xm === null) return;
    const mr = masteryFor(actor, item); let dice = mr?.row.dmg || item.system.damage, bolt = false;
    if (hasProp(item, "relampagueante")) { bolt = !!(await foundry.applications.api.DialogV2.confirm({ window: { title: item.name }, content: `<p>${L("MARCA.Magic.BoltAsk")}</p>`, rejectClose: false })); if (bolt) dice += " + 1d6 + 10"; }
    const roll = await new Roll(`max(1, ${dice} + @m + @b + @x)`, { m: mod, b: item.system.bonus, x: xm }).evaluate();
    const targets = currentTargets();
    const msg = await card({ actor, item, title: item.name, subtitle: L("MARCA.Damage"), icon: ICONS.damage, roll, targets, rows: [...extraRow(xm), ...(bolt ? [[L("MARCA.Magic.Lightning"), "+1d6+10"]] : []), ...(mr?.row.dmg ? [[`${L("MARCA.Mastery.Title")} (${mr.levelName})`, mr.row.dmg]] : [])],
      buttons: damageButtons(roll.total) });
    await autoApply(actor, roll.total);
    await rollExtras(actor, item);
    return msg;
  }
};

export const d20 = {
  id: "d20", modOf: d20mod,
  prepare(sys, actor) {
    const A = sys.abilities, v = CONFIG.MARCA.variant, c1 = sys.class1, c2 = sys.class2, sp = sys.speciesItem;
    for (const [k, a] of Object.entries(A)) {
      a.mod = d20mod(a.value);
      a.isPrimary = a.primary || c1?.system.primaryAbility === k;
      a.speciesTotal = a.species;   // «Esp»: otros bonificadores de especie a las tiradas (la especie ya modifica la puntuación)
    }
    sys.level2 = c2 ? Math.floor(sys.details.level / 2) : 0;
    const spMove = sp?.system.movement || 0;   // rango de movimiento de la especie (humano 10, enano 6…) mientras no se haya cambiado a mano
    if (spMove > 0 && sys.movement === 12) sys.movement = spMove;
    const w = common(sys, actor);
    const lc = A.fue.value + (A.fue.isPrimary ? 3 : 0) + (A.fue.isPrimary && A.con.isPrimary ? 3 : 0);
    const ve = Math.round((w.filter(i => !i.system.container).reduce((t, i) => t + i.system.ve * i.system.quantity, 0) + sys.coinCount / v.coinsPerUnit) * 100) / 100;
    const cat = ve <= lc ? "ligera" : ve <= lc * 3 ? "media" : "sobrecarga";
    sys.encumbrance = { value: ve, max: lc, cat, pct: Math.min(100, Math.round(100 * ve / (lc * 3 || 1))) };
    sys.moveEff = cat === "ligera" ? sys.movement : cat === "media" ? Math.max(3, sys.movement - 3) : 3;
    sys.dexPenalty = cat === "media" ? -2 : 0; sys.dexAutoFail = cat === "sobrecarga";
    const armors = equipped(actor, "armor");
    sys.armorPenalty = armors.reduce((t, i) => t + i.system.checkPenalty, 0);
    const cap = armors.reduce((m, i) => Math.min(m, i.system.maxDex), 99);
    let des = Math.min(A.des.mod, cap);
    if (cat === "sobrecarga") des = Math.min(0, des);
    const noBody = !equipped(actor, "armor").some(i => (i.system.slot || "body") === "body" && i.system.acBonus > 0);
    const innate = noBody ? Math.max(sp?.system.acNoArmor || 0, (c1?.system.acTable ? rowFor(c1, sys.details.level).ac - 10 : 0)) : 0;   // especie (Semiorco) o CA por nivel de la clase (Místico)
    sys.ac.value = 10 + des + armorSum(actor) + innate + sys.ac.bonus + acStance(actor, "d20");
    sys.acShown = sys.ac.value;   // el escudo de la cabecera de la hoja muestra acShown
    sys.hp.deathAt = -10; sys.saveBonus = saveBonus(actor);
    const f = CONFIG.MARCA.hdFaces, d1 = c1?.system.hitDie || sys.details.hd, d2 = c2?.system.hitDie || 0;
    const i = f.indexOf(d1), j = f.indexOf(d2);
    // Crónicas: dado hasta el nivel 10, PG fijos en los niveles 11-12 (valor de la clase o de la tabla multiclase) y nada a partir del 13
    sys.hdEff = (i >= 0 && j >= 0) ? [...CONFIG.MARCA.hdMatrix[i][j], 11] : [d1, c1?.system.hpFixed || null, c1?.system.hpFixedFrom || 11];
    const ba = (cls, lvl) => rowFor(cls, lvl)?.ba ?? 0;
    sys.ba = Math.max(ba(c1, sys.details.level), ba(c2, sys.level2));
    sys.savesAuto = false; sys.thac0Auto = false; sys.thac0Eff = 0;
    sys.extras = [{ label: tr("marca-del-este.UI.MovimientoMAsalto"), value: sys.moveEff }, { label: tr("marca-del-este.UI.MarchaDeprisa2"), value: sys.moveEff * 2 }, { label: tr("marca-del-este.UI.Correr4"), value: sys.moveEff * 4 },
      { label: tr("marca-del-este.UI.LimiteDeCargaLc"), value: lc }];
    prepareExtSkills(sys, { points: false });
  },
  async roll(actor, key, kind) {
    const sit = situational(actor, kind === "save" ? "save" : "check");
    const dlg = await foundry.applications.api.DialogV2.prompt({ window: { title: L(`MARCA.Abilities.${key}`) }, rejectClose: false,
      content: `<div class="form-group"><label>${L("MARCA.GD")}</label><input type="number" name="n" value="1" autofocus></div>
        <div class="form-group"><label>${tr("marca-del-este.UI.SumarNivelSiNoLaAccion")}</label><input type="checkbox" name="lvl" checked></div>
        <div class="marca-circ">${sitRows(sit)}</div>`,
      ok: { label: L("MARCA.Roll"), callback: (ev, btn) => ({ gd: Number(btn.form.elements.n.value), lvl: btn.form.elements.lvl.checked, ...(() => { const p = sitPick(sit, btn.form.elements); return { sit: p.total, sitNotes: p.notes }; })() }) } });
    if (!dlg) return;
    const { gd, lvl } = dlg;
    const s = actor.system, a = s.abilities[key];
    const fixed = game.settings.get("marca-del-este", "fixedND");
    const nd = fixed ? 15 + gd : (a.isPrimary ? 12 : 18) + gd;
    const catBonus = fixed ? (a.isPrimary ? 3 : -3) : 0;
    const pen = key === "des" ? s.dexPenalty + s.armorPenalty : 0;
    const roll = await new Roll("1d20 + @m + @l + @sp + @c + @p + @e + @x", { m: a.mod, l: lvl ? s.details.level : 0, sp: a.speciesTotal, c: catBonus, p: pen, e: kind === "save" ? s.saveBonus : 0, x: dlg.sit || 0 }).evaluate();
    const ok = !(key === "des" && s.dexAutoFail) && roll.total >= nd;
    const name = kind === "save" ? `${L("MARCA.Save")}: ${L("MARCA.Abilities." + key)}` : L("MARCA.Abilities." + key);
    return card({ actor, title: L("MARCA.Abilities." + key), subtitle: kind === "save" ? L("MARCA.Save") : L("MARCA.Chat.Check"), icon: kind === "save" ? ICONS.save : ICONS.check, roll,
      rows: [["ND", nd], [L("MARCA.Chat.Category"), a.isPrimary ? "CP" : "CS"], ...(lvl ? [] : [[tr("marca-del-este.UI.Nivel"), tr("marca-del-este.UI.NoSeSuma")]]), ...(pen ? [[L("MARCA.Chat.Penalty"), sgn(pen)]] : []), ...(dlg.sit ? [[dlg.sitNotes.join(", "), sgn(dlg.sit)]] : []), ...(key === "des" && s.dexAutoFail ? [[L("MARCA.Overloaded"), "✗"]] : [])],
      outcome: { type: ok ? "success" : "fail", label: ok ? L("MARCA.Success") : L("MARCA.Failure") } });
  },
  rollAbility(actor, key) { return this.roll(actor, key, "check"); },
  rollSave(actor, key) { return this.roll(actor, key, "save"); },
  async rollAttack(actor, item, { ask } = {}) {
    takeShift();
    const s = actor.system, w = item.system;
    let circ = 0, useDex = false, notes = [];
    if (ask) { const r = await circDialog(item.name, "d20", situational(actor, "attack")); if (!r) return; ({ circ, useDex, notes } = r); }
    const mod = (w.ranged || useDex) ? s.abilities.des.mod + s.dexPenalty + s.armorPenalty : s.abilities.fue.mod;
    const sm = attackModifiers(actor, targetActor(), "d20", item); notes = [...notes, ...sm.notes];
    const roll = await new Roll("1d20 + @mod + @ba + @b + @c", { mod, ba: s.ba + s.attackBonus, b: w.bonus, c: circ + sm.mod }).evaluate();
    await consumeAim(actor);
    const nat = roll.dice[0].total, ac = targetAC();
    const crit = critOn();
    const hit = (crit && nat === 20) || (!(crit && nat === 1) && ac !== undefined && roll.total >= ac);
    const outcome = crit && nat === 20 ? { type: "crit", label: L("MARCA.Chat.Crit") } : crit && nat === 1 ? { type: "fumble", label: L("MARCA.Chat.Fumble") }
      : ac !== undefined ? { type: hit ? "success" : "fail", label: hitTxt(hit) } : { type: "info", label: L("MARCA.NoTarget") };
    const msg = await card({ actor, item, title: item.name, subtitle: L("MARCA.Chat.Attack"), icon: ICONS.attack, roll, targets: currentTargets(),
      rows: [["BA", sgn(s.ba + s.attackBonus)], ...(ac !== undefined ? [[L("MARCA.Chat.TargetAC"), ac]] : []), ...(circ ? [[L("MARCA.Circumstance"), sgn(circ)]] : []), ...notes.map(n => ["•", n])], outcome });
    return followUp(d20, actor, item, msg, crit && nat === 20 ? true : crit && nat === 1 ? false : ac !== undefined ? hit : undefined);
  },
  async rollDamage(actor, item) {
    const w = item.system, useStr = !w.ranged || w.thrown;
    const xm = await extraMod(item.name); if (xm === null) return;
    const roll = await new Roll(`${w.damage} + @m + @b + @x`, { m: useStr ? actor.system.abilities.fue.mod : 0, b: w.bonus, x: xm }).evaluate();
    const targets = currentTargets();
    const msg = await card({ actor, item, title: item.name, subtitle: L("MARCA.Damage"), icon: ICONS.damage, roll, targets, rows: extraRow(xm),
      buttons: damageButtons(roll.total) });
    await autoApply(actor, roll.total);
    await rollExtras(actor, item);
    return msg;
  }
};
/* ---------- La Marca Estelar: CA ascendente (10 + armadura + DES), ataque 1d20 + BA, 5 salvaciones (1d20 ≥ valor), habilidades 1d6 ≤ nivel ---------- */
const emod = v => (v <= 3 ? -3 : v <= 17 ? BX[band(v)] : 3 + Math.floor((v - 18) / 2));
const einit = v => (v <= 5 ? -1 : v <= 8 ? 0 : v <= 15 ? 1 : v <= 19 ? 2 : 2 + Math.floor((v - 18) / 4));
/** Característica de Mutación (MUT) y Psiónica (PSI): niveles y tiradas iniciales */
const MUTT = v => { const b = band(v), x = v >= 18 ? Math.floor((v - 18) / 2) : 0; return { nmut: [0, 1, 1, 2, 3, 4, 5][b] + x, rolls: [0, 1, 2, 3, 4, 5, 6][b] + x, deform: [0, 0, 0, 0, 1, 2, 3][b] + x }; };
const PSIT = v => { const b = band(v), x = v >= 18 ? Math.floor((v - 18) / 2) : 0; return { npp: [-2, -1, 0, 1, 2, 3, 4][b] + x, powers: [0, 0, 0, 1, 2, 3, 4][b] + x, deform: [0, 0, 0, 0, 0, 1, 2][b] + x }; };
export const SKILL_BASE = (sys, sk) => (sk.base ? sys.abilities[sk.base].mod : 0);
export const estelar = {
  ...osr, id: "estelar", modOf: v => emod(v),
  prepare(sys, actor) {
    const A = sys.abilities, v = CONFIG.MARCA.variant;
    for (const [k, a] of Object.entries(A)) { a.mod = emod(a.value); a.isPrimary = a.primary || sys.class1?.system.primaryAbility?.toLowerCase().includes(k) ; a.speciesTotal = 0; }
    A.des.init = einit(A.des.value); A.des.acMod = A.des.mod; A.car.react = 0;
    const armors = equipped(actor, "armor"), cap = armors.reduce((m, i) => Math.min(m, i.system.maxDex), 99);
    sys.level2 = 0;
    sys.ac.value = 10 + Math.min(A.des.mod, cap) + armorSum(actor) + sys.ac.bonus + acStance(actor, "estelar");
    sys.hp.deathAt = -3; sys.saveBonus = saveBonus(actor);
    const row = rowFor(sys.class1, sys.details.level);
    sys.savesAuto = !!row?.saves?.length;
    if (sys.savesAuto) CONFIG.MARCA.saves.forEach((k, i) => (sys.saves[k] = row.saves[i]));
    sys.thac0Auto = true; sys.thac0Eff = 0; sys.ascAC = true; sys.altAC = false; sys.acShown = sys.ac.value;
    sys.ba = row?.ba ?? sys.attackBonus; sys.baShown = sys.ba + sys.attackBonus;
    const c1 = sys.class1?.system, hasFix = c1?.hpFixed > 0;
    sys.hdEff = [c1?.hitDie || sys.details.hd, hasFix ? c1.hpFixed : null, hasFix ? c1.hpFixedFrom : 10];
    sys.maxLevel = c1?.maxLevel || 0;
    // Movimiento: 9 + bono de DES; carga pesada desde 4 × FUE kg (movimiento a la mitad)
    const w = common(sys, actor);
    const value = Math.round((w.reduce((s, i) => s + i.system.weight * i.system.quantity, 0) + sys.coinCount / v.coinsPerUnit) * 100) / 100;
    const heavy = sys.capacity > 0 ? sys.capacity : 4 * A.fue.value, cat = value > heavy ? "pesada" : "ligera";
    sys.encumbrance = { value, max: heavy * 2, heavy, cat, over: false, pct: Math.min(100, Math.round(100 * value / (heavy * 2 || 1))) };
    sys.moveEff = cat === "pesada" ? Math.floor(sys.movement / 2) : sys.movement; sys.dexAutoFail = false; sys.dexPenalty = 0; sys.armorPenalty = 0;
    // MUT, PSI y puntos de poder
    const m = MUTT(sys.est.mut), p = PSIT(sys.est.psi), lvl = sys.details.level, ex = row?.extra ?? [];
    const psy = /ps[ií]quic/i.test(sys.class1?.name ?? "");
    sys.est.nmut = m.nmut; sys.est.npp = p.npp + (psy ? Math.floor(lvl / 2) : 0);
    if (psy && ex.length >= 2) sys.est.pp.max = ex[1];
    sys.est.psyClass = psy; sys.est.mutClass = /mutante/i.test(sys.class1?.name ?? "");
    sys.extras = [
      { label: tr("marca-del-este.UI.AtaqueYDanoCuerpoACuerpo"), value: sgn(A.fue.mod) }, { label: tr("marca-del-este.UI.CaYAtaqueADistanciaDes"), value: sgn(A.des.mod) },
      { label: tr("marca-del-este.UI.IniciativaDes"), value: sgn(A.des.init) }, { label: tr("marca-del-este.UI.PvPorNivelYAguanteCon"), value: sgn(A.con.mod) }, { label: tr("marca-del-este.UI.TsContraPsionicaSab"), value: sgn(A.sab.mod) },
      { label: tr("marca-del-este.UI.IdiomasInt"), value: [0, 0, 1, 1, 2, 3, 4][band(A.int.value)] + (A.int.value >= 18 ? Math.floor((A.int.value - 18) / 2) : 0) },
      { label: tr("marca-del-este.UI.AyudantesMaxMoralCar"), value: `${[1, 2, 3, 4, 5, 6, 7][band(A.car.value)]} / ${[4, 5, 6, 7, 8, 9, 10][band(A.car.value)]}` },
      { label: tr("marca-del-este.UI.Movimiento9Des"), value: sys.moveEff }];
    // Habilidades: valor inicial por característica + puntos gastados (máx. 5); puntos disponibles = clase + INT
    const classSkills = new Set((sys.class1?.system.skills ?? []).map(x => x.toLowerCase()));
    const intPts = [0, 0, 0, 1, 2, 4, 6][band(A.int.value)] + (A.int.value >= 18 ? 2 * Math.floor((A.int.value - 18) / 2) : 0);
    let spent = 0;
    sys.skillList = CONFIG.MARCA.skills.filter(k => !k.cls || classSkills.has(k.label.toLowerCase()) || sys.est.skills[k.key] > 0).map(k => {
      const base = SKILL_BASE(sys, k), pts = sys.est.skills[k.key]; spent += pts;
      return { ...k, base: base, spent: pts, level: Math.clamp(base + pts, 0, 5), allowed: !k.cls || classSkills.has(k.label.toLowerCase()) };
    });
    sys.skillPoints = { total: (row?.sp ?? 0) + intPts, spent }; sys.skillPoints.left = sys.skillPoints.total - spent;
  },
  async rollSkill(actor, key) {
    const k = actor.system.skillList.find(s => s.key === key); if (!k) return;
    const xm = await extraMod(k.label); if (xm === null) return;
    const roll = await new Roll("1d6 + @x", { x: xm }).evaluate(), nat = roll.dice[0].total;
    const ok = nat !== 6 && k.level > 0 && roll.total <= k.level;   // un 6 siempre falla
    return card({ actor, title: k.label, subtitle: L("MARCA.Chat.Skill"), icon: ICONS.check, roll,
      rows: [[L("MARCA.Chat.Target"), `≤ ${k.level}`], ...extraRow(xm)], outcome: { type: ok ? "success" : "fail", label: ok ? L("MARCA.Success") : L("MARCA.Failure") } });
  },
  /** TS: 1d20 ≥ valor; SAB modifica la psiónica */
  async rollSave(actor, key) {
    const s = actor.system, target = s.saves[key], magic = key === "psionica" ? s.abilities.sab.mod : 0;
    const xm = await extraMod(L("MARCA.Saves." + key)); if (xm === null) return;
    const roll = await new Roll("1d20 + @m + @e + @x", { m: magic, e: s.saveBonus ?? 0, x: xm }).evaluate();
    const ok = roll.total >= target;
    return card({ actor, title: L("MARCA.Saves." + key), subtitle: L("MARCA.Chat.SaveOSR"), icon: ICONS.save, roll,
      rows: [[L("MARCA.Chat.Target"), `${target}+`], ...(magic ? [[L("MARCA.Abilities.sab"), sgn(magic)]] : []), ...extraRow(xm)], outcome: { type: ok ? "success" : "fail", label: ok ? L("MARCA.Success") : L("MARCA.Failure") } });
  },
  /** Característica: 1d20 con dificultad ajustada por el Narrador (≤ valor), como en Aventuras */
  async rollAbility(actor, key) {
    const adj = await askNumber(L(`MARCA.Abilities.${key}`), L("MARCA.Difficulty"), 0); if (adj === null) return;
    const val = actor.system.abilities[key].value, roll = await new Roll("1d20 + @a", { a: adj }).evaluate(), ok = roll.total <= val;
    return card({ actor, title: L("MARCA.Abilities." + key), subtitle: L("MARCA.Chat.CheckOSR"), icon: ICONS.check, roll,
      rows: [[L("MARCA.Chat.Target"), `≤ ${val}`], ...(adj ? [[L("MARCA.Chat.Adjust"), sgn(adj)]] : [])], outcome: { type: ok ? "success" : "fail", label: ok ? L("MARCA.Success") : L("MARCA.Failure") } });
  },
  async rollAttack(actor, item, { ask } = {}) {
    takeShift();
    const s = actor.system, w = item.system, A = s.abilities;
    let circ = 0, useDex = false, notes = [];
    if (ask) { const r = await circDialog(item.name, "estelar", situational(actor, "attack")); if (!r) return; ({ circ, useDex, notes } = r); }
    const mod = (w.ranged || useDex) ? A.des.mod : A.fue.mod;
    const sm = attackModifiers(actor, targetActor(), "estelar", item); notes = [...notes, ...sm.notes];
    const roll = await new Roll("1d20 + @mod + @ba + @b + @c", { mod, ba: s.ba + s.attackBonus, b: w.bonus, c: circ + sm.mod }).evaluate();
    await consumeAim(actor);
    const nat = roll.dice[0].total, ac = targetAC(), crit = critOn();
    const hit = (crit && nat === 20) || (!(crit && nat === 1) && ac !== undefined && roll.total >= ac);
    const outcome = crit && nat === 20 ? { type: "crit", label: L("MARCA.Chat.Crit") } : crit && nat === 1 ? { type: "fumble", label: L("MARCA.Chat.Fumble") }
      : ac !== undefined ? { type: hit ? "success" : "fail", label: hitTxt(hit) } : { type: "info", label: L("MARCA.NoTarget") };
    const msg = await card({ actor, item, title: item.name, subtitle: L("MARCA.Chat.Attack"), icon: ICONS.attack, roll, targets: currentTargets(),
      rows: [["BA", sgn(s.ba + s.attackBonus)], ...(ac !== undefined ? [[L("MARCA.Chat.TargetAC"), ac]] : []), ...(circ ? [[L("MARCA.Circumstance"), sgn(circ)]] : []), ...notes.map(n => ["•", n])], outcome });
    s._lastCrit = crit && nat === 20;
    return followUp(estelar, actor, item, msg, crit && nat === 20 ? true : crit && nat === 1 ? false : ac !== undefined ? hit : undefined);
  },
  /** Daño: FUE solo en melé; un crítico (20 natural) dobla el daño */
  async rollDamage(actor, item) {
    const w = item.system, useStr = !w.ranged || w.thrown, xm = await extraMod(item.name); if (xm === null) return;
    const crit = !!actor.system._lastCrit; actor.system._lastCrit = false;
    const base = `max(1, ${w.damage} + @m + @b + @x)`;
    const roll = await new Roll(crit ? `2 * ${base}` : base, { m: useStr ? actor.system.abilities.fue.mod : 0, b: w.bonus, x: xm }).evaluate();
    const msg = await card({ actor, item, title: item.name, subtitle: L("MARCA.Damage"), icon: ICONS.damage, roll, targets: currentTargets(), rows: [...extraRow(xm), ...(crit ? [[L("MARCA.Chat.Crit"), "×2"]] : [])], buttons: damageButtons(roll.total) });
    await autoApply(actor, roll.total);
    await rollExtras(actor, item);
    return msg;
  }
};
export const ENGINES = { osr, d20, estelar };

registraDatos({ CIRC });
