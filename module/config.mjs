import { registraDatos, D } from "./i18n.mjs";
/** Configuración de runtime. Las tablas por clase viven en los objetos "Clase" (compendios). */
const OSR_COINS = [
  { key: "pt", short: "mpt", label: "Platino", value: 1000 }, { key: "oro", short: "mo", label: "Oro", value: 100 },
  { key: "electrum", short: "me", label: "Electro", value: 50 }, { key: "plata", short: "mp", label: "Plata", value: 10 },
  { key: "cobre", short: "mc", label: "Cobre", value: 1 }];
const D20_COINS = [
  { key: "pt", short: "mpt", label: "Platino", value: 1000 }, { key: "oro", short: "mo", label: "Oro", value: 100 },
  { key: "electrum", short: "me", label: "Electro", value: 50 }, { key: "plata", short: "mp", label: "Plata", value: 10 },
  { key: "cobre", short: "mc", label: "Cobre", value: 1 }];

/** Créditos (Cr) = oro, chips (Ch) = plata, bits (Bt) = cobre: 1 Cr = 10 Ch = 100 Bt */
const ESTELAR_COINS = [
  { key: "oro", short: "Cr", label: "Créditos", value: 100 }, { key: "plata", short: "Ch", label: "Chips", value: 10 }, { key: "cobre", short: "Bt", label: "Bits", value: 1 }];
/** Habilidades de Estelar: generales (todos) y de clase. «base» = característica que da el valor inicial. */
const ESTELAR_SKILLS = [
  ["acrobacias", "Acrobacias", "des"], ["aguante", "Aguante", "con"], ["averiguar", D("marca-del-este.Datos._.AveriguarIntenciones", "Averiguar Intenciones")], ["escalar", "Escalar", "fue"], ["intimidar", "Intimidar"], ["nadar", "Nadar", "fue"],
  ["percepcion", D("marca-del-este.Datos._.Percepcion", "Percepción"), "sab"], ["persuasion", D("marca-del-este.Datos._.Persuasion", "Persuasión"), "car"], ["sigilo", "Sigilo"], ["supervivencia", "Supervivencia"]].map(([key, label, base]) => ({ key, label, base, cls: false }))
  .concat([["ciencia", "Ciencia"], ["computadora", "Computadora"], ["comunicaciones", "Comunicaciones"], ["delito", "Delito"], ["demoliciones", "Demoliciones"], ["evaluar", "Evaluar"], ["medicina", "Medicina"],
    ["pilotar", "Pilotar"], ["trampas", D("marca-del-este.Datos._.PonerQuitarTrampas", "Poner/Quitar Trampas")], ["rastrear", "Rastrear"], ["reparar", "Reparar"], ["aparatos", D("marca-del-este.Datos._.UsarAparatosAlienigenas", "Usar Aparatos Alienígenas")], ["sustancias", D("marca-del-este.Datos._.UsarSustanciasPeligrosas", "Usar Sustancias Peligrosas")]]
    .map(([key, label]) => ({ key, label, base: "", cls: true })));

const GI = "systems/marca-del-este/icons/gi";
const DEFAULT_IMG = { weapon: `${GI}/weapon/broadsword.svg`, armor: `${GI}/armor/chest-armor.svg`, equipment: `${GI}/equipment/backpack.svg`, consumable: `${GI}/consumable/round-bottom-flask.svg`,
  spell: `${GI}/arcane/magic-swirl.svg`, spellDivine: `${GI}/divine/magic-swirl.svg`, feature: `${GI}/feature/scroll-unfurled.svg`, class: `${GI}/class/crossed-swords.svg`, species: `${GI}/species/inner-self.svg` };
/** Iconos por defecto de los actores según su función */
const ACTOR_IMG = { character: `${GI}/species/swordman.svg`, npc: `${GI}/monster/fanged-skull.svg`, hireling: `${GI}/class/archer.svg`,
  companion: `${GI}/monster/wolf-head.svg`, mount: `${GI}/monster/unicorn.svg` };
export const MARCA = {
  defaultImg: DEFAULT_IMG, actorImg: ACTOR_IMG,
  abilities: ["fue", "des", "con", "int", "sab", "car"],
  saves: ["veneno", "varitas", "paralisis", "aliento", "conjuros"],
  skills: ESTELAR_SKILLS,
  rulesets: ["aventuras", "cronicas", "estelar"],
  variants: {
    aventuras: { label: "MARCA.Variants.aventuras", theme: "aventuras", engine: "osr", like: "osr", initiative: "1d6 + @abilities.des.init", coins: OSR_COINS, coinsPerUnit: 100, weightUnit: "kg" },
    cronicas: { label: "MARCA.Variants.cronicas", theme: "cronicas", engine: "d20", like: "d20", initiative: "1d10 + @abilities.des.mod", coins: D20_COINS, coinsPerUnit: 150, weightUnit: "VE" },
    estelar: { label: "MARCA.Variants.estelar", theme: "estelar", engine: "estelar", like: "osr", initiative: "1d20 + @abilities.des.init", coins: ESTELAR_COINS, coinsPerUnit: 100, weightUnit: "kg", skills: true,
      saves: ["veneno", "aparatos", "radiacion", "aliento", "psionica"] }
  },
  hdFaces: [4, 6, 8, 10, 12],
  hdMatrix: [[[4,1],[4,1],[6,2],[6,2],[8,3]],[[4,1],[6,2],[6,2],[8,3],[8,3]],[[6,2],[6,2],[8,3],[8,3],[10,4]],[[6,2],[8,3],[8,3],[10,4],[10,4]],[[8,3],[8,3],[10,4],[10,4],[12,3]]],
  reaction: [[2, "Amistoso, servicial."], [5, "Indiferente, dispuesto a parlamentar."], [8, "Neutral, incierto."], [11, "Desconfiado, intratable, puede atacar."], [12, "Hostil, ataca inmediatamente."]]
};

registraDatos({ OSR_COINS, D20_COINS, ESTELAR_COINS, ESTELAR_SKILLS, MARCA });
