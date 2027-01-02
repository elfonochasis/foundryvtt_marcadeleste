import { MARCA } from "./config.mjs";
import * as D from "./data-models.mjs";
import * as macros from "./macros.mjs";
import { ENGINES } from "./rules.mjs";
import { MarcaActor, MarcaItem } from "./documents.mjs";
import { registerRulesetHooks } from "./ruleset.mjs";
import { registerChatHooks } from "./chat.mjs";
import { AventurasSheet, CronicasSheet, EstelarSheet, MarcaNpcSheet } from "./sheets/actor-sheets.mjs";
import { registerStatuses, registerStatusHooks } from "./status.mjs";
import { MarcaCombat, registerCombatUI } from "./combat.mjs";
import { infravisionRange, tokenSizeFor, RING_COLORS } from "./manual.mjs";
import { registerSocket } from "./damage.mjs";
import { markShift } from "./rules.mjs";
import { openToolkit, advanceTurn, groupRoll, drawAndCreate, light } from "./toolkit.mjs";
import { assignSelected } from "./combat.mjs";
import * as skills from "./skills.mjs";
import * as mastery from "./mastery.mjs";
import * as importer from "./importer.mjs";
import * as sceneImporter from "./scene-importer.mjs";
import { MarcaItemSheet } from "./sheets/item-sheet.mjs";
import { registrarSoporte } from "./soporte.mjs";
import * as session from "./session.mjs";
import { D as Dtxt } from "./i18n.mjs";

registrarSoporte({ id: "marca-del-este", tipo: "system", titulo: Dtxt("marca-del-este.Datos._.LaMarcaDelEste", "La Marca del Este"), repo: "https://github.com/elfonochasis/foundryvtt_marcadeleste", oficial: true });

const ID = "marca-del-este";

