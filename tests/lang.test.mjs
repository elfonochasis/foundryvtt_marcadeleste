import "./i18n-simulado.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
const ROOT = path.resolve(import.meta.dirname, "..");
const walk = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
test("todas las claves MARCA.* usadas existen en es.json", () => {
  const lang = JSON.parse(fs.readFileSync(path.join(ROOT, "lang/es.json"), "utf8"));
  const files = [...walk(path.join(ROOT, "module")), ...walk(path.join(ROOT, "templates"))];
  const missing = new Set();
  for (const f of files) {
    const t = fs.readFileSync(f, "utf8");
    for (const m of t.matchAll(/["'`{ ](MARCA\.[A-Z][A-Za-z0-9_.]*[A-Za-z0-9_])(?=["'`}\s)])/g)) {
      const k = m[1]; if (k.endsWith(".")) continue;
      if (!(k in lang) && !Object.keys(lang).some(x => x.startsWith(k + "."))) missing.add(`${k}  (${path.basename(f)})`);
    }
  }
  const dyn = [...missing].filter(k => !/\$\{|Abilities\.|Saves\.|Variants|SaveHint|Slot\./.test(k));
  assert.deepEqual(dyn, []);
});

test("etiquetas dinámicas: cada salvación y característica de la configuración tiene texto (la hoja no muestra claves internas)", () => {
  const lang = JSON.parse(fs.readFileSync(path.join(ROOT, "lang/es.json"), "utf8"));
  const cfg = fs.readFileSync(path.join(ROOT, "module/config.mjs"), "utf8");
  const lists = [...cfg.matchAll(/(saves|abilities): (\[[^\]]+\])/g)].map(m => [m[1], JSON.parse(m[2].replace(/'/g, '"'))]);
  assert.ok(lists.length >= 3);
  for (const [kind, keys] of lists) for (const k of keys) {
    const base = kind === "saves" ? "Saves" : "Abilities";
    for (const p of kind === "saves" ? [base] : [base, "AbilitiesShort", "SaveHint"]) assert.ok(`MARCA.${p}.${k}` in lang, `MARCA.${p}.${k}`);
  }
});
