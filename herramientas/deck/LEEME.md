# deck.gl a la medida

Desde v32h (26 nov 2026; auditoría del 20 oct, D4-02) el sitio no usa el archivo completo de deck.gl (2 MB, 563 KB comprimido), sino uno armado aquí con solo lo que pide el mapa: `10_sitio/vendor/deck.gl-9.4.0-medida.min.js` (810 KB, 226 KB comprimido). Con 4G lenta y un teléfono lento, la página entera queda lista a los ~6.3 s en lugar de ~8.1 s.

## Qué lleva

- Las 9 piezas que usa `02_fuente/js/05_mapa.js` (línea 5): `DeckGL`, `PathLayer`, `PolygonLayer`, `ScatterplotLayer`, `TextLayer`, `IconLayer`, `WebMercatorViewport`, `FlyToInterpolator` y `PathStyleExtension`. Quedan en `window.deck`, igual que con el archivo completo.
- La versión solo WebGL 2 de deck.gl (condición `visgl:webgl-only`): el sitio nunca usó WebGPU (`HAY_MAPA` en `05_mapa.js` pide WebGL 2).
- Versiones fijas (`package.json` y `package-lock.json`): `@deck.gl/core`, `@deck.gl/layers` y `@deck.gl/extensions` 9.4.0, las mismas del archivo de antes; npm resolvió luma.gl 9.4.2. Herramienta: esbuild 0.25.0. Licencias MIT (van al final del archivo armado).

## Cómo se vuelve a armar

Desde esta carpeta, con Node.js:

```
npm ci
npm run armar
```

`npm ci` baja los paquetes exactos de `package-lock.json` a `node_modules/` (74 MB, no va a GitHub). `npm run armar` escribe el archivo en `10_sitio/vendor/` e imprime su peso y su huella SHA-384, que se anota en `10_sitio/vendor/LEEME.md`. Después: `python 02_fuente/armar.py` (le pone la huella a la liga) y `03_pruebas/probar.py`.

## Si el código empieza a usar otra pieza de deck.gl

Agrégala en `entrada.js` (el `import` y la línea de `globalThis.deck`), vuelve a armar y corre las pruebas. Si falta una pieza, la página falla al abrir con un error como «deck.X is not a constructor».

## Cómo se comprobó (v32h)

- Las mismas capturas del mapa con el archivo completo y con el nuevo, en 6 vistas (ciudad, colonias a zoom 13.3, calles y árboles a zoom 15 y 17): formas, colores y posiciones iguales; solo cambia el suavizado de las letras (0.5 a 1 % de píxeles, todos en los bordes de las letras).
- Sin errores en la consola; `probar.py` completo.
