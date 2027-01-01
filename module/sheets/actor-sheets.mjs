import * as M from "../macros.mjs";
import { rollInitiative, card, ICONS } from "../chat.mjs";
import { foreign } from "../ruleset.mjs";
import { statusList } from "../status.mjs";
import * as SK from "../skills.mjs";
import * as MA from "../mastery.mjs";
import * as OP from "../optional.mjs";
import { delFormulario, listaViva } from "../guardado.mjs";
const { HandlebarsApplicationMixin } = foundry.applications.api;
const { ActorSheetV2 } = foundry.applications.sheets;
const TE = () => foundry.applications.ux.TextEditor.implementation;
const T = n => `systems/marca-del-este/templates/actor/${n}.hbs`;
const L = k => game.i18n.localize(k);
const itemOf = (sheet, el) => sheet.document.items.get(el.closest("[data-item-id]")?.dataset.itemId);


/* Posturas y condiciones: botones de la hoja (la lista completa está en el HUD del token) */
/** ¿`id` está dentro de `ancestor` (directa o indirectamente)? Evita ciclos de contenedores. */
export function insideContainer(actor, id, ancestor) {
  const seen = new Set();
  for (let c = actor.items.get(id)?.system.container; c && !seen.has(c); c = actor.items.get(c)?.system.container) { if (c === ancestor) return true; seen.add(c); }
  return false;
}
/** Favoritos primero; el contenido de cada contenedor aparece justo debajo, sangrado, con el resumen de su carga. */
function arrange(actor, list) {
  const byId = new Map(list.map(r => [r.id, r])), kids = new Map(), roots = [];
  for (const r of list) {
    const c = r.system.container;
    r.fav = !!r.system.favorite; r.depth = 0;
    r.inName = c && !byId.has(c) ? (actor.items.get(c)?.name ?? "") : "";   // contenedor en otra lista: se indica con su nombre
    if (c && byId.has(c) && c !== r.id && !insideContainer(actor, c, r.id)) { if (!kids.has(c)) kids.set(c, []); kids.get(c).push(r); } else roots.push(r);
    if (r.system.isContainer) {
      const inside = actor.items.filter(i => i.system.container === r.id);
      r.contents = inside.length; r.contentsLoad = Math.round(inside.reduce((t, i) => t + (CONFIG.MARCA.variant.like === "d20" ? i.system.ve : i.system.weight) * i.system.quantity, 0) * 100) / 100;
    }
  }
  const out = [], cmp = (x, y) => (y.fav - x.fav);
  const walk = (r, d) => { r.depth = d; out.push(r); for (const k of (kids.get(r.id) ?? []).sort(cmp)) walk(k, d + 1); };
  roots.sort(cmp).forEach(r => walk(r, 0));
  return out;
}
function stanceList(actor) {
  const d20 = CONFIG.MARCA.variant.like === "d20", ids = CONFIG.MARCA.variant.engine === "estelar" ? ["carga", "defensiva", "apuntando"] : d20 ? ["defensiva", "apuntando"] : ["carga", "apuntando"];
  const on = new Set(actor.effects.filter(e => !e.disabled).flatMap(e => [...e.statuses]));
  const stance = ids.map(id => ({ id, on: on.has(id), label: `MARCA.Status.${id}`, hint: `MARCA.StatusHint.${id}`, img: statusList().find(s => s.id === id)?.img }));
  const others = statusList().filter(s => on.has(s.id) && !ids.includes(s.id)).map(s => ({ id: s.id, label: s.name, img: s.img }));
  return { stance, others };
}

/** Reduce el tamaño del nombre de la cabecera hasta que quepa entero. */
export function ajustarNombre(root, min = 15) {
  const el = root?.querySelector?.("input.name"); if (!el) return;
  const fit = () => { el.style.fontSize = ""; let fs = parseFloat(getComputedStyle(el).fontSize);
    for (let i = 0; i < 40 && el.scrollWidth > el.clientWidth + 1 && fs > min; i++) { fs *= 0.92; el.style.fontSize = fs + "px"; }
    el.title = el.value; };
  fit(); el.addEventListener("input", fit);
}

