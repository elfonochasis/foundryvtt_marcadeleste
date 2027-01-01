/* Lucha de masas (Caja Verde, cap. 5): calcula la Puntuación de Batalla, los Puntos de Victoria y el resultado. Regla opcional. */
import { card, ICONS } from "./chat.mjs";
import { t as tr, registraDatos } from "./i18n.mjs";
const L = k => game.i18n.localize(k);

/** [clave, nombre, calidad base, bonificación por factor] */
export const LEVELS = [["pobre", "Pobre", 10, 1], ["novato", "Novato", 28, 3], ["inexperto", "Inexperto", 45, 5], ["correcto", "Correcto", 63, 7],
  ["normal", "Normal", 75, 8], ["bueno", "Bueno", 90, 9], ["excelente", "Excelente", 112, 12], ["elite", "Élite", 140, 14]];
/** Factores que dan la bonificación de la calidad del ejército (cada uno suma la bonificación de su nivel). */
export const QUALITY = [["mount20", "≥ 20 % con montura"], ["mount50", "≥ 50 % con montura"], ["fly1", "≥ 1 % puede volar"], ["fly20", "≥ 20 % puede volar"],
  ["move10", "Movimiento base ≥ 10 m"], ["ranged20", "≥ 20 % con armas a distancia"], ["magic1", "≥ 1 % con habilidades mágicas"], ["magic20", "≥ 20 % con habilidades mágicas"],
  ["magic100", "100 % con habilidades mágicas"], ["caster5", "≥ 5 % lanzadores de conjuros"], ["caster30", "≥ 30 % lanzadores de conjuros"]];
/** Factores que modifican los Puntos de Victoria: [clave, nombre, PV] */
export const FACTORS = [["home", "Defiende su propio feudo", 10], ["beaten", "Ya derrotó antes a este enemigo", 10], ["ambush", "Embosca al enemigo en marcha", 30],
  ["ally", "Un ejército aliado ha sido derrotado o ha huido", -10], ["night", "Lucha de noche con visión en la oscuridad", 20], ["high", "Ataca desde terreno elevado", 20],
  ["forest", "Halflings o elfos en bosque", 20], ["mountain", "Enanos en montaña o colinas", 20], ["hills", "Gnomos en colinas o montañas", 10], ["cavern", "Elfos oscuros en cavernas", 20],
  ["mountedBad", "Tropas montadas en bosque, montaña, cavernas o fortaleza", -20], ["swamp", "Lucha en pantano (sin 20 % volando)", -20], ["sand", "Lucha en nieve, arena o playa (sin 20 % volando)", -10],
  ["placed", "Posicionado previamente en el campo", 10], ["pass", "Posicionado en paso estrecho, desfiladero o puente", 50], ["river", "Defiende la ribera de un río", 40],
  ["rough", "Defiende terreno abrupto, colinas o un pueblo", 20], ["fort", "Defiende una posición fortificada", 50], ["siege", "Dispone de más armas de asedio", 30],
  ["imm1", "≥ 1 % inmune a los ataques enemigos", 50], ["imm80", "Inmune al 80 % de los ataques", 50], ["imm100", "Inmune a todos los ataques", 50],
  ["fatMed", "Fatiga media", -10], ["fatSev", "Fatiga severa", -30]];
export const TACTICS = ["avance", "ataque", "distraccion", "envolvente", "mantener", "retirada"];
export const TACTIC_NAMES = { avance: "Avance", ataque: "Ataque", distraccion: "Maniobra de distracción", envolvente: "Maniobra envolvente", mantener: "Mantener posición", retirada: "Retirada" };
/** Tácticas enfrentadas: fila = táctica propia, columna = táctica enemiga. {b}: % de bajas propias, {pv}: PV, {no}: no se traba combate */
const b = n => ({ b: n }), pv = n => ({ pv: n }), N = {}, NC = { no: true };
export const CLASH = {
  avance: [b(10), pv(-20), b(10), b(10), N, pv(10)], ataque: [b(20), b(20), b(20), pv(10), b(20), pv(20)],
  distraccion: [pv(10), pv(20), N, pv(-20), pv(-20), b(-10)], envolvente: [b(-10), b(10), b(-10), N, pv(20), pv(10)],
  mantener: [b(-10), pv(-25), b(-10), b(20), NC, NC], retirada: [b(20), b(30), b(-10), b(-10), NC, NC] };
