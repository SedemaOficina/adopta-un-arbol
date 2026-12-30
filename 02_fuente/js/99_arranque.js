/* ================= arranque ================= */
$("usar-ubic").onclick = () => cercaDeMi($("usar-ubic"));
$("mis-btn").onclick = abrirMis; actualizarMis();
setLoad(tx("carga.listo"), 1); $("loader").hidden = true;
const ruta = location.hash.slice(1).split("-")[0];
mapsum(); vistaInicio(); pintarMapa();
requestAnimationFrame(() => { fijarMinZoom(); if (!location.hash) volar(CITY, padCiudad()); });   // ya con el tamaño final del mapa
if (ruta) aplicarHash(location.hash, {inicio:true});   // #colonia-N (también el número viejo de una colonia unida), #alcaldia-CVE o #arbol-CLAVE
/* v32g (D4-02): desde aquí el botón lo atiende la página; si la persona lo tocó antes, pronto.js ya pidió la ubicación y se sigue con ella */
window.APP_LISTA = true;
const ubicTemprana = window.UBICACION_TEMPRANA ? Promise.resolve(cercaDeMi($("usar-ubic"), window.UBICACION_TEMPRANA)) : null;
/* v36: lo mismo con «Llévame a un árbol» */
let llevTemprano = null;
if (window.LLEVAME_TEMPRANO && !window.UBICACION_TEMPRANA){ const b = $("llevame"); b.innerHTML = b.dataset.h; b.removeAttribute("aria-disabled"); b.removeAttribute("aria-busy"); llevTemprano = llevame(b); }
/* y lo que se escribió en el buscador mientras tanto (pronto.js mostraba «Cargando…») ya da resultados */
if (omni.value.trim() && document.activeElement === omni) buscar(); else { lista.hidden = true; omni.setAttribute("aria-expanded", "false"); }
/* v32c: las calles se piden ya (o, con la liga de una colonia o alcaldía, cuando llegan sus árboles; con la de un árbol, aplicarHash).
   v32g: si la persona ya pidió su ubicación, cuando lleguen los árboles de su alcaldía (con 4G lenta, las calles le quitaban la red). */
if (ruta !== "arbol") (ubicTemprana || llevTemprano || (selAlc ? cargarAlcaldia(selAlc).catch(() => {}) : Promise.resolve())).then(soltarCalles, soltarCalles);
/* Calles: llegan después del panel. Se arman sus capas y se rehacen los índices que se calcularon sin ellas
   (cuadras, etiquetas, resaltado de la calle elegida y buscador de calles). */
callesTexto.then(async ([t, nombres]) => {
  P.names = JSON.parse(new TextDecoder().decode(await gunzip(deBase64(nombres))));   /* v32c: los nombres de los ejes llegan con las calles */
  await leerCalles(await gunzip(await deBase64EnRatos(t))); armarCapasCalles();
  COL_FR = null; NODOS = null; IDX_CALLES = null; STL.clear(); ETQ_CALLE.k = ""; CALLE_CACHE = {k:null, data:[]};
  CALLES_LISTAS = true; document.documentElement.dataset.calles = "listas";
  const abrir = selArb && selArb.col >= 0 && calleAbierta === calleTexto(selArb) && !cuadraAbierta;   // árbol elegido antes de que llegaran
  if (abrir) abrirCuadraDe(selArb);
  if (selCol !== null) repintarPanel();
  if (abrir && cuadraAbierta) verArbolEnLista();
  pintarMapa();
  if (!lista.hidden) buscar();
}).catch(e => { console.error(e); CALLES_FALLO = true; aviso(tx("carga.no_se_pudieron_cargar_las"), "error"); if (!lista.hidden) buscar(); });
