import "./i18n-simulado.mjs";
/* Las hojas de estilo declaradas existen y todos sus recursos (texturas, tipografías) están en el repositorio */
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
const ROOT = path.resolve(import.meta.dirname, "..");
const sys = JSON.parse(fs.readFileSync(path.join(ROOT, "system.json"), "utf8"));

test("system.json: cada hoja de estilo existe y skin.css va la última", () => {
  for (const s of sys.styles) assert.ok(fs.existsSync(path.join(ROOT, s)), s);
  assert.equal(sys.styles.at(-1), "styles/skin.css");
});

test("estilos: cada url() relativa apunta a un archivo existente", () => {
  for (const s of sys.styles) {
    const css = fs.readFileSync(path.join(ROOT, s), "utf8");
    for (const m of css.matchAll(/url\("(\.\.\/[^"]+)"\)/g)) assert.ok(fs.existsSync(path.join(ROOT, path.dirname(s), m[1])), `${s}: ${m[1]}`);
  }
});

test("créditos: texturas y fuentes tienen licencia documentada", () => {
  const cr = fs.readFileSync(path.join(ROOT, "assets", "CREDITS.md"), "utf8");
  for (const f of fs.readdirSync(path.join(ROOT, "assets", "tex"))) assert.ok(cr.includes(f), f);
  assert.ok(fs.readdirSync(path.join(ROOT, "assets", "fonts")).filter(f => f.startsWith("OFL-")).length >= 3);
});
