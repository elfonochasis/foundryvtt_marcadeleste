/* Maestría en armas (regla opcional del Compendio, cap. 5 — solo Aventuras).
   El aventurero no domina ninguna arma al empezar: gasta «opciones en armas» (según clase y nivel) en aprender un arma a nivel básico
   o en subir el nivel de maestría de un arma que ya conoce (Sin entrenar 0, Básico 1, Entrenado 2, Experto 3, Maestro 4, Gran Maestro 5).
   Cada nivel de maestría de un arma cuesta 1 opción por nivel (un arma a nivel Experto cuesta 3). */
import { MASTERY_TABLES } from "./mastery-data.mjs";
import { registraDatos } from "./i18n.mjs";
const L = k => game.i18n.localize(k);
export { MASTERY_TABLES };
export const LEVELS = ["Sin entrenar", "Básico", "Entrenado", "Experto", "Maestro", "Gran Maestro"];
/** [nivel de personaje a partir del cual vale, guerreros, resto de clases] */
export const OPTIONS = [[1, 4, 2], [3, 5, 3], [6, 6, 4], [9, 7, 5], [11, 8, 6], [15, 9, 7], [19, 10, 7], [23, 11, 8], [27, 12, 8], [30, 13, 9], [33, 14, 9], [36, 15, 10]];
const norm = s => String(s ?? "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/\s*\(.*\)\s*$/, "").trim();

export const masteryOn = () => { try { return !!game.settings.get("marca-del-este", "weaponMastery"); } catch { return false; } };
/** Opciones en armas disponibles según la clase (Guerrero o el resto) y el nivel. */
export function masteryOptions(level, warrior) {
  let n = 0; for (const [lv, w, o] of OPTIONS) if (level >= lv) n = warrior ? w : o;
  return n;
}
export const isWarrior = cls => /^guerrero/i.test(cls?.name ?? "");
export const tableByTitle = title => MASTERY_TABLES.find(t => t.title === title);
/** Tabla de maestría que corresponde a un arma: la indicada en la propia arma o la que coincide por nombre. */
export function tableFor(item) {
  const forced = item.system?.mastery; if (forced) return tableByTitle(forced) ?? null;
  const n = norm(item.name); return MASTERY_TABLES.find(t => t.names.some(a => norm(a) === n)) ?? null;
}
/** Derivados: `sys.mastery` con las opciones totales/gastadas y la fila activa de cada arma aprendida. */
export function prepareMastery(sys) {
  const list = (sys.masteries ?? []).map((m, index) => {
    const table = tableByTitle(m.weapon), level = Math.clamp(m.level, 0, 5), row = table?.rows[level];
    return { index, weapon: m.weapon, level, levelName: LEVELS[level], table, row, summary: row ? summaryOf(row) : "" };
  });
  const total = masteryOptions(sys.details.level, isWarrior(sys.class1)), spent = list.reduce((t, m) => t + m.level, 0);
  sys.mastery = { list, total, spent, left: total - spent, over: spent > total, firstLevel: sys.details.level < 2 && list.some(m => m.level > 1) };
}
const sgn = n => (n >= 0 ? `+${n}` : `${n}`);
export function summaryOf(row) {
  const bits = []; if (row.atk) bits.push(`${L("MARCA.Mastery.Attack")} ${sgn(row.atk)}`); if (row.dmg) bits.push(`${L("MARCA.Damage")} ${row.dmg}`);
  for (const [k, v] of Object.entries(row.extra)) bits.push(v === "A" ? k : `${k}: ${v}`);
  return bits.join(" · ");
}
/** Fila de maestría que se aplica al usar `item`, o null si la regla está desactivada o el arma no tiene tabla. */
export function masteryFor(actor, item) {
  if (!masteryOn() || !actor.system.mastery) return null;
  const table = tableFor(item); if (!table) return null;
  const m = actor.system.mastery.list.find(x => x.weapon === table.title), level = m?.level ?? 0;
  return { table, level, levelName: LEVELS[level], row: table.rows[level], learned: !!m };
}
export function addMastery(actor, weapon, level = 1) {
  const list = foundry.utils.deepClone(actor.system.masteries ?? []);
  if (list.some(m => m.weapon === weapon)) return ui.notifications.warn(game.i18n.format("MARCA.Mastery.Already", { name: weapon }));
  list.push({ weapon, level }); return actor.update({ "system.masteries": list });
}
export function removeMastery(actor, index) {
  const list = foundry.utils.deepClone(actor.system.masteries ?? []); list.splice(index, 1); return actor.update({ "system.masteries": list });
}
/** Diálogo para elegir el tipo de arma que se aprende (a nivel básico). Sugiere las armas del personaje primero. */
export async function addMasteryDialog(actor) {
  const have = new Set((actor.system.masteries ?? []).map(m => m.weapon));
  const mine = new Set(actor.items.filter(i => i.type === "weapon").map(i => tableFor(i)?.title).filter(Boolean));
  const opt = t => `<option value="${t.title}">${t.title}</option>`, free = MASTERY_TABLES.filter(t => !have.has(t.title));
  const r = await foundry.applications.api.DialogV2.prompt({ window: { title: L("MARCA.Mastery.Add") }, rejectClose: false,
    content: `<div class="form-group"><label>${L("MARCA.Mastery.Weapon")}</label><select name="w">
      ${[...mine].filter(t => !have.has(t)).length ? `<optgroup label="${L("MARCA.Mastery.Mine")}">${free.filter(t => mine.has(t.title)).map(opt).join("")}</optgroup>` : ""}
      <optgroup label="${L("MARCA.Mastery.All")}">${free.filter(t => !mine.has(t.title)).map(opt).join("")}</optgroup></select></div>`,
    ok: { label: L("MARCA.Add"), callback: (ev, btn) => btn.form.elements.w.value } });
  if (r) return addMastery(actor, r);
}

registraDatos({ LEVELS });
