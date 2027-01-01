import { deriveSlots } from "./rules.mjs";
import { applyAbilityMods } from "./magic.mjs";
const f = foundry.data.fields;
const num = (initial = 0, o = {}) => new f.NumberField({ required: true, nullable: false, initial, ...o });
const int = (initial = 0, o = {}) => num(initial, { integer: true, ...o });
const html = () => new f.HTMLField();
const str = (initial = "") => new f.StringField({ required: true, blank: true, initial });
const ABIL = ["fue", "des", "con", "int", "sab", "car"];
const perAbility = make => new f.SchemaField(Object.fromEntries(ABIL.map(a => [a, make(a)])));

class ActorBase extends foundry.abstract.TypeDataModel {
  static defineSchema() {
    return {
      ruleset: str(),
      abilities: perAbility(() => new f.SchemaField({ value: int(10, { min: 0 }), primary: new f.BooleanField(), species: int(0) })),
      saves: new f.SchemaField(Object.fromEntries(CONFIG.MARCA.saves.map(s => [s, int(15, { min: 0 })]))),
      hp: new f.SchemaField({ value: int(1), max: int(1) }),
      ac: new f.SchemaField({ bonus: int(0) }),
      thac0: int(19), attackBonus: int(0), movement: int(12), capacity: int(0, { min: 0 }),
      details: new f.SchemaField({ alignment: str(), height: str(), weight: str(), sex: str(), age: str(), hair: str(), eyes: str(), marks: str(), languages: str(), level: int(1, { min: 0 }), hd: int(8, { min: 0 }),
        xp: new f.SchemaField({ value: int(0), next: int(0) }) }),
      money: new f.SchemaField(Object.fromEntries(["pt", "oro", "electrum", "plata", "cobre"].map(k => [k, int(0, { min: 0 })]))),
      spells: new f.SchemaField({ slots: new f.SchemaField(Object.fromEntries(Array.fromRange(9, 1).map(l => [l, new f.SchemaField({ max: int(0, { min: 0 }) })]))) }),
      est: new f.SchemaField({ mut: int(0, { min: 0 }), psi: int(0, { min: 0 }), pp: new f.SchemaField({ value: int(0, { min: 0 }), max: int(0, { min: 0 }) }),
        skills: new f.SchemaField(Object.fromEntries((CONFIG.MARCA.skills ?? []).map(k => [k.key, int(0, { min: 0, max: 9 })]))) }),
      extSkills: new f.ArrayField(new f.SchemaField({ name: str(), ability: str("int"), points: int(0, { min: 0 }) })),
      masteries: new f.ArrayField(new f.SchemaField({ weapon: str(), level: int(1, { min: 0, max: 5 }) })),
      notes: html(),
      journal: new f.ArrayField(new f.SchemaField({ world: str(), real: str(), title: str(), text: str(), tags: str() })),
      situational: new f.ArrayField(new f.SchemaField({ label: str(), value: int(0), applies: str("save") }))
    };
  }
  prepareDerivedData() {
    const actor = this.parent;
    this.class1 = actor.items.find(i => i.type === "class" && !i.system.secondary) ?? null;
    this.class2 = actor.items.find(i => i.type === "class" && i.system.secondary) ?? null;
    this.speciesItem = actor.items.find(i => i.type === "species") ?? null;
    // Crónicas: la especie modifica la PUNTUACIÓN de las características (p. ej. elfo +1 DES, -1 CON); el modificador sale de la puntuación final
    for (const [k, a] of Object.entries(this.abilities)) {
      a.base = a.value; a.speciesDelta = CONFIG.MARCA.variant.like === "d20" ? (this.speciesItem?.system.abilityMods?.[k] ?? 0) : 0;
      a.value += a.speciesDelta;
    }
    applyAbilityMods(actor, this.abilities);
    CONFIG.MARCA.engine.prepare(this, actor);
    deriveSlots(this);
    this.hp.pct = Math.clamp(Math.round(100 * this.hp.value / (this.hp.max || 1)), 0, 100);
    this.status = this.hp.value <= this.hp.deathAt ? "dead" : this.hp.value <= 0 ? "down" : "ok";
    const coins = CONFIG.MARCA.variant.coins;
    const copper = coins.reduce((t, c) => t + (this.money[c.key] || 0) * c.value, 0);
    this.wealth = { copper, gold: Math.round(copper) / 100 };
  }
}
export class CharacterData extends ActorBase {}
/* Monstruo: ficha plana de bestiario. Las salvaciones de Aventuras son números fijos; las de Crónicas salen de la categoría F/M. */
export class NpcData extends foundry.abstract.TypeDataModel {
  static migrateData(d) { if (d.hireling && !d.role) d.role = "hireling"; return super.migrateData(d); }
  static defineSchema() {
    return {
      ruleset: str(),
      hd: new f.SchemaField({ count: int(1, { min: 0 }), faces: int(8, { min: 0 }), bonus: int(0) }),
      hp: new f.SchemaField({ value: int(1), max: int(1) }),
      ac: new f.SchemaField({ value: int(9), alt: str() }),
      ba: int(0), attackBonus: int(0),
      movement: int(12, { min: 0 }), movementText: str(),
      saves: new f.SchemaField(Object.fromEntries(CONFIG.MARCA.saves.map(s => [s, int(15, { min: 0 })]))),
      saveText: str(), saveCat: str("F"),
      morale: int(8, { min: 0, max: 12 }), treasure: str(), alignment: str(), xp: int(0, { min: 0 }),
      count: str(), size: str(), intelligence: str(), kind: str(),
      hireling: new f.BooleanField(), role: str(""), loyalty: int(7, { min: 0, max: 12 }), wage: str(), employer: str(),
      special: html(), notes: html()
    };
  }
  prepareDerivedData() {
    const d20 = CONFIG.MARCA.variant.like === "d20", cat = this.saveCat;
    const prim = { fue: "FM", des: "FM", con: "FM", int: "M", sab: "M", car: "M" };
    this.abilities = Object.fromEntries(["fue", "des", "con", "int", "sab", "car"].map(k => {
      const isPrimary = d20 && (cat === "FM" || cat === "F y M" || (cat === "F" && ["fue", "des", "con"].includes(k)) || (cat === "M" && ["int", "sab", "car"].includes(k)));
      return [k, { value: 10, mod: 0, init: 0, acMod: 0, react: 0, primary: isPrimary, isPrimary, species: 0, speciesTotal: 0 }];
    }));
    this.details = { level: this.hd.count, hd: this.hd.faces, xp: { value: 0, next: 0 } };
    this.saveBonus = d20 ? 0 : 0;
    this.dexPenalty = 0; this.armorPenalty = 0; this.dexAutoFail = false;
    if (d20) { this.ba = this.hd.count; this.thac0Eff = 0; }
    else this.thac0Eff = 19 - this.ba;
    this.moveEff = this.movement;
    this.acShown = this.ac.value; this.altAC = false; this.baShown = this.ba + this.attackBonus;
    if (CONFIG.MARCA.variant.engine === "estelar") { this.abilities.des.init = this.hd.count; this.ascAC = true; }   // Estelar: iniciativa 1d20 + DG
    this.hp.deathAt = 0;
    this.hp.pct = Math.clamp(Math.round(100 * this.hp.value / (this.hp.max || 1)), 0, 100);
    this.status = this.hp.value <= 0 ? "dead" : "ok";
    this.hdText = `${this.hd.count}${this.hd.bonus ? (this.hd.bonus > 0 ? "+" : "") + this.hd.bonus : ""}d${this.hd.faces}`;
    this.isD20 = d20;
  }
}

