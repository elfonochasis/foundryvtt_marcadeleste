/**
 * Visibilidad de los mensajes en Foundry 13 y 14.
 * La 14 cambia los «roll modes» (publicroll, gmroll…) por modos de mensaje (public, gm…):
 * ajuste core.messageMode y ChatMessage.applyMode. Cada diferencia va marcada con «v13:».
 */
const A_V13 = { public: "publicroll", gm: "gmroll", blind: "blindroll", self: "selfroll" };

/**
 * Aplica la visibilidad a los datos de un mensaje, en el sitio.
 * @param {object} datos
 * @param {string|null} modo  public, gm, blind o self; si falta, el elegido en el chat
 */
export function aplicarModo(datos, modo = null) {
  // El modo pisa los destinatarios: un susurro que ya sabe para quién es se queda como está.
  if (!modo && datos.whisper?.length) return datos;
  if (typeof ChatMessage.applyMode === "function") {
    const r = ChatMessage.applyMode(datos, modo ?? game.settings.get("core", "messageMode"));
    if (r && r !== datos) Object.assign(datos, r);
  } else ChatMessage.applyRollMode(datos, A_V13[modo] ?? modo ?? game.settings.get("core", "rollMode")); // v13:
  return datos;
}
