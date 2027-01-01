/* Habilidades extendidas (regla opcional del Compendio y del Suplemento de reglas).
   Aventuras: cada habilidad depende de una característica; se tira 1d20 y se tiene éxito con un resultado ≤ característica + puntos.
   Puntos: 4 + bono de INT (si es positivo) + 3 por cada nivel por encima del 1.º.
   Crónicas: «habilidades secundarias»: conocimientos sin puntos; la tirada es una prueba de la característica asociada. */
import { askNumber, extraMod } from "./rules.mjs";
import { card, ICONS } from "./chat.mjs";
import { registraDatos } from "./i18n.mjs";
const L = k => game.i18n.localize(k);
const sgn = n => (n >= 0 ? `+${n}` : `${n}`);

/** [nombre, característica] — generales primero y específicas de clase después. */
export const EXT_SKILLS = [
  ["Acrobacias", "des"], ["Actuar", "car"], ["Alquimia", "int"], ["Arte", "int"], ["Atletismo", "con"], ["Cabalgar", "des"], ["Cocinar", "sab"], ["Diplomacia", "car"],
  ["Disfraz", "car"], ["Empatía animal", "sab"], ["Folclore", "sab"], ["Geografía", "int"], ["Herbología", "sab"], ["Historia", "int"], ["Ingeniería", "int"],
  ["Instrumento musical", "sab"], ["Intimidar", "fue"], ["Juegos de azar", "car"], ["Leer los labios", "sab"], ["Leyes", "int"], ["Montar trampas", "des"], ["Nadar", "fue"],
  ["Navegación", "sab"], ["Oficio", "des"], ["Rastrear", "sab"], ["Religión", "int"], ["Saber arcano", "int"], ["Saber natural", "int"], ["Saltar", "fue"], ["Sanar", "sab"], ["Supervivencia", "sab"],
  ["Armero/Forja de armas", "des"], ["Artesanía arcana", "des"], ["Astrología", "sab"], ["Comprensión de los animales", "int"], ["Cuidado de monturas", "car"], ["Falsificación", "int"],
  ["Heráldica", "sab"], ["Imitar voz", "car"], ["Lenguajes antiguos", "int"], ["Luchar a ciegas", "sab"], ["Sentido de la dirección", "sab"], ["Sentido del clima", "sab"],
  ["Sonido animal", "car"], ["Tasación/Evaluación", "sab"]
];
const norm = s => String(s ?? "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/\s*\(.*\)\s*$/, "").trim();
/** Característica por defecto de una habilidad (ignora el texto entre paréntesis: «Folclore (enano)» → Folclore). */
export const defaultAbility = name => EXT_SKILLS.find(([n]) => norm(n) === norm(name))?.[1] ?? "int";

export const skillsOn = () => { try { return !!game.settings.get("marca-del-este", "extSkills"); } catch { return false; } };
/** Puntos totales de habilidades (Aventuras): 4 + bono INT positivo + 3 por nivel sobre el 1.º. */
export const skillPointsTotal = (intMod, level) => 4 + Math.max(0, intMod) + 3 * Math.max(0, level - 1);

/** Calcula `sys.ext` (datos derivados) a partir de `sys.extSkills` (guardados). */
export function prepareExtSkills(sys, { points = true } = {}) {
  const list = (sys.extSkills ?? []).map((s, index) => {
    const ab = sys.abilities[s.ability], base = ab?.value ?? 10;
    return { index, name: s.name, ability: s.ability, points: s.points, base, target: points ? base + s.points : base, abilityLabel: L(`MARCA.AbilitiesShort.${s.ability}`) };
  });
  const spent = list.reduce((t, s) => t + s.points, 0), total = points ? skillPointsTotal(sys.abilities.int.mod, sys.details.level) : 0;
  sys.ext = { list, points, spent, total, left: total - spent, over: points && spent > total };
}

/** Tirada de una habilidad extendida (por índice en `system.extSkills`). */
export async function rollExtSkill(actor, index) {
  const sk = actor.system.ext?.list[index]; if (!sk) return;
  if (!actor.system.ext.points) return game.marca.rollAbility(actor, sk.ability);   // Crónicas: prueba de característica
  const adj = await askNumber(sk.name, L("MARCA.Difficulty"), 0); if (adj === null) return;
  const xm = await extraMod(sk.name); if (xm === null) return;
  const roll = await new Roll("1d20 + @a + @x", { a: adj, x: xm }).evaluate(), ok = roll.total <= sk.target;
  return card({ actor, title: sk.name, subtitle: L("MARCA.Chat.ExtSkill"), icon: ICONS.check, roll,
    rows: [[L("MARCA.Chat.Target"), `≤ ${sk.target}`], [`${sk.abilityLabel} + ${L("MARCA.Skills.Points").toLowerCase()}`, `${sk.base} + ${sk.points}`], ...(adj ? [[L("MARCA.Chat.Adjust"), sgn(adj)]] : []), ...(xm ? [[L("MARCA.Chat.Bonus"), sgn(xm)]] : [])],
    outcome: { type: ok ? "success" : "fail", label: ok ? L("MARCA.Success") : L("MARCA.Failure") } });
}
export async function addExtSkill(actor, name = "", ability) {
  const list = foundry.utils.deepClone(actor.system.extSkills ?? []);
  list.push({ name, ability: ability ?? defaultAbility(name), points: 0 });
  return actor.update({ "system.extSkills": list });
}
export function removeExtSkill(actor, index) {
  const list = foundry.utils.deepClone(actor.system.extSkills ?? []); list.splice(index, 1);
  return actor.update({ "system.extSkills": list });
}
/** Diálogo para elegir una habilidad de la lista (o escribir una propia). */
export async function addExtSkillDialog(actor) {
  const have = new Set((actor.system.extSkills ?? []).map(s => norm(s.name)));
  const opts = EXT_SKILLS.filter(([n]) => !have.has(norm(n))).map(([n, a]) => `<option value="${n}">${n} (${L(`MARCA.AbilitiesShort.${a}`)})</option>`).join("");
  const r = await foundry.applications.api.DialogV2.prompt({ window: { title: L("MARCA.Skills.Add") }, rejectClose: false,
    content: `<div class="form-group"><label>${L("MARCA.Skills.Pick")}</label><select name="pick"><option value="">—</option>${opts}</select></div>
      <div class="form-group"><label>${L("MARCA.Skills.Custom")}</label><input type="text" name="custom" placeholder="${L("MARCA.Skills.CustomHint")}"></div>`,
    ok: { label: L("MARCA.Add"), callback: (ev, btn) => ({ pick: btn.form.elements.pick.value, custom: btn.form.elements.custom.value.trim() }) } });
  if (!r) return;
  const name = r.custom || r.pick; if (!name) return;
  return addExtSkill(actor, name);
}

registraDatos({ EXT_SKILLS });
