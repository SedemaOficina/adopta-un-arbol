// deck.gl a la medida de Guardianes de árboles (v32h; auditoría del 20 oct, D4-02).
// Solo lo que pide 02_fuente/js/05_mapa.js (línea 5) y nada más. Si el código empieza a usar otra pieza de deck.gl, se agrega aquí y se
// vuelve a armar (npm run armar). Lo deja en window.deck, igual que el archivo completo que bajaba antes el sitio.
// DeckGL (la clase para páginas sin React) no sale de la raíz de @deck.gl/core: se toma de su archivo, de la versión solo WebGL, que es la
// misma que resuelve la condición visgl:webgl-only de armar.mjs (así hay una sola copia de deck.gl dentro del archivo).
import DeckGL from './node_modules/@deck.gl/core/dist.webgl-only/scripting/deckgl.js';
import {WebMercatorViewport, FlyToInterpolator} from '@deck.gl/core';
import {PathLayer, PolygonLayer, ScatterplotLayer, TextLayer, IconLayer} from '@deck.gl/layers';
import {PathStyleExtension} from '@deck.gl/extensions';

globalThis.deck = {DeckGL, PathLayer, PolygonLayer, ScatterplotLayer, TextLayer, IconLayer, WebMercatorViewport, FlyToInterpolator, PathStyleExtension};
