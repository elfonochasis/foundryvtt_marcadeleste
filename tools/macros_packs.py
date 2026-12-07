"""Compendios de macros: aventuras-macros, cronicas-macros, estelar-macros.

Cada macro es un script de Foundry que usa la API del sistema (game.marca). Actúan sobre los tokens seleccionados
o, si no hay ninguno, sobre el personaje del jugador. Se arrastran a la barra de macros desde el compendio.
"""

PRE = """const actores = () => { const s = (canvas.tokens?.controlled ?? []).map(t => t.actor).filter(Boolean); return s.length ? s : (game.user.character ? [game.user.character] : []); };
const una = () => { const a = actores()[0]; if (!a) ui.notifications.warn("Selecciona un token o asigna un personaje a tu usuario."); return a; };
const pedir = (titulo, contenido, leer) => foundry.applications.api.DialogV2.prompt({ window: { title: titulo }, rejectClose: false, content: contenido, ok: { label: "Aceptar", callback: (e, b) => leer(b.form.elements) } });
"""

# (carpeta, nombre, icono, descripción, solo_director, juegos, script)
ALL = ("aventuras", "cronicas", "estelar")
M = []
def mac(carpeta, nombre, img, desc, script, gm=False, juegos=ALL): M.append((carpeta, nombre, img, desc, script, gm, juegos))