export class MarcaActorSheet extends HandlebarsApplicationMixin(ActorSheetV2) {
  /** Lo que el esquema rechazaría se ajusta o se queda como estaba: un solo valor malo no puede dejar la hoja sin guardar. */
  _processFormData(ev, form, fd) { return delFormulario(this, super._processFormData(ev, form, fd)); }
  static DEFAULT_OPTIONS = {
    classes: ["marca", "sheet", "actor"], position: { width: 1000, height: 880 }, window: { resizable: true },
    form: { submitOnChange: true },
    actions: {
      addMastery: function () { return MA.addMasteryDialog(this.document); },
      delMastery: function (e, t) { return MA.removeMastery(this.document, Number(t.dataset.index)); },
      rollExtSkill: function (e, t) { return SK.rollExtSkill(this.document, Number(t.dataset.index)); },
      addExtSkill: function () { return SK.addExtSkillDialog(this.document); },
      delExtSkill: function (e, t) { return SK.removeExtSkill(this.document, Number(t.dataset.index)); },
      rollAbility: function (e, t) { return M.rollAbility(this.document, t.dataset.key); },
      rollSave: function (e, t) { return M.rollSave(this.document, t.dataset.key); },
      rollAttack: function (e, t) { return M.rollAttack(this.document, itemOf(this, t), { ask: e.shiftKey }); },
      rollDamage: function (e, t) { return M.rollDamage(this.document, itemOf(this, t)); },
      rollInitiative: function () { return rollInitiative(this.document); },
      toggleStatus: function (e, t) { return this.document.toggleStatusEffect(t.dataset.status); },
      castSpell: function (e, t) { return M.castSpell(this.document, itemOf(this, t)); },
      uncastSpell: function (e, t) { const i = itemOf(this, t); return i.update({ "system.used": Math.max(0, i.system.used - 1) }); },
      prepUp: function (e, t) { return M.memorize(this.document, itemOf(this, t), 1); },
      prepDown: function (e, t) { return M.memorize(this.document, itemOf(this, t), -1); },
      rest: function () { return M.rest(this.document); },
      disarm: function () { return M.disarm(this.document); },
      grapple: function () { return M.grapple(this.document); },
      concentration: function () { return M.concentration(this.document); },
      addJournal: function () { return M.journalDialog(this.document); },
      delJournal: function (e, t) { return M.deleteJournal(this.document, Number(t.dataset.index)); },
      wizard: function () { return M.createWizard(this.document); },
      addXP: function () { return OP.xpRulesOn() ? M.rewardXP(this.document) : M.xpDialog(this.document); },
      rollSanity: function () { return OP.rollSanity(this.document); },
      editSanity: function () { return OP.editSanity(this.document); },
      toggleItem: function (e, t) {
        const li = t.closest("li"), id = li.dataset.itemId; this._openItems ??= new Set();
        li.classList.toggle("open") ? this._openItems.add(id) : this._openItems.delete(id);
      },
      ejectItem: function (e, t) { return itemOf(this, t).update({ "system.container": "" }); },
      toggleFav: function (e, t) { const i = itemOf(this, t); return i.update({ "system.favorite": !i.system.favorite }); },
      splitStack: function (e, t) { return M.splitStack(this.document, itemOf(this, t)); },
      onlyFavs: function () { this._onlyFavs = !this._onlyFavs; this._applyFilter(); },
      addQuickMod: function () { const a = listaViva(this, "system.situational"); a.push({ label: "", value: 2, applies: "save" }); return this.document.update({ "system.situational": a }); },
      removeQuickMod: function (e, t) { const a = listaViva(this, "system.situational"); a.splice(Number(t.dataset.index), 1); return this.document.update({ "system.situational": a }); },
      useSpellItem: function (e, t) { return M.useSpellItem(this.document, itemOf(this, t)); },
      consume: function (e, t) { return M.consume(this.document, itemOf(this, t)); },
      qtyUp: function (e, t) { return M.changeQty(itemOf(this, t), 1); },
      qtyDown: function (e, t) { return M.changeQty(itemOf(this, t), -1); },
      payMoney: function () { return M.moneyDialog(this.document, "pay"); },
      receiveMoney: function () { return M.moneyDialog(this.document, "receive"); },
      initialHP: function () { return M.initialHP(this.document); },
      levelUp: function () { return M.levelUp(this.document); },
      chooseSlot: function (e, t) { return M.chooseFromList(t.dataset.slot, this.document); },
      removeSlot: function (e, t) { return this.document.items.get(t.dataset.id)?.delete(); },
      itemEdit: function (e, t) { return itemOf(this, t).sheet.render({ force: true }); },
      itemChat: function (e, t) { return M.chatFeature(this.document, itemOf(this, t)); },
      useFeature: function (e, t) { return M.useFeature(this.document, itemOf(this, t)); },
      usesUp: function (e, t) { const i = itemOf(this, t); return i.update({ "system.uses.value": Math.min(i.system.uses.max, i.system.uses.value + 1) }); },
      syncFeatures: function () { return M.syncFeatures(this.document); },
      toggleFeature: function (e, t) {   // despliega/colapsa la descripción sin volver a pintar la hoja
        const li = t.closest("li"), id = li.dataset.itemId, set = (this._openFeatures ??= new Set());
        const open = li.classList.toggle("open"); open ? set.add(id) : set.delete(id);
      },
      itemEquip: function (e, t) { const i = itemOf(this, t); if (!i.system.equipped && !M.checkRestrictions(this.document, i)) return; return i.update({ "system.equipped": !i.system.equipped }); },
      itemDelete: async function (e, t) {
        const i = itemOf(this, t);
        if (await foundry.applications.api.DialogV2.confirm({ window: { title: L("MARCA.Delete") }, content: `<p>${i.name}</p>` })) return i.delete();
      },
      itemOpen: function (e, t) { return fromUuid(t.dataset.uuid).then(d => d?.sheet.render({ force: true })); }
    }
  };
  static PARTS = {
    header: { template: T("header") }, tabs: { template: "templates/generic/tab-navigation.hbs" },
    stats: { template: T("stats"), scrollable: [""] }, extskills: { template: T("extskills"), scrollable: [""] }, combat: { template: T("combat"), scrollable: [""] },
    inventory: { template: T("inventory"), scrollable: [""] }, spells: { template: T("spells"), scrollable: [""] },
    features: { template: T("features"), scrollable: [""] }, bio: { template: T("bio"), scrollable: [""] }
  };
  tabGroups = { primary: "stats" };
  _openFeatures = new Set();