const abilityMods = () => new f.ArrayField(new f.SchemaField({ ability: str("fue"), mode: str("set"), value: int(0) }));
const base = () => ({ ruleset: str(), description: html() });
const physical = () => ({ ...base(), favorite: new f.BooleanField(), isContainer: new f.BooleanField(), container: str(), quantity: int(1, { min: 0 }), weight: num(0, { min: 0 }), ve: num(0, { min: 0 }), cost: num(0, { min: 0 }) });
export class EquipmentData extends foundry.abstract.TypeDataModel {
  static defineSchema() { return { ...physical(), equipped: new f.BooleanField(), acBonus: int(0), saveBonus: int(0), abilityMods: abilityMods(), spell: str(), charges: new f.SchemaField({ enabled: new f.BooleanField(), value: int(0, { min: 0 }), max: int(0, { min: 0 }) }) }; }
}
export class ConsumableData extends foundry.abstract.TypeDataModel {
  static defineSchema() {
    return { ...physical(), formula: str(), heals: new f.BooleanField(), spell: str(),
      charges: new f.SchemaField({ enabled: new f.BooleanField(), value: int(0, { min: 0 }), max: int(0, { min: 0 }) }) };
  }
}
export class WeaponData extends foundry.abstract.TypeDataModel {
  static defineSchema() {
    return { ...physical(), damage: str("1d6"), bonus: int(0), ranged: new f.BooleanField(), thrown: new f.BooleanField(), range: str(),
      equipped: new f.BooleanField({ initial: true }), crit: str(), size: str(), damageType: str(), properties: str(), mastery: str(), magic: str(),
      /* Efectos añadidos al daño del arma: veneno, parálisis… (daño extra opcional, salvación opcional y texto del efecto) */
      extras: new f.ArrayField(new f.SchemaField({ label: str(), damage: str(), type: str(), save: str(), onSave: str(), effect: str() })) };
  }
}
export class ArmorData extends foundry.abstract.TypeDataModel {
  static defineSchema() { return { ...physical(), acBonus: int(1), maxDex: int(99), checkPenalty: int(0), equipped: new f.BooleanField(), onlyFor: str(), forbidden: str(), slot: str("body") }; }
}
export class SpellData extends foundry.abstract.TypeDataModel {
  static defineSchema() {
    return { ...base(), level: int(1, { min: 0, max: 9 }), school: str(), castingTime: str(), range: str(), duration: str(), save: str(),
      type: str("arcane"), classes: str(), formula: str(), table: str(), prepared: int(0, { min: 0 }), used: int(0, { min: 0 }) };
  }
}
export class FeatureData extends foundry.abstract.TypeDataModel {
  static defineSchema() { return { ...base(), source: str(), table: str(), level: int(1, { min: 1 }),
    uses: new f.SchemaField({ value: int(0, { min: 0 }), max: int(0, { min: 0 }), per: str(""), auto: new f.BooleanField() }) }; }
}
export class ClassData extends foundry.abstract.TypeDataModel {
  static defineSchema() {
    return { ...base(), hitDie: int(0, { min: 0 }), primaryAbility: str(), requirements: perAbility(() => int(0, { min: 0 })),
      casting: str(), armorText: str(), weaponText: str(), alignmentText: str(), acTable: new f.BooleanField({ initial: false }), xpIncrement: int(0, { min: 0 }), maxLevel: int(0, { min: 0 }), hpFixedFrom: int(0, { min: 0 }), hpFixed: int(0, { min: 0 }), secondary: new f.BooleanField(), features: new f.ArrayField(new f.SchemaField({ name: str(), description: str(), level: int(1, { min: 1 }) })), situational: new f.ArrayField(new f.SchemaField({ label: str(), value: int(0), applies: str("save") })),
      progression: new f.ArrayField(new f.SchemaField({ level: int(1, { min: 1 }), xp: int(0, { min: 0 }), ba: int(0), thac0: int(0, { min: 0 }), ac: int(0),
        saves: new f.ArrayField(int(0)), slots: new f.ArrayField(int(0)), cantrips: int(0, { min: 0 }), features: str(), sp: int(0, { min: 0 }), extra: new f.ArrayField(int(0)) })),
      skills: new f.ArrayField(str()) };
  }
}
export class SpeciesData extends foundry.abstract.TypeDataModel {
  static defineSchema() {
    return { ...base(), abilityMods: perAbility(() => int(0)), size: str(), movement: int(0, { min: 0 }), languages: str(),
      features: new f.ArrayField(new f.SchemaField({ name: str(), description: str(), level: int(1, { min: 1 }) })), acNoArmor: int(0), situational: new f.ArrayField(new f.SchemaField({ label: str(), value: int(0), applies: str("save") })) };
  }
}
