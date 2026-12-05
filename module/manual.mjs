/* Reglas tomadas de los manuales (Aventuras: Caja Roja; Crónicas de la Marca). Aquí no hay reglas propias. */
/** Curación natural por día de descanso: Aventuras 1d4 PG; Crónicas 1 PG + modificador de CON. */
export const restHealFormula = engine => engine === "estelar" ? "max(0, 1d4 + @abilities.con.mod)" : engine === "osr" ? "1d4" : "max(0, 1 + @abilities.con.mod)";
/** Dinero inicial (en monedas de oro). Aventuras: 3d8×10 (bárbaro: 3d6, tirando dos veces y tomando el menor). Crónicas: tabla por clase. */
const D20_MONEY = [[/^(explorador|guerrero)$/i, "3d8*10"], [/^(asesino|bardo|ladr[oó]n)$/i, "3d4*10"], [/^(b[aá]rbaro|m[ií]stico)$/i, "2d4*10"],
  [/^(ilusionista|mago)$/i, "1d10*10"], [/^(cl[eé]rigo|druida)$/i, "2d10*10"], [/^(caballero|palad[ií]n)$/i, "6d4*10"]];
export function startingMoney(engine, className = "") {
  const n = String(className).trim();
  if (engine === "osr") return /^b[aá]rbaro$/i.test(n) ? { formula: "3d6", twiceLowest: true } : { formula: "3d8*10" };
  const hit = D20_MONEY.find(([re]) => re.test(n));
  return hit ? { formula: hit[1] } : null;   // clase sin entrada en la tabla: se pregunta al Narrador
}
/** Exploración: Aventuras usa turnos de 10 min (antorcha 6 turnos, farol 24); Crónicas, turnos de 1 min (antorcha ≈1 h = 60, farol 4 h = 240). */
export const EXPLORATION = {
  osr: { turnSeconds: 600, torch: 6, lantern: 24 },
  d20: { turnSeconds: 60, torch: 60, lantern: 240 }
};
/** Alcance de infravisión (m): el que diga el rasgo («infravisión 18 metros»); si no, 30 m en Aventuras y 18 m en Crónicas. */
export function infravisionRange(items, engine) {
  const f = [...items].find(i => /infravisi[oó]n/i.test(i.name));
  if (!f) return 0;
  const m = String(f.system?.description ?? "").replace(/<[^>]+>/g, " ").match(/infravisi[oó]n[^.]{0,60}?(\d+)\s*(?:m\b|metros)/i);
  return m ? Number(m[1]) : engine === "osr" ? 30 : 18;
}

/** Tamaño de token a partir del tamaño de la criatura (texto libre del bestiario): Grande 2×2, Enorme 3×3, Colosal 4×4, Pequeño 1×1 reducido. */
export function tokenSizeFor(text = "") {
  const t = String(text).toLowerCase();
  if (/colosal/.test(t)) return { dim: 4, scale: 1 };
  if (/enorm|gigante/.test(t)) return { dim: 3, scale: 1 };
  if (/grande/.test(t)) return { dim: 2, scale: 1 };
  if (/peque/.test(t)) return { dim: 1, scale: 0.8 };
  return { dim: 1, scale: 1 };
}
/** Color del anillo del token según la función del actor */
export const RING_COLORS = { character: "#2b6cb0", npc: "#a31515", hireling: "#b7791f", companion: "#2f855a", mount: "#2c7a7b" };