  async render(options = {}, _options = {}) { if (foreign(this.document)) return this; return super.render(options, _options); }

  /** La pestaña de habilidades extendidas solo existe en Aventuras y Crónicas, con el ajuste activado o si el personaje ya tiene habilidades. */
  _showMastery() { return CONFIG.MARCA.variant.like === "osr" && CONFIG.MARCA.variant.engine !== "estelar" && (MA.masteryOn() || this.document.system.masteries?.length > 0); }
  _showExtSkills() { return CONFIG.MARCA.variant.engine !== "estelar" && (SK.skillsOn() || this.document.system.extSkills?.length > 0); }
  _configureRenderParts(options) { const parts = super._configureRenderParts(options); if (!this._showExtSkills()) delete parts.extskills; return parts; }

  _getTabs() {
    const defs = { stats: "gi-stats", skills: "gi-features", extskills: "gi-features", combat: "gi-combat", inventory: "gi-inventory", spells: "gi-spells", features: "gi-features", bio: "gi-bio" };
    const tabs = {};
    for (const [id, icon] of Object.entries(defs)) {
      if (!(id in this.constructor.PARTS)) continue;
      if (id === "extskills" && !this._showExtSkills()) continue;
      const active = this.tabGroups.primary === id;
      tabs[id] = { id, group: "primary", icon: `gi ${icon}`, label: `MARCA.Tabs.${id}`, active, cssClass: active ? "active" : "" };
    }
    return tabs;
  }

