# Importar escenas desde imágenes

Botón **Importar escenas…** en el directorio de escenas (Director). Elige varias imágenes a la vez (o arrástralas al diálogo, o selecciona una **carpeta del servidor**) y el importador crea cada escena con la imagen de fondo, el tamaño y la cuadrícula ya configurados. El nombre del fichero lleva los datos:

```
nombre_[c|h]_columnas_filas_[dpi].png
```

| Parte | Significado |
|---|---|
| `nombre` | Nombre de la escena (los `_` adicionales pasan a espacios) |
| `c` / `h` | Cuadrícula cuadrada o hexagonal. Opcional: si falta, `c` |
| `columnas`, `filas` | Casillas (o hexágonos) de base y de alto |
| `dpi` | Píxeles por casilla. Opcional: si falta, el ajuste *Escenas: DPI por defecto* (100) |

Ejemplos: `Cripta del rey_c_30_20_100.jpg`, `Bosque_h_24_18.webp`, `Sala_12_8.png`. Si el nombre termina en números, usa `c` o `h` para separarlo (`Mazmorra_2_c_30_20.png`); sin tipo y con tres números, el último valor menor de 30 no se toma como dpi (`Mazmorra_2_30_20.png` → «Mazmorra 2», 30×20).

Todos los valores se pueden revisar y **editar en una tabla** antes de crear nada, o rellenarse a mano con *Añadir a mano*: nombre, cuadrícula, columnas, filas, dpi y desplazamiento X/Y del fondo. Además:
- Calcula el tamaño de la escena (cuadrada: columnas × dpi; hexagonal: con el desfase de media fila/columna) y el tipo de cuadrícula de Foundry, con orientación (punta arriba/lado arriba) y paridad de los hexágonos a elegir.
- Compara la imagen con la cuadrícula: avisa si la proporción está deformada o si el tamaño no coincide, y ofrece usar los dpi que implica la propia imagen.
- Sube las imágenes locales al mundo (`worlds/<mundo>/escenas`), genera la miniatura y las agrupa en una carpeta de escenas.
- Si ya existe una escena con ese nombre, la actualiza, la omite o crea otra. Opciones de distancia por casilla (1,5 m por defecto), iluminación global y visión, y abrir la primera escena al terminar. Recuerda tus preferencias.
- Macro: `game.marca.importScenes()`; sin diálogo, `game.marca.createScene({...})` y `game.marca.parseSceneFile("nombre_c_30_20_100.png")`.
