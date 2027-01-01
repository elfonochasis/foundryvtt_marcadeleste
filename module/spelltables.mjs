/* Tablas de conjuros y rasgos: enlace con las RollTable del compendio y expulsión de muertos vivientes (reglas de los manuales) */
import { card, ICONS } from "./chat.mjs";
import { extraMod } from "./rules.mjs";
import { registraDatos } from "./i18n.mjs";
const L = k => game.i18n.localize(k);
const opt = k => game.settings.get("marca-del-este", k);

/** Aventuras, Caja Roja (cap. 3): «Tabla de expulsar muertos vivientes». Filas: DG de los muertos (1–9 e Infernal); columnas: nivel del clérigo 1…14+.
 *  Número = cifra a igualar o superar con 2d6; T = éxito automático; D = destruidos; "-" = sin poder para expulsarlos. */
export const TURN_TABLE = {
  1: "7 5 3 T T D D D D D D D D D", 2: "9 7 5 3 T T D D D D D D D D", 3: "11 9 7 5 3 T T D D D D D D D",
  4: "- 11 9 7 5 3 T T D D D D D D", 5: "- - 11 9 7 5 3 T T D D D D D", 6: "- - - 11 9 7 5 3 T T D D D D",
  7: "- - - - 11 9 7 5 3 T T D D D", 8: "- - - - - 11 9 7 5 3 T T D D", 9: "- - - - - - 11 9 7 5 3 T T D",
  I: "- - - - - - - 11 9 7 5 3 T T"
};
/** Resultado de la tabla para una categoría de DG y un nivel efectivo: "T", "D", "-" o la cifra de 2d6. */
export function turnEntry(dg, level) {
  const row = TURN_TABLE[dg]?.split(" "); if (!row || level < 1) return "-";
  const v = row[Math.min(level, 14) - 1];
  return /^\d+$/.test(v) ? Number(v) : v;
}
/** Nivel efectivo para expulsar: el paladín cuenta como un clérigo de dos niveles menos (desde el nivel 3). */
export const turnerLevel = (className, level) => /palad[ií]n/i.test(className ?? "") ? level - 2 : level;
/** Crónicas: ND = 12 + DG; destruidos si el nivel supera en 5 los DG (máximo posible: 12 + CAR si supera en 10). */
export const turnND = dg => 12 + dg;
export const turnDestroys = (level, dg) => level >= dg + 5;
export const turnMax = (level, dg) => level >= dg + 10;

const isTurn = item => /^expulsar muertos vivientes/i.test(item?.name ?? "");
const spend = async item => {
  const u = item?.system.uses;
  if (!u || u.max <= 0) return true;
  if (u.value <= 0) { ui.notifications.warn(game.i18n.format("MARCA.NoUses", { name: item.name })); return false; }
  await item.update({ "system.uses.value": u.value - 1 }); return true;
};

