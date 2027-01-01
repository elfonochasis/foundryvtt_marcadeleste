import { foreign } from "../ruleset.mjs";
const { HandlebarsApplicationMixin } = foundry.applications.api;
const { ItemSheetV2 } = foundry.applications.sheets;
const TE = () => foundry.applications.ux.TextEditor.implementation;
const L = k => game.i18n.localize(k);

import { MASTERY_TABLES } from "../mastery.mjs";
import { extraSaveKeys } from "../extras.mjs";
import { insideContainer, ajustarNombre } from "./actor-sheets.mjs";
export class MarcaItemSheet extends HandlebarsApplicationMixin(ItemSheetV2) {
  static DEFAULT_OPTIONS = {
    classes: ["marca", "sheet", "item"], position: { width: 640, height: 640 }, window: { resizable: true }, form: { submitOnChange: true },
    actions: {
      addAbilityMod: function () { const a = foundry.utils.deepClone(this.document.system.abilityMods ?? []); a.push({ ability: "fue", mode: "set", value: 19 }); return this.document.update({ "system.abilityMods": a }); },
      delAbilityMod: function (e, t) { const a = foundry.utils.deepClone(this.document.system.abilityMods ?? []); a.splice(Number(t.dataset.index), 1); return this.document.update({ "system.abilityMods": a }); },
      addFeature: function () { const a = foundry.utils.deepClone(this.document.system.features ?? []); a.push({ name: "", description: "", level: 1 }); return this.document.update({ "system.features": a }); },
      removeFeature: function (e, t) { const a = foundry.utils.deepClone(this.document.system.features ?? []); a.splice(Number(t.dataset.index), 1); return this.document.update({ "system.features": a }); },
      addExtra: function () { const a = foundry.utils.deepClone(this.document.system.extras ?? []); a.push({ label: "", damage: "", type: "", save: "", onSave: "", effect: "" }); return this.document.update({ "system.extras": a }); },
      removeExtra: function (e, t) { const a = foundry.utils.deepClone(this.document.system.extras ?? []); a.splice(Number(t.dataset.index), 1); return this.document.update({ "system.extras": a }); },
      addSituational: function () { const a = foundry.utils.deepClone(this.document.system.situational ?? []); a.push({ label: "", value: 1, applies: "save" }); return this.document.update({ "system.situational": a }); },
      removeSituational: function (e, t) { const a = foundry.utils.deepClone(this.document.system.situational ?? []); a.splice(Number(t.dataset.index), 1); return this.document.update({ "system.situational": a }); },
      /* Tabla de progresión de una clase propia: añadir el siguiente nivel (copia el anterior y suma el incremento de PX) o quitar el último */
      addLevel: function () {
        const sys = this.document.system, a = foundry.utils.deepClone(sys.progression ?? []), last = a.at(-1), prev = a.at(-2);
        const step = sys.xpIncrement || (last && prev ? last.xp - prev.xp : 0) || (last?.xp ?? 0);
        const nsave = CONFIG.MARCA.saves.length;
        a.push(last ? { ...foundry.utils.deepClone(last), level: last.level + 1, xp: last.xp + step, features: "" }
          : { level: 1, xp: 0, ba: 0, thac0: 0, saves: Array(nsave).fill(0), slots: [], cantrips: 0, features: "" });
        return this.document.update({ "system.progression": a });
      },
      removeLevel: function () { const a = foundry.utils.deepClone(this.document.system.progression ?? []); a.pop(); return this.document.update({ "system.progression": a }); }
    }
  };
  static PARTS = { body: { template: "systems/marca-del-este/templates/item/item-sheet.hbs", scrollable: [".item-scroll"] } };
  async render(options = {}, _options = {}) { if (foreign(this.document)) return this; return super.render(options, _options); }

  _onRender(context, options) {
    super._onRender?.(context, options);
    ajustarNombre(this.element, 12);
  }