Hooks.once("init", () => {
  CONFIG.MARCA = MARCA;
  game.settings.register(ID, "variant", { name: "MARCA.Settings.variant.name", hint: "MARCA.Settings.variant.hint", scope: "world", config: true, type: String,
    default: "aventuras", requiresReload: true, choices: Object.fromEntries(Object.entries(MARCA.variants).filter(([, v]) => !v.hidden).map(([k, v]) => [k, game.i18n.localize(v.label)])) });
  game.settings.register(ID, "sceneDefaultDpi", { name: "MARCA.Settings.sceneDefaultDpi.name", hint: "MARCA.Settings.sceneDefaultDpi.hint", scope: "world", config: true, type: Number, default: 100, range: { min: 20, max: 400, step: 5 } });
  game.settings.register(ID, "sceneImportPrefs", { scope: "client", config: false, type: Object, default: {} });
  game.settings.register(ID, "variantChosen", { scope: "world", config: false, type: Boolean, default: false });
  game.settings.register(ID, "fixedND", { name: "MARCA.Settings.fixedND.name", hint: "MARCA.Settings.fixedND.hint", scope: "world", config: true, type: Boolean, default: false });

  game.settings.register(ID, "autoMorale", { name: "MARCA.Settings.autoMorale.name", hint: "MARCA.Settings.autoMorale.hint", scope: "world", config: true, type: Boolean, default: false });
  game.settings.register(ID, "acMode", { name: "MARCA.Settings.acMode.name", hint: "MARCA.Settings.acMode.hint", scope: "world", config: true, type: String, default: "desc", requiresReload: true,
    choices: { desc: game.i18n.localize("MARCA.Settings.acMode.desc"), asc: game.i18n.localize("MARCA.Settings.acMode.asc") } });
  game.settings.register(ID, "attackFlow", { name: "MARCA.Settings.attackFlow.name", hint: "MARCA.Settings.attackFlow.hint", scope: "world", config: true, type: String, default: "attackOnly",
    choices: { attackOnly: game.i18n.localize("MARCA.Settings.attackFlow.attackOnly"), onHit: game.i18n.localize("MARCA.Settings.attackFlow.onHit"), always: game.i18n.localize("MARCA.Settings.attackFlow.always") } });
  game.settings.register(ID, "critRule", { name: "MARCA.Settings.critRule.name", hint: "MARCA.Settings.critRule.hint", scope: "world", config: true, type: Boolean, default: true });

  game.settings.register(ID, "sessionLog", { scope: "world", config: false, type: Object, default: {} });
  game.settings.register(ID, "exploration", { scope: "world", config: false, type: Object, default: {} });
  const flag = (k, def = true) => game.settings.register(ID, k, { name: `MARCA.Settings.${k}.name`, hint: `MARCA.Settings.${k}.hint`, scope: "world", config: true, type: Boolean, default: def });
  game.settings.register(ID, "initMode", { name: "MARCA.Settings.initMode.name", hint: "MARCA.Settings.initMode.hint", scope: "world", config: true, type: String,
    default: MARCA.variants[game.settings.get(ID, "variant")]?.like === "osr" && MARCA.variants[game.settings.get(ID, "variant")]?.engine !== "estelar" ? "side" : "individual",
    choices: { individual: game.i18n.localize("MARCA.Settings.initMode.individual"), side: game.i18n.localize("MARCA.Settings.initMode.side") } });
  flag("autoFeatures"); flag("limitedUses"); flag("restHeal"); flag("chatButtons"); flag("spellTables"); flag("slotLimit"); flag("levelUpNotice"); flag("showChangelog");
  flag("extSkills", false); flag("weaponMastery", false); flag("xpRules", false); flag("sanity", false); flag("powerPoints"); flag("monsterHP"); flag("autoDamage"); flag("numberTokens"); flag("tokenDefaults"); flag("nightVision");
  game.settings.register(ID, "supplements", { name: "MARCA.Settings.supplements.name", hint: "MARCA.Settings.supplements.hint", scope: "world", config: true, type: Boolean, default: false,
    onChange: () => { try { ui.compendium?.render(); } catch { /* sin barra lateral */ } } });
  game.settings.register(ID, "wanderingEvery", { name: "MARCA.Settings.wanderingEvery.name", hint: "MARCA.Settings.wanderingEvery.hint", scope: "world", config: true, type: Number, default: 0 });
  game.settings.register(ID, "lastVersion", { scope: "world", config: false, type: String, default: "" });
  const key = game.settings.get(ID, "variant");
  MARCA.variantKey = key; MARCA.variant = MARCA.variants[key]; if (MARCA.variant.saves) MARCA.saves = MARCA.variant.saves; MARCA.engine = ENGINES[MARCA.variant.engine];

  CONFIG.Actor.documentClass = MarcaActor; CONFIG.Item.documentClass = MarcaItem;
  const track = { bar: ["hp"], value: ["details.level", "attackBonus", "movement", "thac0"] };
  CONFIG.Actor.trackableAttributes = { character: track, npc: { bar: ["hp"], value: ["hp", "ac.value", "movement", "morale"] } };
  CONFIG.Actor.dataModels = { character: D.CharacterData, npc: D.NpcData };
  CONFIG.Item.dataModels = { weapon: D.WeaponData, armor: D.ArmorData, equipment: D.EquipmentData, consumable: D.ConsumableData,
    spell: D.SpellData, feature: D.FeatureData, class: D.ClassData, species: D.SpeciesData };
  CONFIG.Combat.documentClass = MarcaCombat;
  CONFIG.Combat.initiative = { formula: MARCA.variant.initiative, decimals: 2 };
  game.marca = { ...macros, importAventurero: importer.importar, importAventureroDialog: importer.importarDialogo, importScenes: sceneImporter.importarEscenasDialogo, createScene: sceneImporter.crearEscena, parseSceneFile: sceneImporter.parsearArchivo, addMastery: mastery.addMasteryDialog, removeMastery: mastery.removeMastery, rollExtSkill: skills.rollExtSkill, addExtSkill: skills.addExtSkill, removeExtSkill: skills.removeExtSkill, toolkit: openToolkit, sessionSummary: session.postSummary, sessionJournal: session.summaryToJournal, newSession: session.resetSession, advanceTurn, groupRoll, drawAndCreate, light, assignSelected };
  game.marca.help = macros.help;
  registerStatuses();

  for (const [n, fn] of Object.entries({ or: (...a) => a.slice(0, -1).some(Boolean), and: (...a) => a.slice(0, -1).every(Boolean), eq: (a, b) => a === b }))
    if (!Handlebars.helpers[n]) Handlebars.registerHelper(n, fn);
  Handlebars.registerHelper("mconcat", (...a) => a.slice(0, -1).join(""));

  const sheets = { aventuras: AventurasSheet, cronicas: CronicasSheet, estelar: EstelarSheet };
  const { DocumentSheetConfig } = foundry.applications.apps;
  if (game.release.generation < 14) { const { ActorSheet, ItemSheet } = foundry.appv1.sheets; DocumentSheetConfig.unregisterSheet(Actor, "core", ActorSheet); DocumentSheetConfig.unregisterSheet(Item, "core", ItemSheet); } // v13: solo ella registra hojas propias del núcleo
  DocumentSheetConfig.registerSheet(Actor, ID, sheets[key], { types: ["character"], makeDefault: true, label: MARCA.variant.label });
  DocumentSheetConfig.registerSheet(Actor, ID, MarcaNpcSheet, { types: ["npc"], makeDefault: true, label: "MARCA.NpcSheet" });
  DocumentSheetConfig.registerSheet(Item, ID, MarcaItemSheet, { makeDefault: true, label: "MARCA.ItemSheet" });
});