export async function turnUndead(actor, item) {
  const osr = CONFIG.MARCA.variant.like === "osr";
  const lvl = turnerLevel(actor.system.class1?.name, actor.system.details?.level ?? 1);
  if (lvl < 1) return ui.notifications.warn(L("MARCA.Turn.TooLow"));
  const dgOpts = Object.keys(TURN_TABLE).map(k => `<option value="${k}">${k === "I" ? L("MARCA.Turn.Infernal") : k + " DG"}</option>`).join("");
  const res = await foundry.applications.api.DialogV2.prompt({ window: { title: L("MARCA.Turn.Title") }, rejectClose: false,
    content: osr ? `<div class="form-group"><label>${L("MARCA.Turn.Category")}</label><select name="dg">${dgOpts}</select></div>`
      : `<div class="form-group"><label>${L("MARCA.Turn.DGField")}</label><input type="number" name="dg" min="1" value="1" autofocus></div>`,
    ok: { label: L("MARCA.Roll"), callback: (e, b) => b.form.elements.dg.value } });
  if (res === null || res === undefined) return;
  if (!(await spend(item))) return;
  return osr ? turnOSR(actor, res, lvl) : turnD20(actor, Number(res) || 1, lvl);
}
async function turnOSR(actor, dg, lvl) {
  const entry = turnEntry(dg, lvl), rows = [[L("MARCA.Level"), lvl], [L("MARCA.Turn.Category"), dg === "I" ? L("MARCA.Turn.Infernal") : `${dg} DG`], [L("MARCA.Turn.Table"), entry === "-" ? "—" : entry]];
  const base = { actor, title: L("MARCA.Turn.Title"), subtitle: actor.name, icon: ICONS.spell };
  if (entry === "-") return card({ ...base, rows, outcome: { type: "fail", label: L("MARCA.Turn.NoPower") } });
  let roll = null, ok = true;
  if (typeof entry === "number") {
    const xm = await extraMod(L("MARCA.Turn.Title")); if (xm === null) return;
    roll = await new Roll(xm ? `2d6 + ${xm}` : "2d6").evaluate(); ok = roll.total >= entry;
  }
  if (!ok) return card({ ...base, roll, rows, outcome: { type: "fail", label: L("MARCA.Failure") } });
  const dgRoll = await new Roll("2d6").evaluate(), destroyed = entry === "D";
  rows.push([L(destroyed ? "MARCA.Turn.Destroyed" : "MARCA.Turn.Turned"), `${dgRoll.total} DG`]);
  return card({ ...base, roll: roll ?? dgRoll, rows, body: `<em>${L(destroyed ? "MARCA.Turn.DestroyNote" : "MARCA.Turn.FleeNote")}</em>`, outcome: { type: "success", label: L(destroyed ? "MARCA.Turn.Destroyed" : "MARCA.Turn.Turned") } });
}
async function turnD20(actor, dg, lvl) {
  const s = actor.system, a = s.abilities.sab, nd = turnND(dg);
  const xm = await extraMod(L("MARCA.Turn.Title")); if (xm === null) return;
  const roll = await new Roll("1d20 + @m + @l + @sp + @x", { m: a.mod, l: lvl, sp: a.speciesTotal ?? 0, x: xm }).evaluate(), ok = roll.total >= nd;
  const rows = [["ND", nd], [L("MARCA.Level"), lvl]];
  const base = { actor, title: L("MARCA.Turn.Title"), subtitle: actor.name, icon: ICONS.spell, roll, rows };
  if (!ok) return card({ ...base, body: `<em>${L("MARCA.Turn.NoRetry")}</em>`, outcome: { type: "fail", label: L("MARCA.Failure") } });
  const car = s.abilities.car.mod, destroyed = turnDestroys(lvl, dg), n = turnMax(lvl, dg) ? 12 + car : (await new Roll("1d12").evaluate()).total + car;
  rows.push([L(destroyed ? "MARCA.Turn.Destroyed" : "MARCA.Turn.Turned"), `${Math.max(1, n)} ${L("MARCA.Turn.Creatures")}`]);
  return card({ ...base, rows, body: `<em>${L(destroyed ? "MARCA.Turn.DestroyNote" : "MARCA.Turn.FleeNoteD20")}</em>`, outcome: { type: "success", label: L(destroyed ? "MARCA.Turn.Destroyed" : "MARCA.Turn.Turned") } });
}
export const isTurnFeature = isTurn;

/* ---- Tablas asociadas a conjuros y rasgos ---- */
/** Nombre del conjuro (minúsculas) → nombre de la tabla del compendio. */
export const SPELL_TABLES = {
  aventuras: { "reencarnación de usher": "Reencarnación de Usher", "rayos multicolores": "Rayos multicolores", "puño golpeador de fistan": "Puño golpeador de Fistan",
    "confusión (clérigo)": "Efectos del conjuro Confusión (Clérigo)", "encontrar familiar": "Familiares (Encontrar familiar)",
    "quitar maldición (clérigo)": "Maldición", "quitar maldición (mago, elfo)": "Maldición" },
  cronicas: { "confusión": "Efectos del conjuro Confusión", "enjambre": "Criaturas del enjambre", "encontrar familiar": "Posibles familiares",
    "rociada prismática": "Rociada prismática", "quitar maldición - lanzar maldición (clérigo)": "Maldición", "quitar maldición - lanzar maldición (mago)": "Maldición" }
};
/** Tabla asociada: la indicada en el objeto (nombre o UUID) o, si no, la del manual. */
export function tableRefFor(item, theme = CONFIG.MARCA.variant.theme) {
  return item.system.table?.trim() || SPELL_TABLES[theme]?.[item.name.trim().toLowerCase()] || "";
}
export async function findTable(ref, theme = CONFIG.MARCA.variant.theme) {
  if (!ref) return null;
  if (/^(Compendium|RollTable)\./.test(ref)) return fromUuid(ref);
  const world = game.tables?.find?.(t => t.name === ref); if (world) return world;
  const pack = game.packs?.get(`marca-del-este.${theme}-tablas`); if (!pack) return null;
  const idx = (await pack.getIndex()).find(e => e.name === ref);
  return idx ? pack.getDocument(idx._id) : null;
}
/** Botón «Tirar en la tabla» para la tarjeta de un conjuro o rasgo (null si no hay tabla o está desactivado). */
export async function tableButton(item) {
  if (!opt("spellTables")) return null;
  const t = await findTable(tableRefFor(item)); if (!t) return null;
  return { action: "table", icon: ICONS.note, label: game.i18n.format("MARCA.Turn.RollTable", { name: t.name }), data: { uuid: t.uuid } };
}

registraDatos({ SPELL_TABLES });
