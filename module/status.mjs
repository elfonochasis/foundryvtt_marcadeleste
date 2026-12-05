/* Estados de combate: condiciones en el HUD del token con efecto mecánico sobre ataques y CA, y moral automática */
import { card, ICONS } from "./chat.mjs";
const L = k => game.i18n.localize(k);
const GI = "systems/marca-del-este/icons/gi/status";
const ICON = { ciego: "blindfold", sordo: "hearing-disabled", paralizado: "frozen-block", petrificado: "stone-pile", dormido: "night-sleep", aturdido: "stun-grenade",
  asustado: "terror", envenenado: "poison-bottle", enfermo: "skull-crossed-bones", postrado: "falling", indefenso: "knockout", invisible: "invisible",
  inmovilizado: "grab", silenciado: "silenced", confuso: "spiral-bloom", hechizado: "broken-heart", defensiva: "defensive-wall", carga: "charging-bull",
  apuntando: "crosshair", sangrando: "bleeding-wound" };
export const STATUS_IDS = Object.keys(ICON);
/* Indefensos: se les golpea con la máxima ventaja */
const HELPLESS = ["paralizado", "petrificado", "dormido", "indefenso", "unconscious"];

export function has(actor, id) { return !!actor?.effects?.some(e => !e.disabled && e.statuses?.has(id)); }
export const hasAny = (actor, ids) => ids.some(i => has(actor, i));

/** Registra las condiciones en el HUD del token (conserva "muerto" e "inconsciente" del núcleo). */
/** Lista de condiciones del HUD como array: en v13 CONFIG.statusEffects es un array y en v14 un objeto indexado por id. */
export function statusList() {
  const c = CONFIG.statusEffects;
  return Array.isArray(c) ? c : Object.entries(c ?? {}).map(([id, s]) => ({ ...s, id: s.id ?? id }));
}
export function registerStatuses() {
  const keep = statusList().filter(s => ["dead", "unconscious"].includes(s.id));
  const mine = STATUS_IDS.map(id => ({ id, name: `MARCA.Status.${id}`, img: `${GI}/${ICON[id]}.svg`, description: `MARCA.StatusHint.${id}` }));
  const all = [...keep, ...mine];
  if (Array.isArray(CONFIG.statusEffects)) CONFIG.statusEffects = all;                                   // Foundry v13
  else CONFIG.statusEffects = Object.fromEntries(all.map(({ id, ...rest }) => [id, { id, ...rest }]));    // Foundry v14: objeto por id
}

/** Modificador al ataque por los estados del atacante y del defensor. Devuelve { mod, notes } */
export function attackModifiers(attacker, target, engine, weapon) {
  let mod = 0; const notes = [];
  const add = (v, txt) => { mod += v; notes.push(`${txt} ${v > 0 ? "+" : "−"}${Math.abs(v)}`); };
  if (engine === "osr" || engine === "estelar") {
    if (has(attacker, "ciego")) add(-4, L("MARCA.Status.ciego"));
    if (has(attacker, "carga")) add(2, L("MARCA.Status.carga"));
    if (engine === "estelar" && has(attacker, "defensiva")) add(-4, L("MARCA.Status.defensiva"));
  } else {
    if (has(attacker, "ciego")) add(-10, L("MARCA.Status.ciego"));
    if (has(attacker, "defensiva")) add(-4, L("MARCA.Status.defensiva"));
    if (target) {
      if (has(target, "invisible")) add(-10, `${L("MARCA.Status.invisible")} (${L("MARCA.Target")})`);
      else if (hasAny(target, HELPLESS)) add(10, `${L("MARCA.Target")}: ${L("MARCA.Status.indefenso")}`);
      else if (hasAny(target, ["ciego", "postrado"])) add(5, `${L("MARCA.Target")}: ${L("MARCA.Status.ciego")}/${L("MARCA.Status.postrado")}`);
      else if (hasAny(target, ["aturdido", "asustado"])) add(2, `${L("MARCA.Target")}: ${L("MARCA.Status.aturdido")}/${L("MARCA.Status.asustado")}`);
    }
  }
  if (has(attacker, "apuntando")) add(/ballesta/i.test(weapon?.name ?? "") ? 8 : 4, L("MARCA.Status.apuntando"));
  return { mod, notes };
}
/** Modificador a la CA por posturas */
export function acStance(actor, engine) {
  if (engine === "estelar") return (has(actor, "defensiva") ? 2 : 0) - (has(actor, "carga") ? 4 : 0);   // CA ascendente
  if (engine === "osr") return has(actor, "carga") ? 4 : 0;           // CA descendente: peor
  return has(actor, "defensiva") ? 2 : 0;                              // CA ascendente: mejor
}
/** Apuntar solo dura hasta el siguiente ataque */
export async function consumeAim(actor) { if (has(actor, "apuntando")) await actor.toggleStatusEffect?.("apuntando", { active: false }); }

/* ---------- Hooks: inconsciente/muerto automático y moral ---------- */
const ID = "marca-del-este";
async function syncVitals(actor) {
  const hp = actor.system.hp, dead = hp.value <= hp.deathAt, down = hp.value <= 0 && !dead;
  const set = (id, on) => has(actor, id) !== on && actor.toggleStatusEffect(id, { active: on, overlay: id === "dead" });
  if (actor.type === "npc") return set("dead", hp.value <= 0);
  await set("dead", dead); await set("unconscious", down);
}
async function checkMorale(actor) {
  const combat = game.combat; if (!combat?.started || !game.settings.get(ID, "autoMorale")) return;
  const me = combat.combatants.find(c => c.actorId === actor.id); if (!me) return;
  const disp = me.token?.disposition ?? -1;
  const group = combat.combatants.filter(c => c.actor?.type === "npc" && (c.token?.disposition ?? -1) === disp);
  const total = group.length, dead = group.filter(c => c.actor.system.hp.value <= 0).length;
  const d20 = CONFIG.MARCA.variant.like === "d20";
  const flags = foundry.utils.deepClone(combat.getFlag(ID, "moral") ?? {}), f = flags[disp] ??= { first: false, half: false };
  let reason = "";
  if (dead >= 1 && !f.first) { f.first = true; reason = L("MARCA.Moral.First"); }
  if (total > 1 && (d20 ? dead * 2 > total : dead * 2 >= total) && !f.half) { f.half = true; reason = L("MARCA.Moral.Half"); }
  if (!reason) return;
  await combat.setFlag(ID, "moral", flags);
  const alive = group.find(c => c.actor.system.hp.value > 0)?.actor; if (!alive) return;
  const { morale } = await import("./macros.mjs");
  await card({ title: L("MARCA.Morale"), subtitle: reason, icon: ICONS.reaction });
  return morale(alive.system.morale || null, alive);
}
export function registerStatusHooks() {
  Hooks.on("updateActor", (actor, changes, opts, userId) => {
    if (foundry.utils.getProperty(changes, "system.hp.value") === undefined) return;
    if (game.user.id === userId) syncVitals(actor);
    if (actor.type === "npc" && actor.system.hp.value <= 0 && game.users.activeGM?.isSelf) checkMorale(actor);
  });
}