  async _prepareContext(options) {
    const ctx = await super._prepareContext(options);
    const actor = this.document, sys = actor.system, v = CONFIG.MARCA.variant, M_ = CONFIG.MARCA;
    ctx.appliesChoices = { save: L("MARCA.AppliesSave"), check: L("MARCA.AppliesCheck"), attack: L("MARCA.AppliesAttack") };
    const isD20 = v.like === "d20", lvl = sys.details.level;
    const load = i => Math.round((isD20 ? i.system.ve : i.system.weight) * i.system.quantity * 100) / 100;
    const rows = list => list.map(i => ({ id: i.id, name: i.name, img: i.img, system: i.system, load: load(i), type: i.type }));
    const byType = t => actor.items.filter(i => i.type === t).sort((a, b) => a.sort - b.sort);

    const levels = [];
    const cant = byType("spell").filter(s => s.system.level === 0);
    if (cant.length || sys.cantrips) levels.push({ level: 0, cantrip: true, max: sys.cantrips, prepared: 0, over: false, spells: cant.map(s => ({ id: s.id, name: s.name, img: s.img, system: s.system, pips: [] })) });
    for (let l = 1; l <= 9; l++) {
      const spells = byType("spell").filter(s => s.system.level === l);
      const prepared = spells.reduce((t, s) => t + s.system.prepared, 0), max = sys.spells.slots[l].max;
      if (sys.slotsAuto ? (max === 0 && !spells.length) : (l > 3 && !spells.length && !max)) continue;
      levels.push({ level: l, max, prepared, over: prepared > max,
        spells: spells.map(s => ({ id: s.id, name: s.name, img: s.img, system: s.system, pips: Array.from({ length: Math.min(200, s.system.prepared) }, (_, i) => ({ spent: i < s.system.used })) })) });
    }
    const classCard = (cls, level) => cls && { id: cls.id, uuid: cls.uuid, name: cls.name, img: cls.img, system: cls.system, level,
      reqs: Object.entries(cls.system.requirements).filter(([, n]) => n).map(([k, n]) => `${L("MARCA.AbilitiesShort." + k)} ${n}`).join(", "),
      rows: cls.system.progression.filter(r => r.level <= level && r.features), next: cls.system.progression.find(r => r.level === level + 1) };
    const spc = sys.speciesItem;

    return Object.assign(ctx, {
      actor, system: sys, variant: v, theme: v.theme, editable: this.isEditable,
      isD20, isOSR: !isD20, isEst: v.engine === "estelar", savesAuto: sys.savesAuto, slotsAuto: sys.slotsAuto, tabs: this._getTabs(), unit: v.weightUnit,
      slotList: [
        { key: "class1", label: "MARCA.Slot.class1", item: sys.class1, show: true },
        { key: "class2", label: "MARCA.Slot.class2", item: sys.class2, show: isD20 },
        { key: "species", label: "MARCA.Slot.species", item: spc, show: isD20 }],
      abilities: M_.abilities.map(k => ({ key: k, label: `MARCA.Abilities.${k}`, ...sys.abilities[k], value: sys.abilities[k].base ?? sys.abilities[k].value, total: sys.abilities[k].value, delta: (sys.abilities[k].value - (sys.abilities[k].base ?? sys.abilities[k].value)) })),
      saves: M_.saves.map(k => ({ key: k, label: `MARCA.Saves.${k}`, value: sys.saves[k] })),
      sanity: OP.sanityOn() ? OP.sanityOf(actor) : null, extras: sys.extras, mastery: this._showMastery() ? sys.mastery : null,
      reqWarnings: sys.class1 ? M.requirementWarnings(actor, sys.class1) : [],
      weapons: rows(byType("weapon")), armors: rows(byType("armor")), equippedGear: [...rows(byType("weapon")).filter(r => r.system.equipped).map(r => ({ ...r, isWeapon: true })), ...rows(byType("armor")).filter(r => r.system.equipped)], gear: arrange(actor, rows(byType("equipment"))), consumables: arrange(actor, rows(byType("consumable"))),
      coins: v.coins.map(c => ({ ...c, count: sys.money[c.key] })),
      spellLevels: levels, ...stanceList(actor),
      classCards: [classCard(sys.class1, lvl), classCard(sys.class2, sys.level2)].filter(Boolean),
      speciesCard: spc && { id: spc.id, uuid: spc.uuid, name: spc.name, img: spc.img, system: spc.system },
      featureGroups: groupFeatures(byType("feature"), this._openFeatures), hasGranted: byType("feature").some(f => f.getFlag("marca-del-este", "grantedBy")), xpPercent: sys.xpPct, initMod: isD20 ? sys.abilities.des.mod : sys.abilities.des.init,
      enrichedNotes: await TE().enrichHTML(sys.notes, { relativeTo: actor })
    });
  }
  async _preparePartContext(partId, ctx) { ctx.tab = ctx.tabs[partId]; return ctx; }

