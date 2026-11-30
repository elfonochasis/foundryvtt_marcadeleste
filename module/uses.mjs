/* Usos limitados de rasgos y habilidades (por día / por encuentro) */
const lv = n => l => n, perLevel = l => l;
const TABLE = [
  [/^(Imposición de manos|Sanar con las manos)/i, () => 1, "day"],
  [/^Furia desatada/i, () => 1, null],                       // por encuentro en Aventuras, por día en Crónicas
  [/^Forma animal/i, lv(3), "day"],
  [/^Forma salvaje/i, lv(1), "day"],
  [/^Hechizar persona/i, l => 1 + Math.floor(l / 5), "day"],
  [/^(Aguante|Arrojo|Desmoralizar|Inspirar coraje|Dominio del campo de batalla|Ilusionista)/i, lv(1), "day"],
  [/^Fascinar/i, lv(3), "day"],
  [/^(Exaltar|Ataque aturdidor)/i, perLevel, "day"]
];
/** Devuelve {max, per} si el rasgo tiene usos limitados conocidos; si no, null. */
export function usesFor(name, level = 1, engine = "osr") {
  const base = String(name).replace(/\s*\([^)]*\)\s*/g, " ").trim();
  for (const [re, fn, per] of TABLE) if (re.test(base)) return { max: Math.max(1, fn(level)), per: per ?? (engine === "osr" ? "encounter" : "day") };
  return null;
}
/** Datos de actualización `system.uses` para un rasgo (conserva los usos gastados si el máximo no baja). */
export function usesUpdate(item, level, engine) {
  const u = item.system.uses, spec = u.auto || (!u.max && !u.per) ? usesFor(item.name, level, engine) : null;
  if (!spec) return null;
  if (u.max === spec.max && u.per === spec.per && u.auto) return null;
  return { "system.uses.max": spec.max, "system.uses.per": spec.per, "system.uses.auto": true, "system.uses.value": u.max ? Math.min(spec.max, u.value + Math.max(0, spec.max - u.max)) : spec.max };
}
