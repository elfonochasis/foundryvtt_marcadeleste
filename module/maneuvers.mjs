/* Maniobras de Crónicas de la Marca (capítulo de combate): desarmar, presa; concentración; reacción de encuentro */
import { card, ICONS } from "./chat.mjs";
import { askNumber } from "./rules.mjs";
const L = k => game.i18n.localize(k);
const sgn = n => (n < 0 ? "−" : "+") + Math.abs(n);
const target = () => game.user.targets?.first?.()?.actor ?? null;
const levelOf = a => a?.system.details?.level ?? a?.system.hd?.count ?? 0;

/** CA a superar al desarmar: 18 + DG o nivel del oponente */
export const disarmDC = dg => 18 + dg;
/** CA contra una presa: 18 si el blanco tiene FUE primaria (si no, 12) + su BA, −2 por cada categoría de tamaño que el atacante supere al blanco (+2 si es menor) */
export const grappleDC = ({ fuePrimary, ba, sizeDiff }) => (fuePrimary ? 18 : 12) + ba - 2 * sizeDiff;

async function attackRoll(actor) {
  const s = actor.system;
  return new Roll("1d20 + @ba + @fue + @x", { ba: s.ba ?? 0, fue: s.abilities.fue.mod, x: s.attackBonus ?? 0 }).evaluate();
}
export async function disarm(actor) {
  const t = target(), dg = t ? levelOf(t) : await askNumber(L("MARCA.Man.Disarm"), L("MARCA.Man.TargetDG"), 1);
  if (dg === null) return;
  const dc = disarmDC(dg), roll = await attackRoll(actor), ok = roll.total >= dc;
  return card({ actor, title: L("MARCA.Man.Disarm"), subtitle: t?.name, icon: ICONS.attack, roll, rows: [[L("MARCA.Chat.Target"), `${dc}`]],
    body: `<em>${L("MARCA.Man.DisarmNote")}</em>`, outcome: { type: ok ? "success" : "fail", label: ok ? L("MARCA.Success") : L("MARCA.Failure") } });
}
export async function grapple(actor) {
  const t = target(), ta = t?.system;
  const res = await foundry.applications.api.DialogV2.prompt({ window: { title: L("MARCA.Man.Grapple") }, rejectClose: false,
    content: `<div class="form-group"><label>${L("MARCA.Man.FuePrimary")}</label><input type="checkbox" name="f" ${ta?.abilities?.fue?.isPrimary ? "checked" : ""}></div>
      <div class="form-group"><label>${L("MARCA.Man.VictimBA")}</label><input type="number" name="b" value="${ta?.ba ?? 0}"></div>
      <div class="form-group"><label>${L("MARCA.Man.SizeDiff")}</label><input type="number" name="s" value="0"></div>`,
    ok: { label: L("MARCA.Roll"), callback: (e, b) => ({ fuePrimary: b.form.elements.f.checked, ba: Number(b.form.elements.b.value) || 0, sizeDiff: Number(b.form.elements.s.value) || 0 }) } });
  if (!res) return;
  const dc = grappleDC(res), roll = await attackRoll(actor), ok = roll.total >= dc;
  return card({ actor, title: L("MARCA.Man.Grapple"), subtitle: t?.name, icon: ICONS.attack, roll, rows: [[L("MARCA.Chat.Target"), `${dc}`]],
    body: `<em>${L("MARCA.Man.GrappleNote")}</em>`, outcome: { type: ok ? "success" : "fail", label: ok ? L("MARCA.Success") : L("MARCA.Failure") } });
}
/** Tirada de concentración (Crónicas): característica de INT (arcanos) o SAB (divinos) cuando el Narrador la pide */
export function concentration(actor) {
  const divine = /cl[eé]rigo|druida|palad/i.test(actor.system.class1?.name ?? "");
  return game.marca.rollAbility(actor, divine ? "sab" : "int");
}
/** Una sola reacción para todos los monstruos del encuentro (2d6). Aventuras: tabla de reacción; Crónicas: 6-12 = persiguen. */
export async function encounterReaction(adj = 0) {
  const tokens = canvas.tokens?.controlled.length ? canvas.tokens.controlled : [...game.user.targets];
  const names = tokens.map(t => t.name);
  const r = await new Roll("2d6 + @a", { a: adj }).evaluate(), t = Math.clamp(r.total, 2, 12);
  const label = CONFIG.MARCA.variant.engine === "osr" ? CONFIG.MARCA.reaction.find(([m]) => t <= m)[1] : (t >= 6 ? L("MARCA.Man.Pursue") : L("MARCA.Man.NoPursue"));
  return card({ title: L("MARCA.Reaction"), subtitle: names.length ? names.join(", ") : L("MARCA.Man.WholeEncounter"), icon: ICONS.reaction, roll: r, outcome: { type: "info", label } });
}