/** [hasta diferencia, bajas ganador, situación ganador, fatiga ganador, bajas perdedor, situación perdedor, fatiga perdedor] */
export const RESULTS = [[8, 0, "Mantiene posición", "Ninguna", 10, "Retirada 1", "Ninguna"], [15, 0, "Mantiene posición", "Ninguna", 20, "Retirada 1", "Ninguna"],
  [24, 10, "Mantiene posición", "Ninguna", 20, "Retirada 1", "Media"], [30, 10, "Mantiene posición", "Ninguna", 30, "Retirada 2", "Media"], [38, 20, "Retirada", "Media", 40, "Retirada 1", "Severa"],
  [50, 0, "Mantiene posición", "Ninguna", 30, "Retirada 3", "Severa"], [63, 20, "Avance 1", "Media", 50, "Retirada 4", "Severa"], [80, 30, "Avance 1", "Media", 60, "Retirada 5", "Severa"],
  [90, 10, "Avance 3", "Ninguna", 50, "Retirada 4", "Severa"], [100, 0, "Avance 3", "Ninguna", 30, "Desbandada", "Desbandada"], [120, 10, "Avance 3", "Ninguna", 70, "Desbandada", "Desbandada"],
  [150, 10, "Avance 5", "Ninguna", 70, "Desbandada", "Desbandada"], [Infinity, 10, "Avance 5", "Ninguna", 100, "Desbandada", "Desbandada"]];
const RATIO = [[51, 160], [41, 150], [31, 140], [21, 130], [16, 120], [11, 110], [8, 100], [7, 90], [6, 80], [5, 70], [4, 60], [3, 45], [2, 30], [1.5, 15]];

export const levelIndex = key => Math.max(0, LEVELS.findIndex(l => l[0] === key));
/** Nivel de ejército de monstruos y humanoides según sus dados de golpe. */
export function levelFromHD(hd) { return hd < 1 ? "pobre" : hd === 1 ? "novato" : hd <= 2 ? "inexperto" : hd <= 3 ? "correcto" : hd <= 5 ? "normal" : hd <= 7 ? "bueno" : hd <= 9 ? "excelente" : "elite"; }
/** Puntuación de Batalla = calidad base + bonificación × factores presentes. */
export function battleScore(level, quality = []) { const l = LEVELS[levelIndex(level)]; return l[2] + l[3] * quality.length; }
export const ratioPV = (mine, theirs) => { const r = theirs > 0 ? mine / theirs : 160; return (RATIO.find(([t]) => r >= t) ?? [0, 0])[1]; };
export function victoryPoints(a, enemy, tactic = null) {
  const fx = Object.fromEntries(FACTORS.map(f => [f[0], f[2]]));
  const size = a.size * (a.fortified ? 4 : 1), foe = enemy.size * (enemy.fortified ? 4 : 1);
  let total = battleScore(a.level, a.quality), lines = [[`PB`, total]];
  const add = (label, n) => { if (n) { total += n; lines.push([label, n]); } };
  add("Superioridad numérica", ratioPV(size, foe));
  for (const k of a.factors ?? []) add(FACTORS.find(f => f[0] === k)?.[1] ?? k, fx[k] ?? 0);
  if (levelIndex(a.level) - levelIndex(enemy.level) >= 2) add("Calidad superior en dos escalones", 10);
  if (tactic?.pv) add("Táctica", tactic.pv);
  return { total, lines };
}
export function resultFor(diff, { winnerTactic } = {}) {
  let d = Math.max(1, Math.round(diff));
  if (winnerTactic === "mantener") d = Math.min(d, 50);
  return RESULTS.find(r => d <= r[0]);
}
/** Resuelve la batalla. `rolls` = [d100 A, d100 B] (opcional). A y B: { level, quality, size, factors, tactic, fortified }. */
export function resolveBattle(A, B, rolls = [null, null]) {
  const ta = CLASH[A.tactic][TACTICS.indexOf(B.tactic)], tb = CLASH[B.tactic][TACTICS.indexOf(A.tactic)];
  if (ta.no || tb.no) return { noCombat: true };
  const va = victoryPoints(A, B, ta), vb = victoryPoints(B, A, tb);
  const ra = rolls[0] ?? 1 + Math.floor(Math.random() * 100), rb = rolls[1] ?? 1 + Math.floor(Math.random() * 100);
  const sa = va.total + ra, sb = vb.total + rb, aWins = sa >= sb, W = aWins ? A : B, Lz = aWins ? B : A;
  const row = resultFor(Math.abs(sa - sb), { winnerTactic: W.tactic }), extra = t => t?.b ?? 0;
  const fort = x => x.fortified && x.tactic === "mantener";
  const bajasW = Math.min(100, Math.max(0, row[1] + extra(aWins ? ta : tb))) / (fort(W) ? 2 : 1);
  const bajasL = Math.min(100, Math.max(0, row[4] + extra(aWins ? tb : ta))) / (fort(Lz) ? 2 : 1);
  return { noCombat: false, a: { ...va, roll: ra, score: sa }, b: { ...vb, roll: rb, score: sb }, winner: aWins ? "A" : "B", diff: Math.abs(sa - sb),
    win: { bajas: bajasW, situacion: row[2], fatiga: row[3] }, lose: { bajas: bajasL, situacion: fort(Lz) && /Retirada|Desbandada/.test(row[5]) ? tr("marca-del-este.UI.MantienePosicion") : row[5], fatiga: fort(Lz) ? "Ninguna" : row[6] } };
}

