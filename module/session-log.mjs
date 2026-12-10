/* Registro de sesión del Director: lógica pura (sin Foundry) para acumular y resumir lo ocurrido en la partida */

const CAP = 3000;   // máximo de sucesos guardados (evita que el ajuste crezca sin límite)
/** Tipos de objeto que cuentan como «botín» (los rasgos, conjuros, clases y especies los concede el sistema) */
export const LOOT_TYPES = ["weapon", "armor", "equipment", "consumable"];

export const newLog = (t = Date.now()) => ({ start: t, events: [] });
export function push(log, ev, cap = CAP) {
  const events = [...(log?.events ?? []), ev];
  return { start: log?.start ?? ev.t, events: events.length > cap ? events.slice(-cap) : events };
}

/** Foto de lo que se vigila de un personaje */
export const snapshot = a => ({ xp: a.xp ?? 0, level: a.level ?? 1, money: { ...(a.money ?? {}) } });
/** Compara dos fotos y devuelve los sucesos (PX, nivel, dinero). `coins` = [{key, value}] con el valor en cobre. */
export function diffSnapshot(prev, next, { actor, id, t = Date.now(), coins = [] }) {
  const out = [];
  if (!prev) return out;
  if (next.xp !== prev.xp) out.push({ t, type: "xp", actor, id, amount: next.xp - prev.xp });
  if (next.level > prev.level) out.push({ t, type: "level", actor, id, from: prev.level, to: next.level });
  const delta = {}; let copper = 0;
  for (const c of coins) { const d = (next.money[c.key] ?? 0) - (prev.money[c.key] ?? 0); if (d) { delta[c.key] = d; copper += d * c.value; } }
  if (Object.keys(delta).length) out.push({ t, type: "coin", actor, id, delta, copper });
  return out;
}

/** Descompone una cantidad de cobre en monedas, de la más valiosa a la menos: «12 mo 5 mp» */
export function formatCopper(copper, coins) {
  copper = Math.round(Math.abs(copper));
  if (!copper) return "0 " + (coins.find(c => c.value === 100)?.short ?? "mo");
  const parts = [];
  for (const c of [...coins].sort((a, b) => b.value - a.value)) {
    const n = Math.floor(copper / c.value);
    if (n) { parts.push(`${n} ${c.short}`); copper -= n * c.value; }
  }
  return parts.join(" ");
}
export const signed = (n, text) => (n < 0 ? "−" : "+") + text;

/** Resume el registro: enemigos, PX, objetos, dinero y niveles, agrupado por personaje */
export function summarize(log, { now = Date.now() } = {}) {
  const ev = log?.events ?? [];
  const kills = new Map(), who = new Map();
  const pc = (name, id) => { const k = id ?? name; if (!who.has(k)) who.set(k, { actor: name, id, xp: 0, items: new Map(), gain: 0, spent: 0, levels: [] }); return who.get(k); };
  let foeXP = 0, killCount = 0, xpAwarded = 0, gain = 0, spent = 0, itemCount = 0;
  for (const e of ev) {
    if (e.type === "kill") {
      const k = kills.get(e.name) ?? { name: e.name, count: 0, xp: 0 };
      k.count++; k.xp += e.xp ?? 0; kills.set(e.name, k); killCount++; foeXP += e.xp ?? 0;
    } else if (e.type === "xp") { pc(e.actor, e.id).xp += e.amount; xpAwarded += e.amount; }
    else if (e.type === "item") {
      const p = pc(e.actor, e.id), q = e.qty ?? 1; p.items.set(e.name, (p.items.get(e.name) ?? 0) + q); itemCount += q;
    } else if (e.type === "coin") {
      const p = pc(e.actor, e.id);
      if (e.copper > 0) { p.gain += e.copper; gain += e.copper; } else if (e.copper < 0) { p.spent += -e.copper; spent += -e.copper; }
    } else if (e.type === "level") pc(e.actor, e.id).levels.push(`${e.from} → ${e.to}`);
  }
  const chars = [...who.values()].map(p => ({ ...p, items: [...p.items].map(([name, qty]) => ({ name, qty })) }))
    .sort((a, b) => a.actor.localeCompare(b.actor, "es"));
  const start = log?.start ?? now;
  return { start, end: now, empty: !ev.length,
    kills: [...kills.values()].sort((a, b) => b.count - a.count || a.name.localeCompare(b.name, "es")), killCount, foeXP,
    xpAwarded, pendingXP: Math.max(0, foeXP - xpAwarded), chars, itemCount, gain, spent, net: gain - spent };
}

const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
/** Cuerpo HTML del resumen (tarjeta de chat y diario). `t` = textos ya traducidos. */
export function summaryHtml(s, coins, t) {
  const sec = (title, inner) => inner ? `<h5>${esc(title)}</h5>${inner}` : "";
  const ul = items => items.length ? `<ul>${items.map(i => `<li>${i}</li>`).join("")}</ul>` : "";
  const foes = s.kills.map(k => `${esc(k.name)}${k.count > 1 ? ` ×${k.count}` : ""}${k.xp ? ` <small>(${k.xp} ${esc(t.xp)})</small>` : ""}`);
  const people = s.chars.map(p => {
    const bits = [];
    if (p.xp) bits.push(`<b>${signed(p.xp, Math.abs(p.xp))}</b> ${esc(t.xp)}`);
    if (p.levels.length) bits.push(`${esc(t.level)} ${esc(p.levels.join(", "))}`);
    if (p.gain) bits.push(signed(1, formatCopper(p.gain, coins)));
    if (p.spent) bits.push(signed(-1, formatCopper(p.spent, coins)));
    if (p.items.length) bits.push(`${esc(t.items)}: ${p.items.map(i => esc(i.name) + (i.qty > 1 ? ` ×${i.qty}` : "")).join(", ")}`);
    return bits.length ? `<b>${esc(p.actor)}</b> — ${bits.join(" · ")}` : "";
  }).filter(Boolean);
  return sec(t.foes, ul(foes)) + sec(t.chars, ul(people));
}
