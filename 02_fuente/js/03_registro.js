/* ================= guardianes (sin datos personales) ================= */
/* Cada guardianía es un registro anónimo {árbol, colonia, alcaldía, fecha}. Hoy solo vive en este navegador (más la simulación en modo prueba).
   El conteo de todas las personas lo dará el servicio del SIA (pendiente 7, etapa 2): llenará REG, REG_COL y REG_ALC y pondrá SERVIDOR = true. */
let REG = new Map(), REG_COL = new Map(), REG_ALC = new Map(), verG = 0, SERVIDOR = null;
/* Lo que se guarda en este navegador: solo claves de árboles y su lugar; nada de la persona. Las claves llevan versión
   (gda:v1:…): si un día cambia el formato, se agrega v2 y se pasa lo guardado de v1, sin que nadie pierda sus árboles. */
const CLAVE = {arboles:"gda:v1:arboles", lugares:"gda:v1:lugares", palabras:"gda:v1:palabras"};   /* v37: palabras, claves de los árboles con palabra enviada; nunca la palabra */
// Migración (v27): las claves de antes («guardianias» y «guardianias_meta») se copian a las nuevas una sola vez.
// Las anteriores se quedan donde están por si hubiera que regresar a una versión previa; se pueden quitar al montar en el SIA.
for (const [nueva, vieja] of [[CLAVE.arboles, "guardianias"], [CLAVE.lugares, "guardianias_meta"]])
  try { if (localStorage.getItem(nueva) === null && localStorage.getItem(vieja) !== null) localStorage.setItem(nueva, localStorage.getItem(vieja)); } catch {}
const PROPIOS = new Set(leerLocal(CLAVE.arboles, []).filter(x => typeof x === "string"));   /* v30: solo claves de árbol (un dato dañado no rompe la página) */
const patA = p => ({idc:p.inv || p.id, pat:p});   // el patrimonial se cuenta con la clave del inventario si está empatado
/* Personas guardianas simuladas: solo en modo prueba. v31d (Lote 7): lo que está entre las marcas solo-prueba no llega a la versión de
   producción (armar.py --produccion lo quita y revisa que no quede ningún nombre suyo); ahí simuladas() siempre da 0. */
let simuladas = () => 0;
let mensajesDe = () => [];   /* v36: lo que le han escrito a un árbol, [{t, mes}], el más nuevo primero; lo llenará el servicio del SIA */
/* v37: revisión automática del mensaje que alguien pide dejar. revisarMensaje(texto, árbol) da "recibido", "groseria" o "contacto"; falla si no hay red.
   null: no hay quien revise y no se ofrece nada. En producción será el POST del servicio; en prueba, 17_moderador.js. */
let revisarMensaje = null, prepararRevision = () => {};
/* solo-prueba: casos fijos y ~20 % de árboles con guardianes (siempre los mismos, por su número) */
const SIM_CASOS = {"MIH-029-01545":5, "MIH-029-01535":0, "MIH-029-01536":2, "MIH-047-01509":4, "25-MIH-TAX-19405GIMNO-0001":4, "25-CUH-TAX-19405GIMNO-0002":0};
const SIM_MIOS = ["MIH-029-01536"];
const simHash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++){ h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
/* v36: mensajes simulados, sin nombres ni nada que diga dónde vive o por dónde y a qué hora pasa alguien. Van aquí y no en textos.js porque
   textos.js llega completo a producción. */
const SIM_MENSAJES = ["Gracias por tu sombra.", "Qué bueno que estás aquí.", "Cada hoja nueva es una buena noticia.", "Que no te falte agua en las secas.", "Ojalá llegues muy alto.",
  "Gracias por darles casa a los pájaros.", "Tu verde alegra cualquier día.", "Crece sin prisa.", "Aguanta el calor: ya vendrán las lluvias.", "Que tengas muchas primaveras.",
  "Prometo no dejar que te claven nada.", "Gracias por refrescar el aire.", "Me gusta cómo suenan tus hojas con el viento."];
/* v32d (auditoría del 20 oct, C1-05; decisión 6 de Liber, 26 nov): la dirección de la prueba con personas (…/?sesion) conserva las personas
   guardianas simuladas, pero no mete el árbol de ejemplo «que tú ya cuidas» en «Mis árboles» ni muestra «Para probar» */
const SESION = new URLSearchParams(location.search).has("sesion");
if (C.SIMULAR_GUARDIANES){
  if (!SESION) for (const i of SIM_MIOS) PROPIOS.add(i);
  simuladas = idc => {
    if (idc in SIM_CASOS) return SIM_CASOS[idc];
    const r = simHash(idc) / 4294967296; if (r >= .2) return 0;
    const q = r / .2; return q < .5 ? 1 : q < .75 ? 2 : q < .88 ? 3 : q < .95 ? 5 : 8; };
  /* Solo tienen mensaje árboles que alguien ya cuida, uno de cada cinco de ellos, y nunca más mensajes que personas */
  if (C.MENSAJES_AL_ARBOL) mensajesDe = a => { const g = a.pat ? 0 : simuladas(a.idc); if (!g) return [];
    const h = simHash(a.idc + "/mensaje"), fijo = a.idc === "MIH-029-01545"; if (!fijo && h / 4294967296 >= .2) return [];
    return Array.from({length:fijo ? 2 : Math.min(g, 1 + (h >>> 3) % 3)}, (_, i) => ({t:SIM_MENSAJES[((h >>> 7) + i * 5) % SIM_MENSAJES.length], mes:11 - i - (h >>> 5) % 2})); };
}
/* /solo-prueba */
const guardianes = a => (SERVIDOR ? (REG.get(a.idc) || 0) : (PROPIOS.has(a.idc) ? 1 : 0)) + simuladas(a.idc);
const conGuardianCol = c => C.SIMULAR_GUARDIANES ? arbolesDe(c).filter(a => guardianes(a) > 0).length : SERVIDOR ? (REG_COL.get(c) || new Set()).size : 0;
/* v32 (auditoría del 20 oct, C4-01): con el sitio abierto en dos pestañas, cuidar en una borraba lo cuidado en la otra (cada una escribía
   su lista completa, la que leyó al abrir). Ahora se vuelve a leer lo guardado y se suma antes de escribir, y cada pestaña se entera de lo que
   cuida la otra (evento storage): contador, mapa, ficha y «Mis árboles» al día sin recargar. */
const sumarGuardados = () => { for (const x of leerLocal(CLAVE.arboles, [])) if (typeof x === "string") PROPIOS.add(x); };
async function registrarGuardian(a){
  sumarGuardados();
  if (PROPIOS.has(a.idc)) return "ya";
  PROPIOS.add(a.idc); guardarLocal(CLAVE.arboles, [...PROPIOS]); guardarMeta(a); actualizarMis();
  verG++; pintarMapa(); repintarPanel(); if (selArb && selArb.idc === a.idc && !card.hidden) pintarTarjeta(selArb);   /* v32c: por la clave (el árbol de la UGA se cambia por el de la alcaldía) */
  return "nuevo";
}
addEventListener("storage", e => {
  if (e.key !== CLAVE.arboles && e.key !== null) return;
  const n = PROPIOS.size; sumarGuardados(); if (PROPIOS.size === n) return;
  actualizarMis(); verG++; pintarMapa(); repintarPanel(); if (selArb && !card.hidden) pintarTarjeta(selArb);
  if (!$("m-mis").hidden) abrirMis(true);
});

