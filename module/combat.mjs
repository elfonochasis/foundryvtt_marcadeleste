/* Aventuras: iniciativa por bandos (1d6 por grupo; regla base). La individual con DES es la regla opcional del manual. */
const ID = "marca-del-este";
export class MarcaCombat extends Combat {
  async rollInitiative(ids, options = {}) {
    if (CONFIG.MARCA.variant.engine !== "osr" || game.settings.get(ID, "initMode") !== "side") return super.rollInitiative(ids, options);
    ids = typeof ids === "string" ? [ids] : ids;
    const side = c => (c.token?.disposition ?? (c.actor?.type === "npc" ? -1 : 1)) >= 0 ? "pc" : "foe";
    const rolls = {}, updates = [];
    for (const id of ids) {
      const c = this.combatants.get(id); if (!c?.isOwner) continue;
      const k = side(c);
      rolls[k] ??= (await new Roll("1d6").evaluate()).total;
      updates.push({ _id: id, initiative: rolls[k] });
    }
    if (updates.length) await this.updateEmbeddedDocuments("Combatant", updates);
    return this;
  }
}