  _onRender(context, options) {
    super._onRender?.(context, options);
    ajustarNombre(this.element, 12);
    const DD = foundry.applications.ux.DragDrop.implementation;
    if (!this._marcaDD) this._marcaDD = new DD({ dragSelector: "[data-item-id]", dropSelector: null,
      permissions: { dragstart: () => this.isEditable, drop: () => this.isEditable },
      callbacks: { dragstart: this._onDragStart.bind(this), drop: this._onDrop.bind(this) } });
    this._marcaDD.bind(this.element);
    this.element.querySelectorAll("ul.items li[data-item-id]").forEach(li => li.classList.toggle("open", !!this._openItems?.has(li.dataset.itemId)));
    const js = this.element.querySelector("input.journal-search");
    if (js) js.addEventListener("input", () => this.element.querySelectorAll(".journal-entry").forEach(e => { e.style.display = !js.value || e.dataset.text.toLowerCase().includes(js.value.toLowerCase()) ? "" : "none"; }));
    const q = this.element.querySelector("input.inv-search");
    if (q) { q.value = this._invQuery ?? ""; q.addEventListener("input", () => { this._invQuery = q.value; this._applyFilter(); }); this._applyFilter(); }
  }
  _applyFilter() {
    const q = (this._invQuery ?? "").trim().toLowerCase(), fav = !!this._onlyFavs;
    this.element?.querySelector('[data-tab="inventory"]')?.querySelectorAll("ul.items li[data-item-id]").forEach(li => {
      const hit = (!q || li.textContent.toLowerCase().includes(q)) && (!fav || li.classList.contains("fav"));
      li.style.display = hit ? "" : "none";
    });
    this.element?.querySelector("a[data-action=onlyFavs]")?.classList.toggle("on", fav);
  }
  _onDragStart(event) {
    const item = itemOf(this, event.currentTarget); if (!item) return;
    event.dataTransfer.setData("text/plain", JSON.stringify(item.toDragData()));
  }
  async _onDrop(event) {
    if (event._marcaHandled) return;
    event._marcaHandled = true;
    const data = TE().getDragEventData(event);
    if (data?.type !== "Item") return;
    const item = await Item.implementation.fromDropData(data);
    if (item?.parent === this.document && item.type === "spell") {   // arrastrar un conjuro del libro a un nivel = memorizarlo
      const zone = event.target.closest?.(".spell-level[data-level]");
      if (zone) {
        if (Number(zone.dataset.level) !== item.system.level) return ui.notifications.warn(L("MARCA.WrongSpellLevel"));
        return M.memorize(this.document, item, 1);
      }
    }
    if (item?.parent === this.document && item.system?.quantity !== undefined) {   // arrastrar un objeto sobre un contenedor lo guarda dentro
      const li = event.target.closest?.("li[data-item-id]"), box = li && this.document.items.get(li.dataset.itemId);
      if (box?.system.isContainer && box.id !== item.id) {
        if (insideContainer(this.document, box.id, item.id)) return ui.notifications.warn(L("MARCA.ContainerLoop"));
        return item.update({ "system.container": box.id });
      }
    }
    if (!item || item.parent === this.document) return;
    const rs = item.system.ruleset;
    if (rs && rs !== CONFIG.MARCA.variantKey) return ui.notifications.warn(L("MARCA.WrongRuleset"));
    const actor = this.document, v = CONFIG.MARCA.variant;
    if (item.type === "class") {
      let secondary = false;
      if (v.like === "d20" && actor.system.class1) {
        const choice = await foundry.applications.api.DialogV2.wait({ window: { title: item.name }, content: `<p>${L("MARCA.ClassSlotQuestion")}</p>`, rejectClose: false,
          buttons: [{ action: "p", label: L("MARCA.Slot.class1"), default: true }, { action: "s", label: L("MARCA.Slot.class2") }] });
        if (!choice) return;
        secondary = choice === "s";
      }
      return M.assignItem(actor, item, secondary);
    }
    if (item.type === "species") return M.assignItem(actor, item);
    if (["equipment", "consumable"].includes(item.type)) {
      const same = actor.items.find(i => i.type === item.type && i.name === item.name);
      if (same) return M.changeQty(same, item.system.quantity || 1);
    }
    return actor.createEmbeddedDocuments("Item", [item.toObject()]);
  }
}
const groupFeatures = (list, open = new Set()) => {
  const g = new Map();
  for (const f of list) { const k = f.system.source || L("MARCA.OtherFeatures"); if (!g.has(k)) g.set(k, []); g.get(k).push({ id: f.id, name: f.name, img: f.img, system: f.system, open: open.has(f.id) }); }
  return [...g].map(([label, items]) => ({ label, items: items.sort((a, b) => a.name.localeCompare(b.name, "es")) }));
};
const noSpells = () => { const p = { ...MarcaActorSheet.PARTS }; delete p.spells; return p; };
export class AventurasSheet extends MarcaActorSheet { static DEFAULT_OPTIONS = { classes: ["aventuras"] }; }
export class CronicasSheet extends MarcaActorSheet { static DEFAULT_OPTIONS = { classes: ["cronicas"] }; }
export class EstelarSheet extends MarcaActorSheet {
  static DEFAULT_OPTIONS = { classes: ["estelar"], actions: {
    rollSkill: function (e, t) { return CONFIG.MARCA.engine.rollSkill(this.document, t.dataset.key); },
    ppPlus: function () { const p = this.document.system.est.pp; return this.document.update({ "system.est.pp.value": Math.min(p.max, p.value + 1) }); },
    ppMinus: function () { const p = this.document.system.est.pp; return this.document.update({ "system.est.pp.value": Math.max(0, p.value - 1) }); }
  } };
  static PARTS = (() => { const p = { ...MarcaActorSheet.PARTS }, out = {}; for (const [k, v] of Object.entries(p)) { out[k] = v; if (k === "stats") out.skills = { template: T("skills"), scrollable: [""] }; } return out; })();
  _getTabs() { const t = super._getTabs(); if (t.spells) t.spells.label = "MARCA.Tabs.powers"; return t; }
}

