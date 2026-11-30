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