/* Primera vez en un mundo: el Narrador elige a qué juego se dedica (solo los desarrollados) */
async function askVariant() {
  const L = k => game.i18n.localize(k), keys = Object.entries(MARCA.variants).filter(([, v]) => !v.hidden).map(([k]) => k);
  const cur = keys.includes(game.settings.get(ID, "variant")) ? game.settings.get(ID, "variant") : keys[0];
  const content = `<p>${L("MARCA.ChooseGameText")}</p><div class="form-group"><label>${L("MARCA.Settings.variant.name")}</label><select name="v">${keys.map(k => `<option value="${k}" ${k === cur ? "selected" : ""}>${L(MARCA.variants[k].label)}</option>`).join("")}</select></div><p class="hint">${L("MARCA.ChooseGameHint")}</p>`;
  const v = await foundry.applications.api.DialogV2.prompt({ window: { title: L("MARCA.ChooseGameTitle"), icon: "fa-solid fa-dice-d20" }, content, rejectClose: false, modal: true,
    ok: { label: L("MARCA.Accept"), callback: (e, b) => b.form.elements.v.value } });
  const chosen = v || cur;
  await game.settings.set(ID, "variantChosen", true);
  if (chosen !== game.settings.get(ID, "variant")) {
    await game.settings.set(ID, "variant", chosen);
    foundry.utils.debouncedReload ? foundry.utils.debouncedReload() : window.location.reload();
  }
}

Hooks.once("ready", async () => {
  document.body.classList.add(`marca-${CONFIG.MARCA.variant.theme}`);
  if (game.user.isGM && !game.settings.get(ID, "variantChosen")) askVariant();
  // Diagnóstico: comprueba que la carpeta de iconos está instalada y se sirve
  const url = foundry.utils.getRoute(CONFIG.MARCA.defaultImg.weapon);
  try {
    const r = await fetch(url, { method: "HEAD" });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
  } catch (e) {
    console.error(`La Marca del Este | No se encuentra ${url} (${e.message}). Reinstala el sistema completo: falta la carpeta "icons".`);
    ui.notifications.error(game.i18n.format("MARCA.IconsMissing", { url }), { permanent: true });
  }
});

