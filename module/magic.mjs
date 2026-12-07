/* Objetos mágicos: propiedades de armas del Compendio (cap. «Tipos de armas mágicas») y modificadores de características de objetos. */
const L = k => game.i18n.localize(k);
const norm = s => String(s ?? "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
/** Propiedades conocidas: clave → nota de la tirada de ataque (si la hay). */
export const WEAPON_PROPS = ["afilada", "defensiva", "vorpalina", "mortal", "relampagueante", "iniciativa", "arrojadiza", "luz", "detectar muertos vivientes"];
/** ¿Tiene el arma la propiedad? Busca la palabra en el campo «magic» (separado por comas o espacios): «De iniciativa» → iniciativa. */
export const hasProp = (item, key) => norm(item.system?.magic).includes(key);
/** Armas equipadas con «Defensiva»: −2 a la categoría de armadura (+2 al bonificador de armadura). */
export const defensiveBonus = actor => actor.items.filter(i => i.type === "weapon" && i.system.equipped && hasProp(i, "defensiva")).length * 2;
/** Intervalo de crítico: las armas vorpalinas dobles críticos con 19 o 20. */
export const critMin = item => (hasProp(item, "vorpalina") ? 19 : 20);
/** Notas que se añaden a la tirada de ataque según las propiedades del arma. */
export function attackNotes(item) {
  const n = [];
  for (const [k, key] of [["defensiva", "Defensive"], ["vorpalina", "Vorpal"], ["mortal", "Deadly"], ["relampagueante", "Lightning"], ["iniciativa", "Initiative"], ["arrojadiza", "Returning"]])
    if (hasProp(item, k)) n.push(L(`MARCA.Magic.${key}`));
  return n;
}
/** Objetos equipados que fijan («set») o suman («add») una característica. Se aplica sobre el valor derivado. */
export function applyAbilityMods(actor, abilities) {
  const mods = actor.items.filter(i => i.system?.equipped && i.system.abilityMods?.length).flatMap(i => i.system.abilityMods);
  for (const m of mods.filter(m => m.mode === "set")) if (abilities[m.ability] && m.value > abilities[m.ability].value) abilities[m.ability].value = m.value;   // «fija» solo si mejora
  for (const m of mods.filter(m => m.mode === "add")) if (abilities[m.ability]) abilities[m.ability].value += m.value;
}
