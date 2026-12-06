/** Aislamiento entre juegos: oculta compendios/documentos de otros juegos y bloquea mezclas. */
const L = k => game.i18n.localize(k);
const cur = () => CONFIG.MARCA.variantKey;
const PACK_RE = /^(aventuras|cronicas|clasicos|estelar)-/;
const rootOf = html => (html instanceof HTMLElement ? html : html?.[0]);

function hideForeign(html, collection) {
  const root = rootOf(html); if (!root) return;
  root.querySelectorAll("li[data-entry-id]").forEach(li => {
    const rs = collection.get(li.dataset.entryId)?.system?.ruleset;
    if (rs && rs !== cur()) li.style.display = "none";
  });
}
export function registerRulesetHooks() {
  Hooks.on("renderItemDirectory", (app, html) => hideForeign(html, game.items));
  Hooks.on("renderActorDirectory", (app, html) => hideForeign(html, game.actors));
  Hooks.on("renderCompendiumDirectory", (app, html) => {
    const root = rootOf(html); if (!root) return;
    root.querySelectorAll("li[data-pack]").forEach(li => {
      const [pkg, name] = li.dataset.pack.split(/\.(.+)/);
      if (pkg === "marca-del-este" && PACK_RE.test(name) && !name.startsWith(`${cur()}-`)) li.style.display = "none";
      if (pkg === "marca-del-este" && name.includes("-suplemento-") && !game.settings.get("marca-del-este", "supplements")) li.style.display = "none";   // los suplementos son reglas opcionales
    });
  });
  Hooks.on("preCreateActor", (actor, data) => {
    if (!data.system?.ruleset) actor.updateSource({ "system.ruleset": cur() });
    const img = actorIcon(actor.type, data.system?.role);   // icono por defecto distinto para héroes, monstruos, ayudantes…
    if (img && (!data.img || data.img === "icons/svg/mystery-man.svg")) actor.updateSource({ img, "prototypeToken.texture.src": img });
  });
  Hooks.on("preUpdateActor", (actor, changes) => {   // al cambiar la función (ayudante, compañero, montura) cambia el icono si aún es uno por defecto
    const role = foundry.utils.getProperty(changes, "system.role");
    if (role === undefined || actor.type !== "npc" || changes.img) return;
    const ours = Object.values(CONFIG.MARCA.actorImg);
    if (actor.img !== "icons/svg/mystery-man.svg" && !ours.includes(actor.img)) return;
    const img = actorIcon("npc", role);
    changes.img = img; foreign_set(changes, "prototypeToken.texture.src", img);
  });
  Hooks.on("preCreateItem", item => {
    const rs = item.system?.ruleset;
    if (item.parent) { if (rs && rs !== cur()) { ui.notifications.warn(L("MARCA.WrongRuleset")); return false; } return; }
    if (!rs) item.updateSource({ "system.ruleset": cur() });
    // Icono por defecto según el tipo (game-icons.net)
    const def = CONFIG.MARCA.defaultImg?.[item.type] ?? (item.type === "spell" && CONFIG.MARCA.defaultImg?.spell);
    if (def && (!item.img || item.img === "icons/svg/item-bag.svg")) item.updateSource({ img: item.type === "spell" && item.system.type === "divine" ? CONFIG.MARCA.defaultImg.spellDivine : def });
  });
}
const actorIcon = (type, role) => CONFIG.MARCA.actorImg?.[type === "npc" && role ? role : type];
const foreign_set = (obj, path, v) => foundry.utils.setProperty(obj, path, v);
export function foreign(doc) {
  const rs = doc.system?.ruleset;
  if (rs && rs !== cur()) {
    ui.notifications.warn(game.i18n.format("MARCA.ForeignDoc", { name: doc.name, ruleset: L(CONFIG.MARCA.variants[rs]?.label ?? rs), current: L(CONFIG.MARCA.variant.label) }));
    return true;
  }
  return false;
}
