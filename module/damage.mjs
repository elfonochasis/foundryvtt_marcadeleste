/* Aplicar daño/curación a objetivos: resolución de objetivos, reenvío al Director cuando el jugador no es propietario, y daño automático */
const ID = "marca-del-este", SOCKET = `system.${ID}`;
const L = k => game.i18n.localize(k);

export const currentTargets = () => {
  const t = game.user.targets;
  if (!t) return [];
  if (typeof t[Symbol.iterator] === "function") return [...t];
  const f = t.first?.(); return f ? [f] : [];
};
export const targetFlag = tokens => tokens.map(t => t.document?.uuid ?? t.uuid).filter(Boolean);

/** Modifica los PG de un actor. Si el usuario no es propietario, se pide al Director conectado. */
export async function applyTo(actor, kind, amount) {
  if (!actor) return;
  if (actor.isOwner) return run(actor, kind, amount);
  if (!game.users.activeGM) return ui.notifications.warn(game.i18n.format("MARCA.Chat.NoPermission", { name: actor.name }));
  game.socket.emit(SOCKET, { type: "apply", uuid: actor.uuid, kind, amount });
}
function run(actor, kind, amount) {
  if (kind === "damage") return actor.applyDamage(amount);
  if (kind === "half") return actor.applyDamage(Math.floor(amount / 2));
  if (kind === "nonlethal") return actor.applyDamage(amount, { nonlethal: true });
  if (kind === "heal") return actor.applyHealing(amount);
}
export function registerSocket() {
  game.socket.on(SOCKET, async d => {
    if (d?.type !== "apply" || !game.user.isGM || game.users.activeGM?.id !== game.user.id) return;
    const actor = await fromUuid(d.uuid);
    if (actor) run(actor, d.kind, Number(d.amount));
  });
}

/** Objetivos de un botón del chat: los de la tarjeta, si no los marcados, si no los seleccionados (el daño nunca recae en el propio atacante por selección). */
export async function resolveTargets(msg, mode) {
  const flagged = [];
  for (const u of msg.flags?.[ID]?.targets ?? []) { const d = await fromUuid(u); if (d?.actor) flagged.push(d); }
  if (flagged.length) return flagged.map(d => ({ name: d.name, actor: d.actor }));
  const harm = ["damage", "half", "nonlethal"].includes(mode);
  const marked = currentTargets(), sel = canvas.tokens?.controlled ?? [];
  const speaker = msg.speaker?.token;
  const pool = harm ? (marked.length ? marked : sel.filter(t => t.id !== speaker && t.actor?.id !== msg.speaker?.actor))
                    : (sel.length ? sel : marked);
  return pool.map(t => ({ name: t.name, actor: t.actor }));
}

/** Resultado del último ataque, para no descontar daño tras un fallo cuando se tira siempre ataque y daño. */
let last = null;
export const noteAttack = (actor, hit) => { last = { id: actor.id, hit }; };
let missedLast = false;
/** `extra`: efecto añadido del arma; respeta el resultado del ataque ya consumido por el daño principal. */
export async function autoApply(actor, amount, { extra = false } = {}) {
  if (!game.settings.get(ID, "autoDamage")) return;
  const targets = currentTargets().filter(t => t.actor);
  const missed = extra ? missedLast : last?.id === actor.id && last.hit === false;
  if (!extra) { last = null; missedLast = missed; }
  if (!targets.length || missed) return;
  for (const t of targets) await applyTo(t.actor, "damage", amount);
}