  async _prepareContext(options) {
    const ctx = await super._prepareContext(options);
    const t = this.document.type, sys = this.document.system, M = CONFIG.MARCA;
    return Object.assign(ctx, {
      item: this.document, system: sys, type: t, editable: this.isEditable, typeLabel: L(`TYPES.Item.${t}`), isD20: M.variant.like === "d20",
      isFeature: t === "feature", abilityChoices: Object.fromEntries(M.abilities.map(k => [k, L(`MARCA.Abilities.${k}`)])), modeChoices: { set: L("MARCA.Magic.ModeSet"), add: L("MARCA.Magic.ModeAdd") },
      masteryChoices: t === "weapon" && M.variant.like === "osr" && M.variant.engine !== "estelar" ? Object.fromEntries([["", L("MARCA.Mastery.Auto")], ...MASTERY_TABLES.map(x => [x.title, x.title])]) : null,
      containerChoices: this.document.parent ? Object.fromEntries([["", "—"], ...this.document.parent.items.filter(i => i.system.isContainer && i.id !== this.document.id && !insideContainer(this.document.parent, i.id, this.document.id)).map(i => [i.id, i.name])]) : null,
      usesChoices: { "": game.i18n.localize("MARCA.UsesNone"), day: game.i18n.localize("MARCA.PerDay"), encounter: game.i18n.localize("MARCA.PerEncounter") },
      extraSaveChoices: Object.fromEntries([["", "—"], ...extraSaveKeys().map(([k, l]) => [k, L(l)])]),
      extraOnSaveChoices: { "": "—", negates: L("MARCA.Extra.OnSave.negates"), half: L("MARCA.Extra.OnSave.half") },
      extras: (sys.extras ?? []).map((e, i) => ({ ...e, i })),
      isPhysical: ["weapon", "armor", "equipment", "consumable"].includes(t),
      isWeapon: t === "weapon", isArmor: t === "armor", isEquipment: t === "equipment", isConsumable: t === "consumable",
      appliesChoices: { save: L("MARCA.AppliesSave"), check: L("MARCA.AppliesCheck"), attack: L("MARCA.AppliesAttack") },
      isSpell: t === "spell", isClass: t === "class", isSpecies: t === "species", isCustomizable: ["class", "species"].includes(t),
      abilityList: M.abilities.map(k => ({ key: k, short: `MARCA.AbilitiesShort.${k}` })),
      theme: M.variant.theme, unit: M.variant.weightUnit,
      castingChoices: { "": "—", arcane: L("MARCA.Arcane"), divine: L("MARCA.Divine"), ...(CONFIG.MARCA.variant.engine === "estelar" ? { biogel: "Biogel" } : {}) },
      primaryChoices: Object.fromEntries([["", "—"], ...M.abilities.map(k => [k, L(`MARCA.Abilities.${k}`)])]),
      rulesetChoices: Object.fromEntries(M.rulesets.map(r => [r, L(M.variants[r].label)])),
      progression: t === "class" ? sys.progression.map((r, i) => ({ ...r, i, savesText: r.saves.join(","), slotsText: r.slots.join(","), extraText: (r.extra ?? []).join(",") })) : [],
      enriched: await TE().enrichHTML(sys.description, { relativeTo: this.document })
    });
  }
  /** "12,13,14" -> [12,13,14] en la tabla de progresión. */
  _processFormData(event, form, formData) {
    const data = super._processFormData(event, form, formData);
    const prog = data.system?.progression;
    if (prog) {
      const toArr = v => (typeof v === "string" ? v.split(/[,\s]+/).filter(x => x !== "").map(Number).filter(n => !Number.isNaN(n)) : v);
      for (const r of Object.values(prog)) { r.saves = toArr(r.saves ?? ""); r.slots = toArr(r.slots ?? ""); r.extra = toArr(r.extra ?? ""); }
    }
    return data;
  }
}