# ---------- Tiradas ----------
mac("Tiradas", "Prueba de característica", "icons/svg/d20.svg", "Elige una característica y tira la prueba con cada personaje seleccionado.", PRE + """const claves = CONFIG.MARCA.abilities;
const r = await pedir("Prueba de característica", `<div class="form-group"><label>Característica</label><select name="k">${claves.map(k => `<option value="${k}">${game.i18n.localize("MARCA.Abilities." + k)}</option>`).join("")}</select></div>`, f => f.k.value);
if (r) for (const a of actores()) await game.marca.rollAbility(a, r);""")
mac("Tiradas", "Tirada de salvación", "icons/svg/shield.svg", "Elige una categoría de salvación y tira con cada personaje seleccionado.", PRE + """const claves = CONFIG.MARCA.saves;
const r = await pedir("Tirada de salvación", `<div class="form-group"><label>Salvación</label><select name="k">${claves.map(k => `<option value="${k}">${game.i18n.localize("MARCA.Saves." + k)}</option>`).join("")}</select></div>`, f => f.k.value);
if (r) for (const a of actores()) await game.marca.rollSave(a, r);""", juegos=("aventuras", "estelar"))
mac("Tiradas", "Tirada de grupo", "icons/svg/dice-target.svg", "Todos los seleccionados (o el grupo de jugadores) tiran a la vez una salvación o prueba; resumen en el chat.", """const osr = CONFIG.MARCA.variant.like === "osr", lista = osr ? CONFIG.MARCA.saves : CONFIG.MARCA.abilities, kind = osr ? "save" : "check";
const r = await foundry.applications.api.DialogV2.prompt({ window: { title: "Tirada de grupo" }, rejectClose: false, content: `<div class="form-group"><label>Tirada</label><select name="k">${lista.map(k => `<option value="${k}">${game.i18n.localize((osr ? "MARCA.Saves." : "MARCA.Abilities.") + k)}</option>`).join("")}</select></div><div class="form-group"><label>Secreta</label><input type="checkbox" name="s"></div>`,
  ok: { label: "Tirar", callback: (e, b) => ({ k: b.form.elements.k.value, s: b.form.elements.s.checked }) } });
if (!r) return;
const sel = (canvas.tokens?.controlled ?? []).map(t => t.actor).filter(Boolean);
const grupo = sel.length ? sel : game.actors.filter(a => a.type === "character" && a.hasPlayerOwner);
await game.marca.groupRoll(grupo, kind, r.k, { secret: r.s });""", gm=True, juegos=("aventuras", "cronicas", "estelar"))
mac("Tiradas", "Tirada de salvación", "icons/svg/shield.svg", "Elige una prueba de característica o la salvación y tira con cada personaje seleccionado.", PRE + """const claves = CONFIG.MARCA.abilities;
const r = await pedir("Salvación (característica)", `<div class="form-group"><label>Característica</label><select name="k">${claves.map(k => `<option value="${k}">${game.i18n.localize("MARCA.Abilities." + k)}</option>`).join("")}</select></div>`, f => f.k.value);
if (r) for (const a of actores()) await game.marca.rollSave(a, r);""", juegos=("cronicas",))
mac("Tiradas", "Tirada de habilidad", "icons/svg/d6.svg", "Tira una habilidad de La Marca Estelar (1d6 igual o menor que su nivel).", PRE + """const a = una(); if (!a) return;
const hab = a.system.skillList ?? [];
if (!hab.length) return ui.notifications.warn("Este personaje no tiene habilidades.");
const r = await pedir("Tirada de habilidad", `<div class="form-group"><label>Habilidad</label><select name="k">${hab.map(s => `<option value="${s.key}">${s.label} (${s.level})</option>`).join("")}</select></div>`, f => f.k.value);
if (r) await CONFIG.MARCA.engine.rollSkill(a, r);""", juegos=("estelar",))
mac("Tiradas", "Iniciativa de los seleccionados", "icons/svg/combat.svg", "Añade los tokens seleccionados al combate (lo crea si no existe) y tira la iniciativa de todos.", """const toks = canvas.tokens?.controlled ?? [];
if (!toks.length) return ui.notifications.warn("Selecciona al menos un token.");
const c = game.combat ?? await Combat.create({ scene: canvas.scene.id, active: true });
const hay = new Set(c.combatants.map(x => x.tokenId));
const nuevos = toks.filter(t => !hay.has(t.id)).map(t => ({ tokenId: t.id, sceneId: canvas.scene.id, actorId: t.actor?.id, hidden: t.document.hidden }));
if (nuevos.length) await c.createEmbeddedDocuments("Combatant", nuevos);
await c.rollAll();""", gm=True)
mac("Tiradas", "Reacción de encuentro", "icons/svg/aura.svg", "Tirada de reacción de las criaturas que se encuentran (2d6).", "await game.marca.reaction();", gm=True)
mac("Tiradas", "Moral", "icons/svg/terror.svg", "Chequeo de moral de monstruos (2d6 contra la Moral).", "await game.marca.morale();", gm=True, juegos=("aventuras", "estelar"))
mac("Tiradas", "Distancia inicial", "icons/svg/target.svg", "Distancia a la que se ven los dos bandos (2d6 × 3 m).", "await game.marca.distance();", gm=True)
mac("Tiradas", "Sorpresa", "icons/svg/daze.svg", "Tirada de sorpresa de los dos bandos.", "await game.marca.surprise();", gm=True)

