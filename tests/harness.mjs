/* Simulador mínimo de Foundry para probar las reglas sin el VTT */
import { MARCA } from "../module/config.mjs";
import fs from "node:fs";
const ES = JSON.parse(fs.readFileSync(new URL("../lang/es.json", import.meta.url), "utf8"));
export const messages = [];
export const queue = { dice: [] };       // valores naturales del siguiente dado (en orden)
export const settings = { fixedND: false, critRule: true, variant: "aventuras", chatButtons: true, spellTables: true, autoFeatures: true, limitedUses: true, slotLimit: true, restHeal: true };
export const dialogs = { next: [] };     // respuestas de DialogV2.prompt
class FakeRoll {
  static validate(f) { return typeof f === "string" && /^[\d\sd+\-*()@\w.]+$/.test(f) && !/[^\d\sd+\-*()@\w.]/.test(f); }
  constructor(formula, data = {}) { this.formula = formula; this.data = data; }
  async evaluate() {
    this.dice = [];
    let expr = this.formula.replace(/@([\w.]+)/g, (_, p) => { const v = p.split(".").reduce((o, k) => o?.[k], this.data); if (v === undefined) throw new Error(`Falta @${p}`); return `(${v})`; });
    expr = expr.replace(/\(?(\d+)d(\d+)\)?/g, (m, n, f) => { let t = 0; const res = [];
      for (let i = 0; i < +n; i++) { const r = queue.dice.length ? queue.dice.shift() : 1 + Math.floor(Math.random() * +f); res.push({ result: r, active: true }); t += r; }
      this.dice.push({ faces: +f, results: res, total: t }); return `(${t})`; });
    this.total = Function(`const max=Math.max,min=Math.min,floor=Math.floor;return (${expr})`)(); return this;
  }
}
export function install() {
  globalThis.game = { i18n: { localize: k => ES[k] ?? k, format: (k, d) => (ES[k] ?? k).replace(/\{(\w+)\}/g, (_, x) => d[x]) },
    settings: { get: (_, k) => settings[k] }, user: { targets: { first: () => globalThis.__target ?? null }, character: null } };
  globalThis.CONFIG = { MARCA: { ...MARCA, variant: MARCA.variants[settings.variant] }, sounds: {} };
  globalThis.Roll = FakeRoll;
  globalThis.ChatMessage = { implementation: { create: async d => { messages.push(d); return d; } }, getSpeaker: () => ({}) };
  globalThis.foundry = { applications: { api: { DialogV2: { prompt: async () => dialogs.next.length ? dialogs.next.shift() : null, confirm: async () => dialogs.next.length ? dialogs.next.shift() : false } } }, utils: {} };
  globalThis.Math.clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  globalThis.Hooks = { on() {}, once() {} };
}
export const last = () => messages.at(-1);
export const outcome = () => /class="outcome (\w+)/.exec(last().content)?.[1];
export const rowsOf = () => [...last().content.matchAll(/<li><span>([^<]*)<\/span><b>([^<]*)<\/b>/g)].map(m => [m[1], m[2]]);
export function useVariant(key) { settings.variant = key; CONFIG.MARCA.variant = MARCA.variants[key]; }
/* Actor de prueba */
export function makeActor({ abilities = {}, level = 1, items = [], money = {}, extra = {} } = {}) {
  const A = {}; for (const k of MARCA.abilities) A[k] = { value: abilities[k] ?? 10, primary: false, species: 0 };
  for (const k of (extra.primary ?? [])) A[k].primary = true;
  const sys = { abilities: A, saves: Object.fromEntries(MARCA.saves.map(s => [s, 15])), hp: { value: 5, max: 5 }, ac: { bonus: 0 }, thac0: 19, attackBonus: 0, movement: 12, capacity: 0,
    details: { level, hd: 8, xp: { value: 0, next: 0 } }, money: { pt: 0, oro: 0, electrum: 0, plata: 0, cobre: 0, ...money }, spells: { slots: Object.fromEntries([1,2,3,4,5,6,7,8,9].map(l => [l, { max: 0 }])) }, ...extra.sys };
  const actor = { items: items, system: sys, name: "Test" };
  return { actor, sys };
}
export const item = (type, system) => ({ type, system, name: system.name ?? type, img: "x.svg" });
