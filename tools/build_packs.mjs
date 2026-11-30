/** Compila src/packs/* (JSON) a los compendios LevelDB de packs/. Uso: npm run build:packs */
import { compilePack } from "@foundryvtt/foundryvtt-cli";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
fs.rmSync(`${root}/packs`, { recursive: true, force: true });
fs.mkdirSync(`${root}/packs`, { recursive: true });
for (const d of fs.readdirSync(`${root}/src/packs`)) {
  await compilePack(`${root}/src/packs/${d}`, `${root}/packs/${d}`, { log: false });
  console.log("ok", d);
}
