/* Bandos e iniciativa. Modo «por bandos»: una sola tirada por bando (Aventuras 1d6, Crónicas 1d10); gana el bando más alto.
   Modo «individual»: la tirada normal de cada combatiente. Cada combatiente pertenece a un bando que se ve y se cambia en el rastreador. */
const ID = "marca-del-este";
const L = k => game.i18n.localize(k);
export const SIDES = ["pc", "foe", "other"];
const SIDE_COLOR = { pc: "#2b6cb0", foe: "#a31515", other: "#7a7a7a" };
const FRIENDLY_ROLES = ["hireling", "companion", "mount"];

/** Bando por defecto: aventureros y sus ayudantes/compañeros/monturas, enemigos según la disposición del token */
export function defaultSide(actor, disposition) {
  if (actor?.type === "character" || FRIENDLY_ROLES.includes(actor?.system?.role)) return "pc";
  if (disposition > 0) return "pc";
  if (disposition === 0) return "other";
  return "foe";
}
/** Bando de un combatiente: el asignado a mano (combatiente o token) o el de por defecto */
export const sideOf = c => c.getFlag?.(ID, "side") ?? c.token?.getFlag?.(ID, "side") ?? defaultSide(c.actor, c.token?.disposition ?? (c.actor?.type === "npc" ? -1 : 1));
export const sideLabel = k => L(`MARCA.Side.${k}`);

export async function setSide(combatant, side) {
  await combatant.setFlag(ID, "side", side);
}
/** Asigna los tokens seleccionados a un bando (también a sus combatientes si hay combate) */
export async function assignSelected(side) {
  const tokens = canvas.tokens?.controlled ?? [];
  if (!tokens.length) return ui.notifications.warn(L("MARCA.Side.NoSelection"));
  for (const t of tokens) {
    await t.document.setFlag(ID, "side", side);
    const c = game.combat?.combatants.find(x => x.tokenId === t.id);
    if (c) await c.setFlag(ID, "side", side);
  }
  ui.notifications.info(game.i18n.format("MARCA.Side.Assigned", { n: tokens.length, side: sideLabel(side) }));
}

export class MarcaCombat extends Combat {
  get sideMode() { return game.settings.get(ID, "initMode") === "side"; }
  get sideDie() { return CONFIG.MARCA.variant.engine === "estelar" ? "1d20" : CONFIG.MARCA.variant.like === "osr" ? "1d6" : "1d10"; }

  async rollInitiative(ids, options = {}) {
    if (!this.sideMode) return super.rollInitiative(ids, options);
    ids = typeof ids === "string" ? [ids] : [...ids];
    const mine = ids.map(id => this.combatants.get(id)).filter(c => c?.isOwner);
    const cache = foundry.utils.deepClone(this.getFlag(ID, "sideRolls") ?? {});
    if (cache.round !== this.round) { cache.round = this.round; cache.values = {}; }
    const rows = [];
    for (const k of SIDES) if (mine.some(c => sideOf(c) === k) && cache.values[k] === undefined) {
      const r = await new Roll(this.sideDie).evaluate();
      cache.values[k] = r.total; rows.push([sideLabel(k), r.total]);
      if (game.dice3d) await game.dice3d.showForRoll(r, game.user, true);
    }
    await this.setFlag(ID, "sideRolls", cache);
    const updates = mine.map(c => ({ _id: c.id, initiative: cache.values[sideOf(c)] }));
    if (updates.length) await this.updateEmbeddedDocuments("Combatant", updates);
    if (rows.length) await this.#announce(cache.values);
    return this;
  }
  async #announce(values) {
    const { buildCard, ICONS } = await import("./chat.mjs");
    const order = Object.entries(values).sort((a, b) => b[1] - a[1]);
    const tie = order.length > 1 && order[0][1] === order[1][1];
    await ChatMessage.create({ content: buildCard({ title: L("MARCA.Side.Initiative"), subtitle: `${L("MARCA.Round")} ${this.round}`, icon: ICONS.init,
      rows: order.map(([k, v]) => [sideLabel(k), v]),
      outcome: { type: "info", label: tie ? L("MARCA.Side.Tie") : game.i18n.format("MARCA.Side.First", { side: sideLabel(order[0][0]) }) } }) });
  }
}

/** Rastreador: etiqueta de bando en cada combatiente (un clic la cambia) y una nota explicativa */
export function registerCombatUI() {
  Hooks.on("renderCombatTracker", (app, html) => {
    const root = html instanceof HTMLElement ? html : html[0], combat = app.viewed ?? game.combat;
    if (!root || !combat) return;
    if (combat.sideMode && !root.querySelector(".marca-side-note")) {
      const n = document.createElement("p"); n.className = "marca-side-note";
      n.textContent = L("MARCA.Side.Hint");
      (root.querySelector("#combat-tracker") ?? root.querySelector("ol") ?? root).before(n);
    }
    root.querySelectorAll("li.combatant[data-combatant-id]").forEach(li => {
      if (li.querySelector(".side-chip")) return;
      const c = combat.combatants.get(li.dataset.combatantId); if (!c) return;
      const k = sideOf(c), chip = document.createElement("a");
      chip.className = `side-chip side-${k}`; chip.textContent = sideLabel(k); chip.title = L("MARCA.Side.Change"); chip.style.setProperty("--side", SIDE_COLOR[k]);
      if (game.user.isGM) chip.addEventListener("click", ev => { ev.preventDefault(); ev.stopPropagation(); setSide(c, SIDES[(SIDES.indexOf(k) + 1) % SIDES.length]); });
      (li.querySelector(".token-name") ?? li).append(chip);
    });
  });
  Hooks.on("updateCombatant", (c, ch) => { if (ch.flags?.[ID]?.side !== undefined) ui.combat?.render(); });
  Hooks.on("updateCombat", (cb, ch) => { if (ch.flags?.[ID]?.sideRolls) ui.combat?.render(); });
}
