import "./i18n-simulado.mjs";
import test from "node:test";
import assert from "node:assert/strict";
const { parsearArchivo, dimensiones, calcularEscena, tipoCuadricula, revisarImagen } = await import("../module/scene-importer.mjs");
const G = { GRIDLESS: 0, SQUARE: 1, HEXODDR: 2, HEXEVENR: 3, HEXODDQ: 4, HEXEVENQ: 5 };

test("nombre completo: nombre_c_30_20_100.png", () => {
  const p = parsearArchivo("Cripta del rey_c_30_20_100.png");
  assert.deepEqual([p.nombre, p.tipo, p.cols, p.filas, p.dpi, p.dpiDado, p.ext, p.completo], ["Cripta del rey", "c", 30, 20, 100, true, "png", true]);
  assert.deepEqual(p.avisos, []);
});
test("hexagonal, mayúsculas y rutas", () => {
  const p = parsearArchivo("mapas/bosque_H_24_18_70.webp");
  assert.deepEqual([p.nombre, p.tipo, p.explicito, p.cols, p.filas, p.dpi], ["bosque", "h", true, 24, 18, 70]);
});
test("sin c/h se asume cuadrícula; sin dpi, el valor por defecto", () => {
  const a = parsearArchivo("Sala_12_8.jpg", { dpiDefecto: 90 });
  assert.deepEqual([a.nombre, a.tipo, a.explicito, a.cols, a.filas, a.dpi, a.dpiDado], ["Sala", "c", false, 12, 8, 90, false]);
  assert.equal(a.avisos.length, 1);   // avisa de que se asume c
  const b = parsearArchivo("Torre_h_10_10.png"); assert.deepEqual([b.tipo, b.dpi, b.dpiDado], ["h", 100, false]); assert.deepEqual(b.avisos, []);
});
test("nombres con guiones bajos, números y espacios codificados", () => {
  assert.equal(parsearArchivo("Mazmorra_nivel_2_c_30_20.png").nombre, "Mazmorra nivel 2");
  assert.equal(parsearArchivo("La%20Posada_c_16_12_100.png").nombre, "La Posada");
  const amb = parsearArchivo("Mazmorra_2_30_20.png");   // sin tipo y último valor < 30: no es un dpi, el 2 es parte del nombre
  assert.deepEqual([amb.nombre, amb.cols, amb.filas, amb.dpiDado], ["Mazmorra 2", 30, 20, false]);
  assert.deepEqual([parsearArchivo("Mazmorra_2_30_20_c.png").cols], [null]);   // c/h debe ir antes de los números
  assert.ok(parsearArchivo("Mapa_c_5_5_10.png").avisos.some(a => /BadDpi/.test(a)));
});
test("datos incompletos o inválidos", () => {
  const a = parsearArchivo("Mapa.png"); assert.equal(a.completo, false); assert.equal(a.nombre, "Mapa");
  const b = parsearArchivo("Mapa_c_30.png"); assert.deepEqual([b.cols, b.filas, b.completo], [30, null, false]);
  const c = parsearArchivo("Mapa_c_0_20_100.png"); assert.deepEqual([c.cols, c.completo], [null, false]);
  const d = parsearArchivo("Mapa_c_5_5_5000.png"); assert.deepEqual([d.dpi, d.dpiDado], [100, false]);
  assert.equal(parsearArchivo("notas.txt").esImagen, false);
});
test("tamaño de escena cuadrada: columnas × dpi", () => {
  assert.deepEqual(dimensiones({ tipo: "c", cols: 30, filas: 20, dpi: 100 }), { width: 3000, height: 2000 });
});
test("tamaño de escena hexagonal (dpi = distancia entre lados paralelos)", () => {
  // punta arriba: ancho = columnas·dpi + dpi/2; alto = 2dpi/√3 · (1 + 0,75·(filas−1))
  assert.deepEqual(dimensiones({ tipo: "h", cols: 10, filas: 8, dpi: 100, orientacion: "rows" }), { width: 1050, height: Math.round(115.4700538 * (1 + 0.75 * 7)) });
  // lado arriba: alto = filas·dpi + dpi/2; ancho = 2dpi/√3 · (1 + 0,75·(columnas−1))
  assert.deepEqual(dimensiones({ tipo: "h", cols: 10, filas: 8, dpi: 100, orientacion: "cols" }), { width: Math.round(115.4700538 * (1 + 0.75 * 9)), height: 850 });
  assert.deepEqual(dimensiones({ tipo: "h", cols: 1, filas: 1, dpi: 100, orientacion: "rows" }), { width: 100, height: 115 });
});
test("tipos de cuadrícula de Foundry", () => {
  assert.equal(tipoCuadricula("c", "rows", "odd", G), 1);
  assert.deepEqual([["rows", "odd"], ["rows", "even"], ["cols", "odd"], ["cols", "even"]].map(([o, p]) => tipoCuadricula("h", o, p, G)), [2, 3, 4, 5]);
});
test("datos de la escena: fondo, cuadrícula, desplazamientos y opciones", () => {
  const d = calcularEscena({ nombre: "Cripta", tipo: "c", cols: 30, filas: 20, dpi: 100, src: "worlds/x/escenas/cripta.png", desplX: -12, desplY: 5, carpeta: "f1", luzGlobal: true }, { GRID: G, distancia: 1.5, unidades: "m" });
  assert.deepEqual([d.name, d.width, d.height, d.padding], ["Cripta", 3000, 2000, 0]);
  assert.deepEqual(d.background, { src: "worlds/x/escenas/cripta.png", offsetX: -12, offsetY: 5 });
  assert.deepEqual([d.grid.type, d.grid.size, d.grid.distance, d.grid.units], [1, 100, 1.5, "m"]);
  assert.equal(d.folder, "f1"); assert.equal(d.environment.globalLight.enabled, true); assert.equal(d.tokenVision, true);
  const h = calcularEscena({ nombre: "Bosque", tipo: "h", cols: 24, filas: 18, dpi: 70, orientacion: "cols", paridad: "even", distancia: 5, unidades: "ft" }, { GRID: G });
  assert.deepEqual([h.grid.type, h.grid.size, h.grid.distance, h.grid.units], [5, 70, 5, "ft"]);
});
test("revisión de la imagen: proporción deformada y dpi implícito", () => {
  const cfg = { tipo: "c", cols: 30, filas: 20, dpi: 100, dpiDado: true };
  assert.deepEqual(revisarImagen(cfg, { w: 3000, h: 2000 }), { avisos: [], dpiImagen: 100 });
  const r = revisarImagen(cfg, { w: 4200, h: 2800 }); assert.equal(r.dpiImagen, 140); assert.equal(r.avisos.length, 1);   // otro tamaño, misma proporción: solo informa
  assert.ok(revisarImagen(cfg, { w: 3000, h: 3000 }).avisos.length >= 1);
  assert.equal(revisarImagen({ ...cfg, tipo: "h", cols: 10, filas: 8, dpiDado: false }, { w: 1050, h: 928 }).dpiImagen, 100);
});
test("el botón de escenas no usa un permiso inexistente (Foundry no tiene SCENE_CREATE: solo el GM crea escenas)", async () => {
  const fs = await import("node:fs");
  for (const f of ["module/marca.mjs", "module/scene-importer.mjs"]) assert.ok(!fs.readFileSync(f, "utf8").includes("SCENE_CREATE"), f);
});
