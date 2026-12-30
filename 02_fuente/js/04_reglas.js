/* ================= reglas y textos ================= */
const sePuedeCuidar = a => !a.cond || a.cond === "Buena" || a.cond === "Regular";
const calleTexto = a => a.calle || tx("guia.calle_sin_nombre_registrado");
/* v32t (decisión de Liber, 29 dic 2026): la calle que lee la persona. En un árbol patrimonial es la del padrón (hoja Salida_Publica), aunque esté
   empatado con el inventario. La lista por calles, las cuadras y el trazo siguen con a.calle (calleTexto), que coincide con los ejes de INEGI. */
const calleVer = a => (a.pat && a.pat.calle) || a.calle || null, calleVerTexto = a => calleVer(a) || tx("guia.calle_sin_nombre_registrado");
/* v30: grupo del árbol en la lista de la colonia (el mismo criterio en el panel, al elegir un árbol y en el mapa) */
const grupoCalle = a => a.pat && !a.calle ? tx("panel.arboles_patrimoniales") : calleTexto(a);
const esGrupoSinCalle = k => k === tx("guia.calle_sin_nombre_registrado") || k === tx("panel.arboles_patrimoniales");
const urlArbol = a => C.URL_SITIO + "#arbol-" + a.idc;
const urlPatrimonial = a => C.URL_PATRIMONIALES + "arbol-" + a.pat.slug + ".html";
const coord = a => a.lat.toFixed(6) + "," + a.lng.toFixed(6);
/* Street View: la misma toma con la que se levantó el árbol (cámara, rumbo e inclinación del inventario). */
const urlStreetView = a => a.cam ? "https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=" + a.cam[1].toFixed(6) + "," + a.cam[0].toFixed(6) + "&heading=" + a.rumbo + "&pitch=" + a.incl + "&fov=40"
  : "https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=" + coord(a);
/* Street View dentro de la ficha: oficial con la clave de Google Maps Embed; sin clave, la liga pública (STREET_VIEW_SIN_CLAVE). */
function embedStreetView(a){
  const ll = a.cam ? a.cam[1].toFixed(6) + "," + a.cam[0].toFixed(6) : a.lat.toFixed(6) + "," + a.lng.toFixed(6);   // sin toma registrada: la vista más cercana al árbol
  const src = C.GOOGLE_MAPS_EMBED_KEY
    ? "https://www.google.com/maps/embed/v1/streetview?key=" + C.GOOGLE_MAPS_EMBED_KEY + "&location=" + ll + "&heading=" + a.rumbo + "&pitch=8&fov=60"
    : C.STREET_VIEW_SIN_CLAVE ? "https://maps.google.com/maps?layer=c&cbll=" + ll + "&cbp=12," + a.rumbo + ",0,0,-8&output=svembed" : null;
  if (!src) return null;
  /* v32u (auditoría del 20 oct, E3-08): sin conexión, o si Google no contesta en 15 s, el recuadro lo dice y se puede volver a pedir (antes
     quedaba vacío). «Volver a intentar» rehace la ficha: al ya no haber marco con foto, pintarTarjeta pone uno nuevo. */
  const marco = el("div", {class:"sv-marco"});
  const falla = () => marco.replaceChildren(el("div", {class:"sv-falla", role:"status"}, el("p", {texto:tx("ficha.sv_no_llego")}),
    el("button", {type:"button", class:"btn-txt", texto:tx("panel.volver_a_intentar"), onclick:() => { if (selArb) pintarTarjeta(selArb); const f = card.querySelector(".sv-marco iframe,.sv-marco button"); if (f) f.focus(); }})));
  if (navigator.onLine === false){ falla(); return marco; }
  const f = el("iframe", {title:tx("ficha.street_view_titulo", {calle:calleVerTexto(a)}), loading:"lazy", referrerpolicy:"no-referrer-when-downgrade"});
  let t = 0; f.addEventListener("load", () => clearTimeout(t)); f.src = src; marco.append(f);
  /* el reloj empieza cuando la foto está a la vista: con loading=lazy no se pide antes */
  if ("IntersectionObserver" in window){ const ob = new IntersectionObserver(x => { if (!x.some(i => i.isIntersecting)) return; ob.disconnect(); t = setTimeout(() => { if (f.isConnected) falla(); }, 15000); }); ob.observe(marco); }
  return marco;
}
const nomCol = c => COLONIAS[c] ? COLONIAS[c].n : tx("guia.fuera_del_catalogo_de_colonias");
/* v30 (Liber: «hay veces que solo pone el nombre de la colonia; quisiera que apareciera Col. Romero de Terreros»): en los textos el nombre
   lleva «Col.», salvo los que ya dicen qué son. En el mapa y en las listas de colonias va solo (ahí ya se sabe que son colonias). */
