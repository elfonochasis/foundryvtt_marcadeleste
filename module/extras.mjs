/* Efectos añadidos al daño de un arma (1d4 + veneno, 1d8 + parálisis…): una tarjeta por efecto, con su daño, su salvación y su texto */
import { card, ICONS, damageButtons } from "./chat.mjs";
import { currentTargets, autoApply } from "./damage.mjs";
const L = k => game.i18n.localize(k);
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

/** Claves de salvación elegibles en un efecto: las 5 salvaciones de Aventuras y Estelar, las 6 características en Crónicas */
export function extraSaveKeys() {
  const M = CONFIG.MARCA;
  return M.variant.like === "osr" ? M.saves.map(k => [k, `MARCA.Saves.${k}`]) : M.abilities.map(k => [k, `MARCA.Abilities.${k}`]);
}
const saveLabel = key => L(CONFIG.MARCA.saves.includes(key) ? `MARCA.Saves.${key}` : `MARCA.Abilities.${key}`);

/** Efectos del arma que tienen algo que tirar o contar */
export const extrasOf = item => (item?.system?.extras ?? []).filter(e => e.damage?.trim() || e.effect?.trim() || e.save);

export async function rollExtras(actor, item) {
  for (const e of extrasOf(item)) {
    let roll = null;
    const formula = e.damage?.trim();
    if (formula) {
      if (!Roll.validate(formula)) { ui.notifications.warn(`${item.name}: ${L("MARCA.Extra.BadFormula")} «${formula}»`); continue; }
      roll = await new Roll(formula, actor.getRollData?.() ?? {}).evaluate();
    }
    const name = e.label?.trim() || e.type?.trim() || L("MARCA.Extra.Title");
    const onSave = e.onSave ? L(`MARCA.Extra.OnSave.${e.onSave}`) : "";
    const rows = [...(e.type?.trim() && e.label?.trim() ? [[L("MARCA.DamageType"), e.type]] : []),
      ...(e.save ? [[L("MARCA.Save"), `${saveLabel(e.save)}${onSave ? ` — ${onSave}` : ""}`]] : [])];
    const buttons = [...(roll ? damageButtons(roll.total) : []),
      ...(e.save && game.settings.get("marca-del-este", "chatButtons") ? [{ action: "save", icon: "save", label: `${L("MARCA.Chat.RollSave")} (${saveLabel(e.save)})`, data: { key: e.save } }] : [])];
    await card({ actor, item, title: `${item.name}: ${name}`, subtitle: L("MARCA.Extra.Title"), icon: ICONS.damage, roll, targets: currentTargets(), rows,
      body: e.effect?.trim() ? esc(e.effect) : "", buttons });
    if (roll && !e.save) await autoApply(actor, roll.total, { extra: true });
  }
}