# ---------- Combate ----------
mac("Combate", "Atacar con un arma", "icons/svg/sword.svg", "Elige un arma del personaje y tira el ataque (con la que lleve equipada si solo hay una).", PRE + """const a = una(); if (!a) return;
const armas = a.items.filter(i => i.type === "weapon");
if (!armas.length) return ui.notifications.warn(`${a.name} no tiene armas.`);
let arma = armas.length === 1 ? armas[0] : armas.find(w => w.system.equipped && armas.filter(x => x.system.equipped).length === 1);
if (!arma) { const id = await pedir("Atacar con…", `<div class="form-group"><label>Arma</label><select name="k">${armas.map(w => `<option value="${w.id}" ${w.system.equipped ? "selected" : ""}>${w.name}</option>`).join("")}</select></div>`, f => f.k.value); if (!id) return; arma = a.items.get(id); }
await game.marca.rollAttack(a, arma);""")
mac("Combate", "Daño con un arma", "icons/svg/blood.svg", "Elige un arma del personaje y tira el daño.", PRE + """const a = una(); if (!a) return;
const armas = a.items.filter(i => i.type === "weapon");
if (!armas.length) return ui.notifications.warn(`${a.name} no tiene armas.`);
let arma = armas.length === 1 ? armas[0] : null;
if (!arma) { const id = await pedir("Daño con…", `<div class="form-group"><label>Arma</label><select name="k">${armas.map(w => `<option value="${w.id}" ${w.system.equipped ? "selected" : ""}>${w.name}</option>`).join("")}</select></div>`, f => f.k.value); if (!id) return; arma = a.items.get(id); }
await game.marca.rollDamage(a, arma);""")
mac("Combate", "Lanzar un conjuro", "icons/svg/explosion.svg", "Elige un conjuro (o poder) de la hoja y lánzalo.", PRE + """const a = una(); if (!a) return;
const cs = a.items.filter(i => i.type === "spell").sort((x, y) => x.system.level - y.system.level || x.name.localeCompare(y.name, "es"));
if (!cs.length) return ui.notifications.warn(`${a.name} no tiene conjuros.`);
const id = await pedir("Lanzar", `<div class="form-group"><label>Conjuro</label><select name="k">${cs.map(s => `<option value="${s.id}">${s.system.level ? "Nv " + s.system.level + " · " : ""}${s.name}${s.system.level ? ` (${Math.max(0, s.system.prepared - s.system.used)}/${s.system.prepared})` : ""}</option>`).join("")}</select></div>`, f => f.k.value);
if (id) await game.marca.castSpell(a, a.items.get(id));""")
mac("Combate", "Daño o curación rápida", "icons/svg/heal.svg", "Aplica daño, mitad de daño, daño no letal o curación a los tokens seleccionados.", """const toks = (canvas.tokens?.controlled ?? []).filter(t => t.actor);
if (!toks.length) return ui.notifications.warn("Selecciona al menos un token.");
const r = await foundry.applications.api.DialogV2.prompt({ window: { title: "Daño o curación" }, rejectClose: false, content: `<div class="form-group"><label>Cantidad</label><input type="number" name="n" value="1" min="0" autofocus></div><div class="form-group"><label>Efecto</label><select name="k"><option value="damage">Daño</option><option value="half">Mitad de daño</option><option value="nonlethal">Daño no letal</option><option value="heal">Curación</option></select></div>`,
  ok: { label: "Aplicar", callback: (e, b) => ({ n: Number(b.form.elements.n.value), k: b.form.elements.k.value }) } });
if (!r || !(r.n > 0)) return;
for (const t of toks) {
  if (r.k === "heal") await t.actor.applyHealing(r.n);
  else if (r.k === "half") await t.actor.applyDamage(Math.floor(r.n / 2));
  else await t.actor.applyDamage(r.n, r.k === "nonlethal" ? { nonlethal: true } : {});
}""", gm=True)
mac("Combate", "Aplicar condición", "icons/svg/paralysis.svg", "Pone o quita una condición (paralizado, cegado, derribado…) a los tokens seleccionados.", """const toks = (canvas.tokens?.controlled ?? []).filter(t => t.actor);
if (!toks.length) return ui.notifications.warn("Selecciona al menos un token.");
const lista = (Array.isArray(CONFIG.statusEffects) ? CONFIG.statusEffects : Object.values(CONFIG.statusEffects)).filter(s => s.id?.length);
const id = await foundry.applications.api.DialogV2.prompt({ window: { title: "Condición" }, rejectClose: false, content: `<div class="form-group"><label>Condición</label><select name="k">${lista.map(s => `<option value="${s.id}">${game.i18n.localize(s.name ?? s.label ?? s.id)}</option>`).join("")}</select></div>`, ok: { label: "Alternar", callback: (e, b) => b.form.elements.k.value } });
if (id) for (const t of toks) await t.actor.toggleStatusEffect(id);""")
mac("Combate", "Asignar bando", "icons/svg/mystery-man.svg", "Marca los combatientes seleccionados como jugadores, enemigos u otros (la iniciativa se agrupa por bando).", """const r = await foundry.applications.api.DialogV2.prompt({ window: { title: "Bando" }, rejectClose: false, content: `<div class="form-group"><label>Bando</label><select name="k">${["pc", "foe", "other"].map(k => `<option value="${k}">${game.i18n.localize("MARCA.Side." + k)}</option>`).join("")}</select></div>`, ok: { label: "Asignar", callback: (e, b) => b.form.elements.k.value } });
if (r) await game.marca.assignSelected(r);""", gm=True)
mac("Combate", "Desarmar", "icons/svg/net.svg", "Maniobra de desarmar contra el objetivo marcado.", PRE + "const a = una(); if (a) await game.marca.disarm(a);")
mac("Combate", "Presa", "icons/svg/paralysis.svg", "Maniobra de presa contra el objetivo marcado.", PRE + "const a = una(); if (a) await game.marca.grapple(a);")
mac("Combate", "Expulsar muertos vivientes", "icons/svg/skull.svg", "Tirada de expulsar o fascinar muertos vivientes para un clérigo.", PRE + "const a = una(); if (a) await game.marca.turnUndead(a);", juegos=("aventuras", "cronicas"))