const SIN_COL = /^(Col\.|Colonia|Barrio|Pueblo|U\. H\.|Unidad|Conjunto|Ejido|Campamento|Fraccionamiento|Aeropuerto|Ciudad Universitaria|Zona Federal)(\s|$)/;
const conCol = n => !n || SIN_COL.test(n) ? n : tx("general.colonia_con_col", {colonia:n});
const colTxt = c => COLONIAS[c] ? conCol(COLONIAS[c].n) : tx("guia.fuera_del_catalogo_de_colonias");
/* v32i (auditoría del 20 oct, C5-01; Liber, 27 nov): un árbol que no cae en ninguna colonia del catálogo se nombra por su alcaldía en la ficha,
   el reconocimiento y lo que se comparte (antes «Árbol de Fuera del catálogo de colonias»). colOAlc: la colonia o, sin ella, la alcaldía;
   lugarArbol: «Col. X, Alcaldía» o solo la alcaldía. */
const colOAlc = a => COLONIAS[a.col] ? colTxt(a.col) : munNom(a.mun);
const lugarArbol = a => COLONIAS[a.col] ? colTxt(a.col) + ", " + munNom(a.mun) : munNom(a.mun);
/* El ABC del cuidado (aprobado el 9 oct 2026). Sin cantidades hasta que el área técnica las valide.
   v32r (Liber, 29 dic): sin «Avisa si ves», porque no hay canal para avisar (pendiente 15); si un día se define, se recupera del historial. */
const ABC = [
  {l:"A", t:tx("guia.agua_en_secas"), corto:tx("guia.despacio_y_al_pie_una"),
    largo:tx("guia.de_noviembre_a_mayo_riegalo")},
  {l:"B", t:tx("guia.base_que_respira"), corto:tx("guia.su_cajete_sin_basura_cemento"),
    largo:tx("guia.retira_basura_cascajo_heces_y")},
  {l:"C", t:tx("guia.cobija_de_hojas"), corto:tx("guia.deja_su_hojarasca_en_el"),
    largo:tx("guia.las_hojas_que_caen_guardan")},
  {l:"D", t:tx("guia.deja_su_cuerpo_en_paz"), corto:tx("guia.nada_clavado_amarrado_colgado_ni"),
    largo:tx("guia.la_corteza_es_su_piel")},
  {l:"E", t:tx("guia.encuentrate_con_el_y_avisa"), corto:tx("guia.pasa_a_verlo_nota_sus"),
    largo:tx("guia.observalo_en_cada_temporada_y")}];
const NO_HACER = [tx("guia.podarlo_requiere_autorizacion_de_tu"), tx("guia.cementar_o_reducir_su_cajete"), tx("guia.hacerle_jardinera_o_echarle_tierra"), tx("guia.amontonar_hojas_contra_el_tronco"), tx("guia.encalar_o_pintar_el_tronco"), tx("guia.usar_fertilizantes_o_herbicidas"), tx("guia.clavarle_amarrarle_o_colgarle_cosas")];
/* Videos cortos de cuidado (pendiente 22). url:null = aún no grabado: se muestra «Próximamente». Al tener la liga (YouTube o propia), basta con ponerla aquí.
   v32r (Liber, 29 dic): cinco; «Señales de riesgo» está detenido y «Ponle un letrero» se quitó, así que la letra E va sin video. */
const VIDEOS = [
  {id:"riego", letra:"A", t:tx("guia.riego"), d:tx("guia.cuando_y_como_darle_agua"), url:null},
  {id:"residuos", letra:"B", t:tx("guia.retira_los_residuos"), d:tx("guia.su_cajete_limpio_sin_basura"), url:null},
  {id:"acolchado", letra:"C", t:tx("guia.acolchado"), d:tx("guia.sus_hojas_como_cobija_en"), url:null},
  {id:"lastimes", letra:"D", t:tx("guia.no_lo_lastimes"), d:tx("guia.nada_clavado_amarrado_colgado_ni_2"), url:null},
  {id:"conoce", letra:null, t:tx("guia.conoce_tu_arbol"), d:tx("guia.sus_partes_y_como_cambia"), url:null}];
const PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="' + css("--video-sombra") + '"/><path d="M10 8.2v7.6l6-3.8z" fill="#fff"/></svg>';
/* v31b (Liber): en la guía completa cada video va incrustado con su vista previa (miniatura con botón de reproducir). Mientras no exista,
   la miniatura dice «Próximamente» y no se puede reproducir. Con la liga, la miniatura la abre; para verlo dentro de la página hay que
   permitir su sitio en la política de seguridad (pendiente 22). */
