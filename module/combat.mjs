/* Iniciativa configurable: individual o por bando (un único 1d6 para amigos y otro para enemigos) */
const ID = "marca-del-este";
export class MarcaCombat extends Combat {
  async rollInitiative(ids, options = {}) {
    if (game.settings.get(ID, "initMode") !== "side") return super.rollInitiative(ids, options);
    ids = typeof ids === "string" ? [ids] : ids;
    const side = c => (c.token?.disposition ?? (c.actor?.type === "npc" ? -1 : 1)) >= 0 ? "pc" : "foe";
    const rolls = {}, updates = [];
    for (const id of ids) {
      const c = this.combatants.get(id); if (!c?.isOwner) continue;
      const k = side(c);
      rolls[k] ??= (await new Roll("1d6").evaluate()).total;
      updates.push({ _id: id, initiative: rolls[k] + (c.actor?.system.abilities?.des?.init ?? 0) * 0.01 });
    }
    if (updates.length) await this.updateEmbeddedDocuments("Combatant", updates);
    return this;
  }
}