# ---------- Personaje ----------
mac("Personaje", "Descansar", "icons/svg/sleep.svg", "Descanso de los personajes seleccionados: recupera conjuros, usos de rasgos y, si lo eliges, PG.", PRE + "for (const a of actores()) await game.marca.rest(a);")
mac("Personaje", "Conceder PX", "icons/svg/upgrade.svg", "Reparte puntos de experiencia entre los personajes seleccionados (o el grupo).", """const sel = (canvas.tokens?.controlled ?? []).map(t => t.actor).filter(Boolean);
const grupo = sel.length ? sel : game.actors.filter(a => a.type === "character" && a.hasPlayerOwner);
if (!grupo.length) return ui.notifications.warn("No hay personajes.");
const r = await foundry.applications.api.DialogV2.prompt({ window: { title: `Conceder PX a ${grupo.length} personaje(s)` }, rejectClose: false, content: `<div class="form-group"><label>PX</label><input type="number" name="n" value="0" min="0" autofocus></div><div class="form-group"><label>Repartir entre todos</label><input type="checkbox" name="d" checked></div>`,
  ok: { label: "Conceder", callback: (e, b) => ({ n: Number(b.form.elements.n.value), d: b.form.elements.d.checked }) } });
if (!r || !(r.n > 0)) return;
const cada = r.d ? Math.floor(r.n / grupo.length) : r.n;
for (const a of grupo) await game.marca.awardXP(a, cada);""", gm=True)
mac("Personaje", "Recompensa de experiencia", "icons/svg/upgrade.svg", "Regla opcional de la Caja Verde: recompensa ideas, interpretación o regreso de la muerte (con el ajuste por característica principal; activa «Experiencia opcional»).", PRE + "const a = una(); if (a) await game.marca.rewardXP(a);", juegos=("aventuras",))
mac("Personaje", "Tirada de cordura", "icons/svg/terror.svg", "Regla opcional de la Caja Verde: tirada de salvación; si falla, pierde 1d6 de Cordura (activa «Cordura» en los ajustes).", PRE + "for (const a of actores()) await game.marca.rollSanity(a);", juegos=("aventuras",))
mac("Director", "Lucha de masas", "icons/svg/combat.svg", "Regla opcional de la Caja Verde: resuelve una batalla entre dos ejércitos (niveles, tácticas, factores y resultado).", "await game.marca.battle();", gm=True, juegos=("aventuras",))
mac("Personaje", "Subir de nivel", "icons/svg/upgrade.svg", "Sube de nivel al personaje seleccionado si tiene PX suficientes.", PRE + "const a = una(); if (a) await game.marca.levelUp(a);")
mac("Personaje", "Pagar", "icons/svg/coins.svg", "Descuenta monedas del personaje (cambia automáticamente entre monedas).", PRE + 'const a = una(); if (a) await game.marca.moneyDialog(a, "pay");')
mac("Personaje", "Cobrar", "icons/svg/chest.svg", "Añade monedas al personaje.", PRE + 'const a = una(); if (a) await game.marca.moneyDialog(a, "receive");')
mac("Personaje", "Nota de diario", "icons/svg/book.svg", "Añade una entrada al diario del personaje, con fecha del mundo y fecha real.", PRE + "const a = una(); if (a) await game.marca.journalDialog(a);")
mac("Personaje", "Recuperar puntos de poder", "icons/svg/regen.svg", "Rellena los puntos de poder de los personajes seleccionados (fin de descanso).", PRE + """for (const a of actores()) { const pp = a.system.est?.pp; if (pp) await a.update({ "system.est.pp.value": pp.max }); }
ui.notifications.info("Puntos de poder recuperados.");""", juegos=("estelar",))