/* ---- Hoja de monstruo ---- */
export class MarcaNpcSheet extends HandlebarsApplicationMixin(ActorSheetV2) {
  /** Lo que el esquema rechazaría se ajusta o se queda como estaba: un solo valor malo no puede dejar la hoja sin guardar. */
  _processFormData(ev, form, fd) { return delFormulario(this, super._processFormData(ev, form, fd)); }
  static DEFAULT_OPTIONS = {
    classes: ["marca", "sheet", "actor", "npc"], position: { width: 640, height: 780 }, window: { resizable: true }, form: { submitOnChange: true },
    actions: {
      rollAbility: function (e, t) { return M.rollAbility(this.document, t.dataset.key); },
      rollSave: function (e, t) { return M.rollSave(this.document, t.dataset.key); },
      rollAttack: function (e, t) { return M.rollAttack(this.document, itemOf(this, t), { ask: e.shiftKey }); },
      rollDamage: function (e, t) { return M.rollDamage(this.document, itemOf(this, t)); },
      rollInitiative: function () { return rollInitiative(this.document); },
      toggleStatus: function (e, t) { return this.document.toggleStatusEffect(t.dataset.status); },
      rollLoyalty: function () { return M.morale(this.document.system.loyalty, this.document); },
      rollMorale: function () { return M.morale(this.document.system.morale || null, this.document); },
      rollHP: async function () {
        const s = this.document.system, h = s.hd;
        const r = await new Roll(`${h.count}d${h.faces}${h.bonus ? (h.bonus > 0 ? "+" : "") + h.bonus : ""}`).evaluate();
        const v = Math.max(1, r.total);
        await this.document.update({ "system.hp.value": v, "system.hp.max": v });
        return card({ actor: this.document, title: L("MARCA.HP"), subtitle: s.hdText, icon: ICONS.hp, roll: r });
      },
      itemEdit: function (e, t) { return itemOf(this, t).sheet.render({ force: true }); },
      itemChat: function (e, t) { return M.chatFeature(this.document, itemOf(this, t)); },
      itemDelete: async function (e, t) {
        const i = itemOf(this, t);
        if (await foundry.applications.api.DialogV2.confirm({ window: { title: L("MARCA.Delete") }, content: `<p>${i.name}</p>` })) return i.delete();
      }
    }
  };
  static PARTS = { body: { template: T("npc"), scrollable: [""] } };
  async render(options = {}, _options = {}) { if (foreign(this.document)) return this; return super.render(options, _options); }
  async _prepareContext(options) {
    const ctx = await super._prepareContext(options), actor = this.document, sys = actor.system, isD20 = CONFIG.MARCA.variant.like === "d20";
    const rows = t => actor.items.filter(i => i.type === t).sort((a, b) => a.sort - b.sort).map(i => ({ id: i.id, name: i.name, img: i.img, system: i.system }));
    return Object.assign(ctx, { actor, system: sys, editable: this.isEditable, isD20, isOSR: !isD20, theme: CONFIG.MARCA.variant.theme,
      roleChoices: { "": "—", hireling: L("MARCA.Role.hireling"), companion: L("MARCA.Role.companion"), mount: L("MARCA.Role.mount") },
      saves: CONFIG.MARCA.saves.map(k => ({ key: k, label: `MARCA.Saves.${k}`, value: sys.saves[k] })),
      abilities: CONFIG.MARCA.abilities.map(k => ({ key: k, label: `MARCA.Abilities.${k}`, primary: sys.abilities[k].isPrimary })),
      ...stanceList(actor), attacks: rows("weapon"), spells: rows("spell"), features: rows("feature"), initMod: isD20 ? 0 : 0,
      enrichedSpecial: await TE().enrichHTML(sys.special, { relativeTo: actor }), enrichedNotes: await TE().enrichHTML(sys.notes, { relativeTo: actor }) });
  }
  _onRender(context, options) {
    super._onRender?.(context, options);
    ajustarNombre(this.element);
    const DD = foundry.applications.ux.DragDrop.implementation;
    if (!this._marcaDD) this._marcaDD = new DD({ dragSelector: "[data-item-id]", dropSelector: null,
      permissions: { dragstart: () => this.isEditable, drop: () => this.isEditable },
      callbacks: { dragstart: ev => { const i = itemOf(this, ev.currentTarget); if (i) ev.dataTransfer.setData("text/plain", JSON.stringify(i.toDragData())); },
        drop: async ev => {
          if (ev._marcaHandled) return; ev._marcaHandled = true;
          const data = TE().getDragEventData(ev); if (data?.type !== "Item") return;
          const item = await Item.implementation.fromDropData(data);
          if (!item || item.parent === this.document) return;
          const rs = item.system.ruleset;
          if (rs && rs !== CONFIG.MARCA.variantKey) return ui.notifications.warn(L("MARCA.WrongRuleset"));
          if (["class", "species"].includes(item.type)) return;
          return this.document.createEmbeddedDocuments("Item", [item.toObject()]);
        } } });
    this._marcaDD.bind(this.element);
  }
}