function miniVideo(v){ if (!v) return null;
  const c = el(v.url ? "a" : "div", {class:"vid vid-incr" + (v.url ? "" : " pronto"), href:v.url || null, target:v.url ? "_blank" : null, rel:v.url ? "noopener" : null},
    el("span", {class:"vid-mini vid-" + v.id}, el("span", {class:"vid-play"}), v.url ? null : el("small", {texto:tx("guia.proximamente_2")})),
    el("b", {texto:tx("guia.video", {titulo:v.t})}));
  c.querySelector(".vid-play").innerHTML = PLAY; return c; }
/* Videos que no van con una letra del ABC (los de cada letra ya están en su renglón) */
function galeriaVideos(){
  return el("div", {class:"videos"}, el("p", {class:"videos-t"}, el("b", {texto:tx("guia.mas_videos")})),
    el("div", {class:"vid-fila"}, VIDEOS.filter(v => !v.letra).map(v => { const c = miniVideo(v); c.append(el("span", {texto:v.d})); return c; })));
}
const abcCorto = () => el("ol", {}, ABC.map(r => el("li", {}, el("i", {"aria-hidden":"true", texto:r.l}), el("b", {texto:r.t}), el("span", {texto:r.corto}))));
const abcNo = () => el("p", {class:"abc-no"}, el("b", {texto:tx("guia.no_lo_podes")}), tx("guia.la_poda_requiere_autorizacion_de"));
const guiaCompleta = () => [
  el("ol", {class:"abc-largo"}, ABC.map(r => el("li", {}, el("i", {"aria-hidden":"true", texto:r.l}),
    el("div", {}, el("b", {texto:r.t}), el("p", {texto:r.largo}), miniVideo(VIDEOS.find(v => v.letra === r.l)))))),
  el("div", {class:"abc-cols"},
    el("div", {class:"abc-nohacer"}, el("b", {texto:tx("general.aunque_parezca_cuidado_no")}), el("ul", {}, NO_HACER.map(t => el("li", {texto:t}))))),
  galeriaVideos()];
const abcBloque = abierto => el("details", {class:"abc", open:abierto || null}, el("summary", {texto:tx("guia.como_cuidarlo_el_abc_de")}),
  abcCorto(), abcNo(), el("details", {class:"abc-mas"}, el("summary", {texto:tx("guia.ver_la_guia_completa")}), ...guiaCompleta()),
  el("p", {class:"nota", texto:tx("guia.guia_por_validar_con_el")}));
/* v31b (Liber): en la página del árbol adoptado, la guía de cuidado es una sección con título; toda la tarjeta abre la guía completa y el
   enlace se ve como botón (el teclado usa el botón; el toque en cualquier parte de la tarjeta hace lo mismo). */
function guiaCuidado(mini){   /* v32d (C1-03): mini, la vista previa de la guía en miniatura, va junto al título */
  const completa =el("div", {class:"abc guia-completa", id:"guia-completa", hidden:true}, ...guiaCompleta());
  const bt = el("button", {type:"button", class:"btn guia-bt", "aria-expanded":"false", "aria-controls":"guia-completa", texto:tx("guia.ver_la_guia_completa"), onclick:() => {
    const abrir = completa.hidden; completa.hidden = !abrir; bt.setAttribute("aria-expanded", String(abrir));
    bt.textContent = abrir ? tx("guia.ocultar_la_guia_completa") : tx("guia.ver_la_guia_completa"); }});
  const tarjeta = el("div", {class:"abc guia-tarjeta", onclick:e => { if (!e.target.closest("button,a")) bt.click(); }}, abcCorto(), abcNo(), bt);
  return el("section", {class:"guia-cuidado", "aria-labelledby":"t-guia"},
    el("div", {class:"guia-cab"}, mini || null, el("h3", {id:"t-guia", texto:tx("guia.como_cuidarlo_el_abc_de")})), tarjeta, completa,
    el("p", {class:"nota", texto:tx("guia.guia_por_validar_con_el")}));
}
const INDS = [
  {k:"t", n:tx("guia.calor"), u:" °C", min:35, max:60,
   mide:tx("guia.la_temperatura_de_la_superficie"),
   fuente:tx("guia.wri_a_partir_de_imagenes")},
  {k:"a", n:tx("guia.calles_con_arboles"),
   u:" %", min:0, max:100,
   mide:tx("guia.que_parte_de_las_banquetas"),
   fuente:tx("guia.inegi_caracteristicas_del_entorno_urbano")},
  {k:"v", n:tx("general.verdor_de_las_calles"),
   u:" %", min:0, max:100,
   mide:tx("guia.que_parte_de_la_orilla"),
   fuente:tx("guia.sedema_sia_modelo_de_priorizacion")}];