# ---------- Director ----------
mac("Director", "Herramientas del Director", "icons/svg/cowled.svg", "Abre el panel del Director: grupo, reparto de PX y tesoro, turnos de exploración, tiradas de grupo y generadores.", "game.marca.toolkit();", gm=True)
mac("Director", "Descanso del grupo", "icons/svg/sleep.svg", "Todos los personajes de jugadores descansan: recuperan conjuros y usos.", """for (const a of game.actors.filter(a => a.type === "character" && a.hasPlayerOwner)) await game.marca.applyRest(a, {});""", gm=True)
mac("Director", "Resumen del grupo", "icons/svg/mystery-man.svg", "Publica en el chat los PG, la CA y los PX del grupo de jugadores.", """const g = game.actors.filter(a => a.type === "character" && a.hasPlayerOwner);
const fila = a => `<tr><td>${a.name}</td><td>${a.system.hp.value}/${a.system.hp.max}</td><td>${a.system.acShown ?? a.system.ac?.value ?? "—"}</td><td>${a.system.details.xp.value}</td></tr>`;
await ChatMessage.create({ content: `<table><thead><tr><th>Personaje</th><th>PG</th><th>CA</th><th>PX</th></tr></thead><tbody>${g.map(fila).join("")}</tbody></table>`, whisper: [game.user.id] });""", gm=True)
mac("Director", "Turno de exploración", "icons/svg/clockwork.svg", "Avanza un turno de exploración: gasta la luz, recuerda los encuentros errantes y avanza el reloj del mundo.", "await game.marca.advanceTurn(1);", gm=True)
mac("Director", "Encender antorcha", "icons/svg/fire.svg", "El grupo enciende una antorcha: se contarán sus turnos de duración.", 'await game.marca.light("torch");', gm=True)
mac("Director", "Encender linterna", "icons/svg/light.svg", "El grupo enciende una linterna: se contarán sus turnos de duración.", 'await game.marca.light("lantern");', gm=True)
mac("Director", "Avanzar el tiempo", "icons/svg/sun.svg", "Avanza el reloj del mundo (minutos, horas o días) y muestra la fecha.", """const r = await foundry.applications.api.DialogV2.prompt({ window: { title: "Avanzar el tiempo" }, rejectClose: false, content: `<div class="form-group"><label>Cantidad</label><input type="number" name="n" value="1" min="1"><select name="u"><option value="60">minutos</option><option value="3600" selected>horas</option><option value="86400">días</option></select></div>`,
  ok: { label: "Avanzar", callback: (e, b) => ({ n: Number(b.form.elements.n.value), u: Number(b.form.elements.u.value) }) } });
if (!r) return;
await game.time.advance(r.n * r.u);
await ChatMessage.create({ content: `<p><b>Fecha:</b> ${game.marca.worldDate()}</p>` });""", gm=True)
mac("Director", "Tirar en una tabla", "icons/svg/d20.svg", "Elige una tabla aleatoria de los compendios del juego y tira en ella.", """const tablas = [];
for (const p of game.packs.filter(p => p.documentName === "RollTable" && p.metadata.name.startsWith(CONFIG.MARCA.variantKey))) for (const x of await p.getIndex()) tablas.push({ uuid: x.uuid, name: x.name });
tablas.sort((a, b) => a.name.localeCompare(b.name, "es"));
const u = await foundry.applications.api.DialogV2.prompt({ window: { title: "Tirar en una tabla" }, rejectClose: false, content: `<div class="form-group"><label>Tabla</label><select name="k">${tablas.map(t => `<option value="${t.uuid}">${t.name}</option>`).join("")}</select></div>`, ok: { label: "Tirar", callback: (e, b) => b.form.elements.k.value } });
if (u) await (await fromUuid(u)).draw();""", gm=True)
mac("Director", "Tesoro: tirar y crear objetos", "icons/svg/chest.svg", "Tira en una tabla de tesoro y crea los objetos obtenidos en el personaje elegido (o en el mundo).", """const tablas = [];
for (const p of game.packs.filter(p => p.documentName === "RollTable" && p.metadata.name.startsWith(CONFIG.MARCA.variantKey))) for (const x of await p.getIndex()) tablas.push({ uuid: x.uuid, name: x.name });
tablas.sort((a, b) => a.name.localeCompare(b.name, "es"));
const pjs = game.actors.filter(a => a.type === "character");
const r = await foundry.applications.api.DialogV2.prompt({ window: { title: "Tesoro" }, rejectClose: false, content: `<div class="form-group"><label>Tabla</label><select name="t">${tablas.map(t => `<option value="${t.uuid}">${t.name}</option>`).join("")}</select></div><div class="form-group"><label>Para</label><select name="a"><option value="">Mundo (objetos sueltos)</option>${pjs.map(a => `<option value="${a.id}">${a.name}</option>`).join("")}</select></div>`,
  ok: { label: "Tirar", callback: (e, b) => ({ t: b.form.elements.t.value, a: b.form.elements.a.value }) } });
if (r) await game.marca.drawAndCreate(await fromUuid(r.t), r.a ? game.actors.get(r.a) : null);""", gm=True)