Hooks.on("preDeleteItem", item => {   // al borrar un contenedor su contenido queda suelto
  const a = item.parent; if (!a || !item.system?.isContainer) return;
  const ups = a.items.filter(i => i.system.container === item.id).map(i => ({ _id: i.id, "system.container": "" }));
  if (ups.length) a.updateEmbeddedDocuments("Item", ups);
});
Hooks.on("deleteItem", (item, opts, userId) => {   // al quitar una clase o especie, se quitan los rasgos que concedió
  if (userId === game.user.id && item.parent && ["class", "species"].includes(item.type)) macros.removeGranted(item.parent, item.id);
});
Hooks.on("hotbarDrop", (bar, data, slot) => {
  if (data.type !== "Item") return;
  (async () => {
    const item = await fromUuid(data.uuid); if (!item) return;
    const macro = await Macro.create({ name: item.name, type: "script", img: item.img, command: `game.marca.useItem("${data.uuid}");` });
    game.user.assignHotbarMacro(macro, slot);
  })();
  return false;
});
Hooks.on("preUpdateActor", (actor, changes) => {   // aviso al alcanzar los PX del siguiente nivel; ajuste de PG al cambiar el bonificador de CON
  const dhp = macros.conHpChange(actor, changes);
  if (dhp) ui.notifications.info(game.i18n.format("MARCA.ConHpAdjust", { name: actor.name, n: (dhp > 0 ? "+" : "") + dhp }));
  if (actor.type !== "character" || foundry.utils.getProperty(changes, "system.details.xp.value") === undefined) return;
  actor._marcaCanLevel = !!actor.system.canLevel;
});
Hooks.on("updateActor", (actor, changes, opts, userId) => {
  if (userId !== game.user.id || actor.type !== "character" || foundry.utils.getProperty(changes, "system.details.xp.value") === undefined) return;
  if (game.settings.get(ID, "levelUpNotice") && !actor._marcaCanLevel && actor.system.canLevel) ui.notifications.info(game.i18n.format("MARCA.CanLevelUpName", { name: actor.name }));
});
Hooks.on("deleteCombat", combat => {   // fin de combate: los rasgos "por encuentro" se recuperan
  if (game.user !== game.users.activeGM) return;   // con dos directores, solo uno
  for (const c of combat.combatants) if (c.actor) macros.resetEncounterUses(c.actor);
});
Hooks.on("renderActorDirectory", (app, html) => {   // botón de herramientas del Director
  if (!game.user.isGM) return;
  const root = html instanceof HTMLElement ? html : html[0];
  if (root.querySelector(".marca-tk-btn")) return;
  const b = document.createElement("button"); b.type = "button"; b.className = "marca-tk-btn";
  b.innerHTML = `<i class="fa-solid fa-toolbox"></i> ${game.i18n.localize("MARCA.Tk.Title")}`;
  b.addEventListener("click", () => openToolkit());
  (root.querySelector(".header-actions") ?? root.querySelector("header") ?? root).append(b);
});
Hooks.on("renderActorDirectory", (app, html) => {   // importar personajes del generador (JSON)
  if (!game.user.can("ACTOR_CREATE") || CONFIG.MARCA.variant.engine === "estelar") return;
  const root = html instanceof HTMLElement ? html : html[0];
  if (root.querySelector(".marca-import-btn")) return;
  const b = document.createElement("button"); b.type = "button"; b.className = "marca-import-btn";
  b.innerHTML = `<i class="fa-solid fa-file-import"></i> ${game.i18n.localize("MARCA.Import.Button")}`;
  b.addEventListener("click", () => importer.importarDialogo());
  (root.querySelector(".header-actions") ?? root.querySelector("header") ?? root).append(b);
});
Hooks.on("renderSceneDirectory", (app, html) => {   // importar escenas desde imágenes
  if (!game.user.isGM) return;
  const root = html instanceof HTMLElement ? html : html[0];
  if (root.querySelector(".marca-scene-btn")) return;
  const b = document.createElement("button"); b.type = "button"; b.className = "marca-scene-btn";
  b.innerHTML = `<i class="fa-solid fa-map"></i> ${game.i18n.localize("MARCA.Scene.Button")}`;
  b.addEventListener("click", () => sceneImporter.importarEscenasDialogo());
  (root.querySelector(".header-actions") ?? root.querySelector("header") ?? root).append(b);
});
/* Monstruos: PG aleatorios y numeración de duplicados al colocar tokens sin vincular */
Hooks.on("preCreateActor", actor => {
  if (!game.settings.get(ID, "tokenDefaults")) return;   // ficha de token por defecto: barra de PG, disposición y visión nocturna
  const npc = actor.type === "npc";
  actor.updateSource({ prototypeToken: { bar1: { attribute: "hp" }, displayBars: npc ? 40 : 50, displayName: npc ? 30 : 50, actorLink: !npc, disposition: npc ? -1 : 1, sight: { enabled: !npc } } });
});
Hooks.on("preCreateToken", (token) => {
  if (!game.user.isGM) return;
  if (game.settings.get(ID, "tokenDefaults") && token.actor) {
    const a = token.actor, role = a.type === "npc" && a.system.role ? a.system.role : a.type;
    if (a.type === "npc" && a.system.role && token.disposition < 0) token.updateSource({ disposition: 1 });   // ayudantes, compañeros y monturas son amistosos
    // Tamaño según la criatura (solo si el token está sin personalizar)
    const sz = tokenSizeFor(a.type === "npc" ? a.system.size : a.system.speciesItem?.system.size);
    if (token.width === 1 && token.height === 1 && (sz.dim > 1 || sz.scale !== 1)) token.updateSource({ width: sz.dim, height: sz.dim, "texture.scaleX": sz.scale, "texture.scaleY": sz.scale });
    // Anillo distintivo para los tokens sin imagen propia (usan el icono por defecto)
    const src = token.texture?.src ?? "";
    if (!src || src.startsWith("icons/svg/") || src.includes("/marca-del-este/icons/"))
      token.updateSource({ ring: { enabled: true, colors: { ring: RING_COLORS[role] ?? RING_COLORS.npc, background: "#1a1a1a" } } });
  }
  const range = game.settings.get(ID, "nightVision") ? infravisionRange(token.actor?.items ?? [], CONFIG.MARCA.variant.like) : 0;
  if (range) token.updateSource({ sight: { enabled: true, visionMode: "darkvision", range } });
  const actor = token.actor; if (!actor || actor.type !== "npc" || token.actorLink) return;
  const base = actor.name, same = (token.parent?.tokens ?? []).filter(t => t.actorId === token.actorId);
  if (game.settings.get(ID, "numberTokens")) token.updateSource({ name: `${base} ${same.length + 1}` });
  if (game.settings.get(ID, "monsterHP")) {
    const hd = actor.system.hd; if (!hd?.count) return;
    let hp = hd.bonus; for (let i = 0; i < hd.count; i++) hp += 1 + Math.floor(Math.random() * hd.faces);
    hp = Math.max(1, hp);
    token.updateSource({ delta: { system: { hp: { value: hp, max: hp } } } });
  }
});
registerCombatUI();
registerRulesetHooks();
registerChatHooks();
session.registerSessionHooks();
registerStatusHooks();

/* Migraciones y registro de cambios al actualizar el sistema */
Hooks.once("ready", async () => {
  registerSocket();
  document.addEventListener("click", ev => { if (ev.shiftKey) markShift(); }, true);
  if (!game.user.isGM) return;
  const cur = game.system.version, last = game.settings.get(ID, "lastVersion");
  if (last === cur) return;
  if (last) {   // personajes anteriores: conceder rasgos que falten y calcular usos limitados
    for (const a of game.actors.filter(a => a.type === "character")) { try { await macros.syncFeatures(a, { announce: false }); } catch (e) { console.warn(ID, "migración", a.name, e); } }
    if (game.settings.get(ID, "showChangelog")) await ChatMessage.create({ whisper: [game.user.id], content: `<div class="marca-card"><h4>${game.i18n.format("MARCA.Updated", { version: cur })}</h4><div class="body">${game.i18n.localize("MARCA.Changelog")}</div></div>` });
  }
  await game.settings.set(ID, "lastVersion", cur);
});
