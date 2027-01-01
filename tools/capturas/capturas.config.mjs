// Qué capturas hace tools/capturas/capturar.mjs para el README (una pasada por juego).
const pj = (leer, juego, { nombre, clase, nivel = 4, xp = 2900, pg = [14, 22], car, objetos = [] }) => {
  const pack = n => leer(`src/packs/${juego}-${n}`);
  const busca = (n, x) => pack(n).find(d => d.name === x) ?? (() => { throw new Error(`${juego}-${n}: no encuentro ${x}`); })();
  return {
    name: nombre, type: "character",
    system: { abilities: Object.fromEntries(Object.entries(car).map(([k, v]) => [k, { value: v }])), hp: { value: pg[0], max: pg[1] }, details: { level: nivel, xp: { value: xp, next: 4000 } } },
    items: [busca("clases", clase), ...objetos.map(([n, x]) => ({ ...busca(n, x), system: { ...busca(n, x).system, equipped: true } }))]
  };
};
// Tarjetas de chat (éxito, crítico y pifia) con la tirada de un ataque.
async function chat(nombre, actor) {
  const { buildCard } = await import("../../module/chat.mjs");
  const tirada = (total, dado) => ({ total, formula: "1d20 + 5", dice: [{ faces: 20, results: [{ result: dado, active: true }] }] });
  const fila = [["Daño", "1d8+2"], ["CA objetivo", "15"]], botones = [{ action: "damage", icon: "damage", label: "Daño" }, { action: "crit", icon: "attack", label: "Crítico" }];
  const tarjetas = [[17, "success", "ÉXITO"], [20, "crit", "CRÍTICO"], [1, "fumble", "PIFIA"]].map(([d, tipo, etiqueta]) =>
    buildCard({ actor, title: "Ataque con espada larga", subtitle: actor.name, icon: "attack", roll: tirada(d + 5, d), outcome: { type: tipo, label: etiqueta }, rows: fila, buttons: botones }));
  return { nombre, html: `<div style="width:360px;display:flex;flex-direction:column;gap:10px">${tarjetas.join("")}</div>` };
}
// Herramientas del Director con el grupo de las capturas.
async function herramientas(grupo) {
  for (const a of grupo) Object.defineProperty(a, "hasPlayerOwner", { value: true });
  const { openToolkit } = await import("../../module/toolkit.mjs");
  const app = openToolkit();
  await new Promise(r => setTimeout(r, 300));
  app.element.style.width = `${app.options.position?.width ?? 520}px`;
  const html = app.element.outerHTML; app.element.remove();
  return { nombre: "toolkit", html };
}
const CAR = { fue: 16, des: 13, con: 15, int: 10, sab: 9, car: 11 };

export default {
  carpeta: "docs/img",
  formato: "png",
  pasadas: [
    {
      id: "aventuras", ajustes: { variant: "aventuras", variantChosen: true },
      async capturas({ crear, pintar, leerCarpeta }) {
        const aldric = await crear("Actor", pj(leerCarpeta, "aventuras", { nombre: "Aldric de Valdemar", clase: "Guerrero", car: CAR, objetos: [["armas", "Espada larga"], ["armas", "Daga"], ["armaduras", "Armadura de placas"]] }));
        const ysolde = await crear("Actor", pj(leerCarpeta, "aventuras", { nombre: "Ysolde la Gris", clase: "Mago", pg: [9, 11], car: { fue: 8, des: 14, con: 12, int: 17, sab: 13, car: 10 },
          objetos: [["armas", "Daga"], ["conjuros", "Proyectil Mágico"], ["conjuros", "Dormir"], ["conjuros", "Escudo"], ["conjuros", "Leer Magia"], ["conjuros", "Luz (Mago, Elfo)"]] }));
        return [
          { nombre: "combat", html: await pintar(aldric, { pestana: "combat", ancho: 1000, alto: 880 }) },
          { nombre: "stats", html: await pintar(aldric, { pestana: "stats", ancho: 1000, alto: 880 }) },
          { nombre: "items", html: await pintar(aldric, { pestana: "inventory", ancho: 1000, alto: 880 }) },
          { nombre: "spells", html: await pintar(ysolde, { pestana: "spells", ancho: 1000, alto: 880 }) },
          await herramientas([aldric, ysolde]),
          await chat("chat", aldric)
        ];
      }
    },
    {
      id: "cronicas", ajustes: { variant: "cronicas", variantChosen: true },
      async capturas({ crear, pintar, leerCarpeta }) {
        const aldric = await crear("Actor", pj(leerCarpeta, "cronicas", { nombre: "Aldric de Valdemar", clase: "Guerrero", car: CAR, objetos: [["armas", "Espada larga"], ["armas", "Daga"], ["armaduras", "Armadura de placas y mallas"]] }));
        return [{ nombre: "cronicas-ficha", html: await pintar(aldric, { pestana: "combat", ancho: 1000, alto: 880 }) }, { nombre: "cronicas-stats", html: await pintar(aldric, { pestana: "stats", ancho: 1000, alto: 880 }) }, await chat("chat-cronicas", aldric)];
      }
    },
    {
      id: "estelar", ajustes: { variant: "estelar", variantChosen: true },
      async capturas({ crear, pintar, leerCarpeta }) {
        const kara = await crear("Actor", pj(leerCarpeta, "estelar", { nombre: "Kara Voss", clase: "Marine Espacial", car: CAR, objetos: [["armas", "Pistola Láser"], ["armaduras", "Armadura Reflex"]] }));
        return [
          { nombre: "estelar-ficha", html: await pintar(kara, { pestana: "stats", ancho: 1000, alto: 880 }) },
          { nombre: "estelar-habilidades", html: await pintar(kara, { pestana: "skills", ancho: 1000, alto: 880 }) },
          await chat("chat-estelar", kara)
        ];
      }
    }
  ]
};