# ---------- Ayuda ----------
mac("Ayuda", "Ayuda del sistema", "icons/svg/book.svg", "Muestra en el chat la lista de macros y atajos del sistema.", "game.marca.help();")


def build(g):
    mkid = g["mkid"]
    out = g.setdefault("macros", {})
    stats = lambda: {"systemId": "marca-del-este", "systemVersion": "0.16.0", "coreVersion": "13"}
    for juego in ALL:
        pack = f"{juego}-macros"
        folders = {}
        docs = []
        for carpeta, nombre, img, desc, script, gm, juegos in M:
            if juego not in juegos: continue
            fid = folders.setdefault(carpeta, mkid(f"{pack}:folder:{carpeta}"))
            mid = mkid(f"{pack}:{nombre}")
            cab = f"// {nombre}{' (solo Director)' if gm else ''}\n// {desc}\n"
            if gm: cab += 'if (!game.user.isGM) return ui.notifications.warn("Solo el Director puede usar esta macro.");\n'
            docs.append({"_id": mid, "name": nombre, "type": "script", "author": None, "img": img, "scope": "global", "command": cab + script, "folder": fid, "sort": len(docs) * 100000,
                         "ownership": {"default": 0}, "flags": {}, "_stats": stats(), "_key": f"!macros!{mid}"})
        fl = [{"_id": fid, "name": c, "type": "Macro", "folder": None, "sorting": "a", "sort": i * 100000, "color": None, "flags": {}, "description": "", "_stats": stats(), "_key": f"!folders!{fid}"}
              for i, (c, fid) in enumerate(folders.items())]
        out[pack] = docs + fl