/* ---------- Diálogo y tarjeta ---------- */
const side = (p, n) => `<fieldset><legend>${n}</legend>
  <div class="form-group"><label>${tr("marca-del-este.UI.Nombre")}</label><input type="text" name="${p}name" value="${n}"></div>
  <div class="form-group"><label>${tr("marca-del-este.UI.NivelDeEjercito")}</label><select name="${p}level">${LEVELS.map(l => `<option value="${l[0]}" ${l[0] === "normal" ? "selected" : ""}>${l[1]} (${l[2]})</option>`).join("")}</select></div>
  <div class="form-group"><label>${tr("marca-del-este.UI.Efectivos")}</label><input type="number" name="${p}size" value="100" min="1"></div>
  <div class="form-group"><label>${tr("marca-del-este.UI.Tactica")}</label><select name="${p}tactic">${TACTICS.map(t => `<option value="${t}">${TACTIC_NAMES[t]}</option>`).join("")}</select></div>
  <div class="form-group"><label>${tr("marca-del-este.UI.FortificadoDefiendeMantenerPosicion")}</label><input type="checkbox" name="${p}fortified"></div>
  <details><summary>${tr("marca-del-este.UI.BonificacionesDeCalidad")}</summary>${QUALITY.map(q => `<label class="chk"><input type="checkbox" name="${p}q_${q[0]}"> ${q[1]}</label>`).join("")}</details>
  <details><summary>${tr("marca-del-este.UI.FactoresDePuntosDeVictoria")}</summary>${FACTORS.map(f => `<label class="chk"><input type="checkbox" name="${p}f_${f[0]}"> ${f[1]} (${f[2] > 0 ? "+" : ""}${f[2]})</label>`).join("")}</details></fieldset>`;
export function readSide(el, p) {
  const g = k => el[p + k];
  return { name: g("name").value || p, level: g("level").value, size: Math.max(1, Number(g("size").value) || 1), tactic: g("tactic").value, fortified: g("fortified").checked,
    quality: QUALITY.filter(q => el[`${p}q_${q[0]}`].checked).map(q => q[0]), factors: FACTORS.filter(f => el[`${p}f_${f[0]}`].checked).map(f => f[0]) };
}
export async function battleDialog() {
  const res = await foundry.applications.api.DialogV2.prompt({ window: { title: tr("marca-del-este.UI.LuchaDeMasas") }, position: { width: 720 }, rejectClose: false,
    content: `<div class="marca-battle" style="display:grid;grid-template-columns:1fr 1fr;gap:8px;max-height:70vh;overflow:auto">${side("a_", tr("marca-del-este.UI.EjercitoA"))}${side("b_", tr("marca-del-este.UI.EjercitoB"))}</div>`,
    ok: { label: tr("marca-del-este.UI.Resolver"), callback: (e, btn) => ({ A: readSide(btn.form.elements, "a_"), B: readSide(btn.form.elements, "b_") }) } });
  if (!res) return null;
  return postBattle(res.A, res.B);
}
export async function postBattle(A, B, rolls) {
  const r = resolveBattle(A, B, rolls);
  if (r.noCombat) return card({ title: tr("marca-del-este.UI.LuchaDeMasas"), subtitle: `${A.name} contra ${B.name}`, icon: ICONS.check, rows: [[tr("marca-del-este.UI.Tactica"), `${TACTIC_NAMES[A.tactic]} / ${TACTIC_NAMES[B.tactic]}`]], body: `<p>${tr("marca-del-este.UI.NoSeTrabaCombate")}</p>` });
  const W = r.winner === "A" ? A : B, Lz = r.winner === "A" ? B : A, fmt = x => `${x.bajas}% bajas · ${x.situacion} · fatiga ${x.fatiga}`;
  return card({ title: tr("marca-del-este.UI.LuchaDeMasas"), subtitle: `${A.name} contra ${B.name}`, icon: ICONS.check,
    rows: [[A.name, `${r.a.total} PV + ${r.a.roll} = ${r.a.score}`], [B.name, `${r.b.total} PV + ${r.b.roll} = ${r.b.score}`], ["Diferencia", String(r.diff)], [`${W.name} (vence)`, fmt(r.win)], [`${Lz.name} (pierde)`, fmt(r.lose)]],
    outcome: { type: "success", label: tr("marca-del-este.UI.VenceName", { name: W.name }) } });
}

registraDatos({ LEVELS, QUALITY, FACTORS, TACTIC_NAMES, RESULTS });
