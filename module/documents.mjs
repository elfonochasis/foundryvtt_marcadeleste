import { card, ICONS } from "./chat.mjs";
export class MarcaActor extends Actor {
  getRollData() { const s = this.system; return { abilities: s.abilities, details: s.details, ac: s.ac, hp: s.hp, level: s.details?.level ?? 1 }; }

  /** nonlethal: daño atenuado (puñetazos, porras): deja a 0 PG como mucho; inconsciente pero sin desangrarse ni morir */
  async applyDamage(damage, { nonlethal = false } = {}) {
    damage = Math.round(damage);
    if (CONFIG.MARCA.variant.engine === "osr") damage = Math.max(1, damage);
    const before = this.system.hp.value;
    let value = before - damage;
    if (nonlethal) value = Math.max(value, Math.min(this.system.hp.value, 0));
    await this.update({ "system.hp.value": value });
    const note = value <= this.system.hp.deathAt ? game.i18n.localize("MARCA.Dead") : value <= 0 ? game.i18n.localize("MARCA.Unconscious") : "";
    return card({ actor: this, title: game.i18n.localize("MARCA.Damage"), icon: ICONS.damage,
      rows: [[game.i18n.localize("MARCA.HP"), `−${damage}  →  ${value} / ${this.system.hp.max}`]], outcome: { type: note ? "fail" : "info", label: note || `${value} / ${this.system.hp.max}` },
      buttons: !game.settings.get("marca-del-este", "chatButtons") ? [] : [{ action: "undo", icon: "rest", label: game.i18n.localize("MARCA.Chat.Undo"), data: { actor: this.uuid, hp: before } }] });
  }
  async applyHealing(amount) {
    const hp = this.system.hp, value = Math.min(hp.max, hp.value + Math.round(amount));
    await this.update({ "system.hp.value": value });
    return card({ actor: this, title: game.i18n.localize("MARCA.Healing"), icon: ICONS.heal, rows: [[game.i18n.localize("MARCA.HP"), `+${value - hp.value}  →  ${value} / ${hp.max}`]],
      buttons: !game.settings.get("marca-del-este", "chatButtons") ? [] : [{ action: "undo", icon: "rest", label: game.i18n.localize("MARCA.Chat.Undo"), data: { actor: this.uuid, hp: hp.value } }] });
  }

  get coinDefs() { return CONFIG.MARCA.variant.coins; }
  coinValue(key) { return this.coinDefs.find(c => c.key === key)?.value ?? 1; }

  /** Gasta `cost` (en cobre). Usa primero las monedas pequeñas y devuelve el cambio. */
  async spendCopper(cost) {
    const coins = [...this.coinDefs].sort((a, b) => a.value - b.value);
    const w = Object.fromEntries(coins.map(c => [c.key, this.system.money[c.key] || 0]));
    if (coins.reduce((t, c) => t + w[c.key] * c.value, 0) < cost) return false;
    let need = cost;
    for (const c of coins) { const use = Math.min(w[c.key], Math.floor(need / c.value)); w[c.key] -= use; need -= use * c.value; }
    if (need > 0) {
      const coin = coins.find(c => w[c.key] > 0 && c.value >= need);
      if (!coin) return false;
      w[coin.key]--; let change = coin.value - need;
      for (const d of [...coins].reverse()) { const n = Math.floor(change / d.value); w[d.key] += n; change -= n * d.value; }
    }
    await this.update(Object.fromEntries(Object.entries(w).map(([k, v]) => [`system.money.${k}`, v])));
    return true;
  }
  async addCoins(key, amount) { return this.update({ [`system.money.${key}`]: Math.max(0, (this.system.money[key] || 0) + amount) }); }
}
export class MarcaItem extends Item {}
