/* ================= ficha del árbol ================= */
const card = $("card");
card.addEventListener("scroll", () => card.classList.toggle("desplazada", card.scrollTop > 40), {passive:true});
/* Clases del cuerpo para los estilos del celular: con-ficha y ficha-amplia (v28j: con la ficha amplia se esconden los controles del mapa).
   Al abrirse la ficha en el celular se pliega la simbología, que quedaba debajo (v28j). */
new MutationObserver(() => { const b = document.body, abre = !card.hidden && !b.classList.contains("con-ficha");
  b.classList.toggle("con-ficha", !card.hidden); b.classList.toggle("ficha-amplia", !card.hidden && card.classList.contains("amplia"));
  if (abre && esTel() && LEY_ABIERTA){ LEY_ABIERTA = false; leyenda(); } }).observe(card, {attributes:true, attributeFilter:["hidden", "class"]});
/* v28k (Liber: «que la manija se esconda al deslizar o al tocar en todas sus posiciones»): la ficha sigue al dedo; al soltar, hacia abajo
   pasa de amplia a compacta y de compacta a cerrada; hacia arriba, de compacta a amplia; un toque cambia entre compacta y amplia. */
{ let y0 = null, dy = 0, movio = false;
  const amplia = v => { fichaAmplia = v; if (selArb) pintarTarjeta(selArb); };
  card.addEventListener("pointerdown", e => { const g = e.target.closest(".ficha-grip"); if (!esTel() || !g) return; y0 = e.clientY; dy = 0; movio = false; g.setPointerCapture(e.pointerId); });
  card.addEventListener("pointermove", e => { if (y0 === null) return; dy = e.clientY - y0; if (Math.abs(dy) > 8) movio = true;
    if (movio){ card.style.transition = "none"; card.style.transform = "translateY(" + Math.max(0, dy) + "px)"; } });
  const soltar = (e, cancelado) => { if (y0 === null) return; y0 = null; card.style.transition = "transform .18s ease"; card.style.transform = "";
    if (cancelado) return;
    if (!movio){ amplia(!fichaAmplia); return; }
    if (dy > 50){ if (fichaAmplia) amplia(false); else cerrarTarjeta(); }
    else if (dy < -50 && !fichaAmplia) amplia(true); };
  card.addEventListener("pointerup", e => soltar(e, false)); card.addEventListener("pointercancel", e => soltar(e, true));
}
let fichaAmplia = false, CERCA = null;
/* v38 (Liber, 31 dic; probado con una persona, que no vio que podía pedirla): la foto de la calle sale sola y arriba en todas las fichas, también
   en la compacta del celular y en la de «Usar mi ubicación», sin excepción. Reemplaza el toque de v30h y v30j y a B7-01 (v32). El aviso de
   privacidad lo dice (privacidad.google y privacidad.ubicacion). CERCA: {idc, t} del árbol más cercano a la persona (06_panel, cercaDeMi). */
const fotoCalle = a => { const f = embedStreetView(a); return f && el("div", {class:"verlo"}, f, el("p", {class:"nota sv-aviso", texto:tx("ficha.sv_aviso")})); };
function pintarTarjeta(a){
  const g = guardianes(a), est = el("p", {class:"estado", "aria-live":"polite"}), cn = colOAlc(a), mio = PROPIOS.has(a.idc);
  /* v32i (auditoría del 20 oct, C5-01): sin colonia del catálogo, «Árbol en Iztapalapa» (antes «Árbol de Fuera del catálogo de colonias») */
  const titulo = calleVer(a) || (COLONIAS[a.col] ? tx("ficha.arbol_de", {colonia:cn}) : tx("ficha.arbol_en", {alcaldia:cn}));
  const sv = fotoCalle(a);
  const extra = (k, t, icono) => el("button", {type:"button", class:"ficha-link", "data-k":k, "aria-expanded":String(fichaExtra === k), onclick:() => { fichaExtra = fichaExtra === k ? null : k; pintarTarjeta(a);
    const b = card.querySelector('.ficha-link[data-k="' + k + '"]'); if (b) b.focus(); }}, icono, t);   /* v30: el foco se queda en el botón al redibujar la ficha */
  const icoInv = linea("compartir"), icoAbc = linea("hoja");
  if (card.dataset.idc !== a.idc) fichaAmplia = false;
  card.classList.toggle("amplia", fichaAmplia);
  const partes = [el("button", {type:"button", class:"ficha-grip", "aria-expanded":String(fichaAmplia), "aria-label":fichaAmplia ? tx("ficha.ver_menos_de_la_ficha") : tx("ficha.ver_la_foto_de_la"),
      onclick:e => { if (esTel() && e.detail !== 0) return; fichaAmplia = !fichaAmplia; pintarTarjeta(a); }}   /* en el celular, el toque y el deslizón los atiende fichaManija; aquí, el teclado */, el("i", {"aria-hidden":"true"}), el("span", {texto:fichaAmplia ? tx("ficha.ver_menos") : tx("ficha.ver_la_foto_de_la_2")})),
    // Barra fija: al bajar por la ficha aparece una franja con el nombre y la X, y el contenido pasa por debajo (la X ya no se encima).
    el("div", {class:"ficha-barra"}, el("div", {class:"fb-fondo", "aria-hidden":"true"}, el("span", {class:"fb-t", texto:a.pat ? "«" + a.pat.nombre + "»" : titulo})),
      el("button", {type:"button", class:"close", "aria-label":tx("ficha.cerrar_ficha"), onclick:cerrarTarjeta}, linea("x"))),
    a.pat ? el("p", {class:"tipo"}, el("i", {class:"mk mk-pat-" + (g ? "con" : "sin"), "aria-hidden":"true"}), tx("mapa.arbol_patrimonial")) : null,
    a.pat ? el("h2", {class:"num nombre-pat", texto:"«" + a.pat.nombre + "»"}) : el("h2", {class:"num calle-t", texto:titulo}),
    el("p", {class:"sub"}, (a.pat ? a.pat.comun + " · " + (calleVer(a) ? calleVer(a) + " · " : "") : "") + cn)].filter(Boolean);
  if (a.pat) partes.push(el("a", {class:"btn-pat", href:urlPatrimonial(a), target:"_blank", rel:"noopener"}, el("img", {class:"btn-pat-sello", src:EMBLEMA, alt:""}), el("span", {}, el("b", {texto:tx("ficha.ver_su_ficha_de_arbol")}), el("small", {texto:tx("ficha.historia_medidas_y_decreto")})), linea("externa")));
  else if (a.esp) partes.push(el("p", {class:"sub", texto:a.esp + " (" + a.cien + ")"}));
  if (CERCA && CERCA.idc === a.idc) partes.push(el("p", {class:"cerca"}, linea("hoja"), CERCA.t));
  /* v38: la foto, justo bajo el nombre (de v32k a v37, después del botón guinda) */
  const iVerlo = partes.length;
  partes.push(sv || el("a", {class:"btn secondary verlo-link", style:"margin-top:14px", href:urlStreetView(a), target:"_blank", rel:"noopener", texto:tx("ficha.es_este_verlo_en_street")}));
  /* v40 (Liber, 1 ene 2027): una sola frase dice cuántas personas lo cuidan y qué sigue (antes, un renglón de estado arriba y un recuadro con la cifra y
     círculos). Sin el conteo del SIA no hay versión para el público (armar.py), así que nunca se dice «Nadie lo cuida» sin saberlo. */
  const frase = mio ? tx(g > 1 ? "ficha.tu_eres_parte_gracias" : "ficha.tu_lo_cuidas_gracias")
    : g ? (g === 1 ? tx("panel.lo_cuida_1_persona") : tx("panel.lo_cuidan_n", {n:g})) + ". " + tx("ficha.puedes_sumarte") : tx("ficha.nadie_lo_cuida_todavia_puedes");
  if (mio || g || sePuedeCuidar(a)) partes.push(el("p", {class:"ficha-frase", texto:frase}));
  const escrito = bloqueMensajes(a); if (escrito) partes.push(escrito);   /* v36 */
  if (sePuedeCuidar(a)) partes.push(mio
    ? el("button", {type:"button", class:"btn btn-mio", onclick:() => abrirCuidar(a)}, linea("check"), tx("ficha.ver_mi_reconocimiento"))
    : el("button", {type:"button", class:"btn" + (g ? " btn-sumar" : " btn-primero"), texto:(g ? tx("ficha.sumate_yo_tambien_lo_cuido") : tx("ficha.cuidar_este_arbol")), onclick:() => abrirCuidar(a)}));
  else partes.push(el("div", {class:"atn"}, el("b", {texto:tx("ficha.este_arbol_necesita_atencion_especializada")}), el("br"), tx("ficha.su_cuidado_corresponde_al_personal")));
  /* v32i (auditoría del 20 oct, C1-06; Liber, 27 nov): en la ficha compacta del teléfono, «Invitar a alguien» bajo el botón guinda (antes solo
     en la ficha amplia, detrás de «Ver la foto de la calle y más»); abre la ficha amplia con las formas de compartir desplegadas. */
  if (esTel() && !fichaAmplia) partes.push(el("button", {type:"button", class:"btn-txt invitar-rapido", onclick:() => { fichaExtra = "inv"; fichaAmplia = true; pintarTarjeta(a);
    const b = card.querySelector('.ficha-link[data-k="inv"]'); if (b) b.focus(); }}, linea("compartir"), tx("ficha.invitar_a_alguien")));
  partes.push(el("div", {class:"ficha-links"},
    extra("inv", tx("ficha.invitar_a_alguien_a_cuidarlo"), icoInv), fichaExtra === "inv" ? el("div", {class:"desplegado"}, compartir(a, est), est) : null,
    extra("abc", tx("ficha.como_cuidarlo"), icoAbc), fichaExtra === "abc" ? el("div", {class:"desplegado"}, abcBloque(true)) : null),
    el("p", {class:"ficha-num", texto:tx("ficha.numero", {arbol:a.idc})}));   /* v40: al final; en la ficha compacta del celular, dentro de «Ver más» */
  const y = card.scrollTop;
  card.classList.toggle("es-pat", !!a.pat);
  const viejo0 = card.dataset.idc === a.idc && !card.hidden ? card.querySelector(":scope > .verlo") : null;
  const viejo = viejo0 && viejo0.querySelector("iframe") && sv && sv.querySelector("iframe") ? viejo0 : null;
  if (viejo){   // mismo árbol: el Street View no se vuelve a cargar
    while (viejo.previousSibling) viejo.previousSibling.remove();
    while (viejo.nextSibling) viejo.nextSibling.remove();
    viejo.before(...partes.slice(0, iVerlo)); viejo.after(...partes.slice(iVerlo + 1));
  } else card.replaceChildren(...partes);
  card.dataset.idc = a.idc; card.hidden = false;
  if (!fichaExtra && esTel()) card.scrollTop = 0;
  if (fichaExtra){ card.scrollTop = y; requestAnimationFrame(() => { const u = card.querySelector(".desplegado"); if (u) u.scrollIntoView({block:"nearest", behavior:sinMovimiento() ? "auto" : "smooth"}); }); }   /* v32i (B4-05) */
}
function cerrarTarjeta(){ card.hidden = true; const prev = selArb; selArb = null; pintarMapa(); repintarPanel(); marcarHistoria();
  if (esTel() && RESTAURANDO && ARBOL_DESDE_INFO) verInfo();   /* v29: con «atrás», el celular regresa a la lista de donde se eligió el árbol */
  const b = prev && (!esTel() || PANTALLA === "info") ? [...document.querySelectorAll(".lista button")].find(x => x.dataset.idc === prev.idc) : null;
  if (b) b.focus(); else if (esTel() && PANTALLA === "mapa") $("ver-info").focus({preventScroll:true}); else enfocarTitulo(); }   /* v30: si el árbol no está en la lista, el foco va al título */
card.addEventListener("keydown", e => { if (e.key === "Escape" && !card.hidden){ e.stopPropagation(); cerrarTarjeta(); } });   // la ficha es un diálogo: Escape la cierra
/* ===== v28i: turnos, historial y anuncios =====
   TURNO sube con cada elección (alcaldía, colonia, árbol). Lo que llega tarde (ubicación, ligas, «Mis árboles», «Para probar», un
   patrimonial tocado) revisa que nadie haya elegido otra cosa mientras; si sí, no pisa lo que la persona eligió. */
const nuevoTurno = () => { TURNO++; quitarError(); };
let TURNO = 0, RESTAURANDO = false, ATRAS_PROPIO = false, HISTORIA_PAUSA = false;
const hashDe = () => selArb ? "#arbol-" + selArb.idc : selCol !== null ? (calleAbierta || CALLE_LIGA ? "#calle-" + selCol + "-" + (calleAbierta ? claveCalle(calleAbierta) : CALLE_LIGA.clave) : "#colonia-" + selCol) : selAlc !== null ? "#alcaldia-" + selAlc : "";
/* Historial: cada lugar elegido deja una entrada, así «atrás» cierra la ficha, luego la colonia y luego la alcaldía (antes sacaba del
   sitio), y la dirección se puede compartir. De un árbol a otro se reemplaza la entrada; cerrar la ficha regresa a la entrada anterior. */
function marcarHistoria(){
  if (RESTAURANDO || HISTORIA_PAUSA) return;   /* v30: HISTORIA_PAUSA, mientras elegirArbol cambia de colonia por dentro (una sola entrada) */
  const nuevo = hashDe(), actual = location.hash, st = history.state || {};
  if (nuevo === actual) return;
  const url = location.pathname + location.search + nuevo;
  if (nuevo.startsWith("#arbol-") && actual.startsWith("#arbol-")) history.replaceState({prev:st.prev ?? null}, "", url);
  else if (st.prev === nuevo){ ATRAS_PROPIO = true; history.back(); }   /* v29: este «atrás» es del sitio, no de la persona */
  /* v40: al cerrar la ficha de un árbol que no se eligió desde su calle (por ubicación, liga o «Elige un árbol…»), «atrás» va de la calle a la colonia */
  else if (actual.startsWith("#arbol-") && nuevo.startsWith("#calle-")){ const col = "#colonia-" + selCol;
    if (st.prev !== col && !String(st.prev).startsWith("#calle-" + selCol + "-")){ history.replaceState({prev:st.prev ?? null}, "", location.pathname + location.search + col); history.pushState({prev:col}, "", url); }
    else history.replaceState({prev:st.prev}, "", url); }
  else history.pushState({prev:actual}, "", url);
}
function aplicarHash(h, op = {}){
  const [ruta, ...resto] = h.replace(/^#/, "").split("-"), param = resto.join("-"), t0 = TURNO;
  RESTAURANDO = true;
  try {
    if (ruta === "colonia" && /^\d+$/.test(param) && COLONIAS[colQueda(+param)]){ const i = colQueda(+param); elegirColonia(i, {volar:op.volar !== false && (i !== selCol || (!!calleAbierta && !selArb)), limpiar:true}); }
    /* v40: la calle de una colonia. Si ya es la que se ve (se regresa de un árbol), se queda como estaba, con su cuadra */
    else if (ruta === "calle" && /^[0-9]+-./.test(param) && COLONIAS[colQueda(parseInt(param, 10))]){ const i = colQueda(parseInt(param, 10)), clave = param.slice(param.indexOf("-") + 1), misma = i === selCol && calleAbierta && claveCalle(calleAbierta) === clave;
      elegirColonia(i, {volar:!misma, limpiar:!misma}); if (!misma){ CALLE_LIGA = {clave}; vistaColonia(); } }
    else if (ruta === "alcaldia" && ALC.some(a => a.cve === param)) elegirAlcaldia(param, {volar:op.volar !== false && (param !== selAlc || selCol !== null)});   /* v30: también de colonia a su alcaldía */
    else if (ruta === "arbol"){
      /* v32c (auditoría del 20 oct, D4-01): mientras llega, la página dice que el árbol viene (antes se veía el inicio, sin aviso, unos 20 s
         con 4G lenta); y las calles se piden cuando ya están los árboles de su alcaldía (soltarCalles, 02_datos.js) */
      aviso(tx(op.inicio ? "carga.abriendo_arbol_compartido" : "carga.abriendo_arbol"), "espera");
      const quitarEspera = () => { if ($("aviso").classList.contains("t-espera")) $("aviso").hidden = true; };
      buscarIdc(param).then(a => { (a ? cargarAlcaldia(a.mun).catch(() => {}) : Promise.resolve()).then(soltarCalles);
        if (t0 !== TURNO){ quitarEspera(); return; } RESTAURANDO = true;
        try { if (a){ quitarEspera(); elegirArbol(a, {volar:true}); } else if (a === null) aviso(tx("general.arbol_no_encontrado", {arbol:param}), "error");
          else { quitarEspera(); LIGA_FALLIDA = {idc:param, turno:TURNO}; if (selAlc === null) vistaInicio(); } } finally { RESTAURANDO = false; } });   /* v32 (B5-04): sin internet, «Volver a intentar» en el panel */
    }
    /* v33c (B5-08): una liga cortada lo dice (antes abría el inicio sin decir nada, y «#colonia-» abría la primera colonia de la lista) */
    else if (ruta === "colonia" || ruta === "alcaldia" || ruta === "calle") aviso(tx("general.lugar_no_encontrado"), "error");
    else if (!ruta && (selAlc !== null || selArb)) inicio();
  } finally { RESTAURANDO = false; }
  // una liga con el número viejo de una colonia unida queda con el de la que quedó
  if (ruta !== "arbol" && location.hash !== hashDe()) history.replaceState(history.state, "", location.pathname + location.search + hashDe());
}
addEventListener("popstate", () => { const propio = ATRAS_PROPIO; ATRAS_PROPIO = false;
  /* v30 (auditoría): el «atrás» que usa el sitio para limpiar la dirección no se vuelve a aplicar: si mientras tanto se eligió otra cosa
     (un árbol de otra colonia), aplicarlo cerraba la ficha recién abierta. Solo se acomoda la dirección. */
  if (propio){ if (ESPERA_ATRAS){ const r = ESPERA_ATRAS; ESPERA_ATRAS = null; r(); return; }   /* v32: se cerró una ventana con la X o Escape */
    if (location.hash !== hashDe()) marcarHistoria(); return; }
  /* v30: «atrás» con una ventana abierta (cuidar, reconocimiento, «Mis árboles», «Cómo funciona») cierra la ventana y deja todo lo demás.
     v32: cierra la de arriba; su entrada ya salió del historial. */
  if (VENTANAS.length){ cerrarModal(VENTANAS[VENTANAS.length - 1].m, {sinHistoria:true});
    if (location.hash !== hashDe()) history.pushState({prev:location.hash}, "", location.pathname + location.search + hashDe()); return; }
  if (history.state && history.state.ventana){ ATRAS_PROPIO = true; history.back(); return; }   /* v32: «adelante» a la entrada de una ventana ya cerrada: se salta */
  if (location.hash !== hashDe()) aplicarHash(location.hash);
  /* v29: el «atrás» de la persona desde un árbol elegido en la lista regresa a la lista; cerrar la ficha (X o deslizar) se queda en el mapa */
  if (esTel() && ARBOL_DESDE_INFO && !selArb && !location.hash.startsWith("#arbol-")){ ARBOL_DESDE_INFO = false; verInfo({foco:true}); } });   /* v29: «atrás» desde un árbol elegido en la lista regresa a la lista */
function anunciar(t){ const a = $("anuncio"); if (a){ a.textContent = ""; requestAnimationFrame(() => { a.textContent = t; }); } }   // para lectores de pantalla: lo que cambió por el mapa o el buscador
function enfocarTitulo(){ const h = answer.querySelector(".cab h2"); if (h){ h.setAttribute("tabindex", "-1"); h.focus({preventScroll:true}); } }

/* ================= acciones principales ================= */
function inicio(){ elegirAlcaldia(null); }
function elegirAlcaldia(cve, op = {}){
  nuevoTurno();
  selAlc = cve || null; selCol = null; selArb = null; card.hidden = true; verCols = false;
  olvidarCalle(); ASI_ABIERTO = false;   // lo de la colonia anterior ya no aplica
  if (selAlc) cargarAlcaldia(selAlc).then(() => { if (selAlc === cve){ mapsum(); pintarMapa(); repintarPanel(); } }, e => { aviso(e.message, "error"); if (selAlc === cve) mapsum(); });
  $("omni").value = ""; $("omni-clear").hidden = true;
  migas(); mapsum(); selAlc ? vistaAlcaldia() : vistaInicio(); pintarMapa();
  if (op.volar !== false) volar(selAlc ? bbox(ALC.find(a => a.cve === selAlc).polys) : CITY, selAlc ? padMapa() : padCiudad());
  $("panel-body").scrollTop = 0;
  marcarHistoria(); anunciar(selAlc ? tx("anuncio.alcaldia", {alcaldia:munNom(selAlc), n:fmt.format(nAlc(selAlc))}) : tx("anuncio.ciudad"));
  if (op.foco) enfocarTitulo();
}
function elegirColonia(i, op = {}){
  nuevoTurno();
  // Otra colonia, o la misma elegida otra vez desde el buscador («limpiar»): se borra lo de antes (calle, cuadra, filtro, árbol de arriba).
  if (selCol !== i || op.limpiar){ olvidarCalle(); }
  if (selCol !== i) ASI_ABIERTO = false;
  const enBuscador = $("omni").closest(".query").contains(document.activeElement);   /* v40: el buscador se esconde: el foco pasa al título */
  selCol = i; selArb = null; card.hidden = true; selAlc = COLONIAS[i].m;
  if (!ARB_ALC.has(selAlc)) cargarAlcaldia(selAlc).then(() => { if (selCol === i){ mapsum(); pintarMapa(); repintarPanel(); } }, e => { aviso(e.message, "error"); if (selCol === i){ mapsum(); repintarPanel(); } });
  $("omni").value = COLONIAS[i].n; $("omni-clear").hidden = false;
  migas(); mapsum(); vistaColonia(); pintarMapa();
  if (op.volar) volar(bbox(COL_GEO.get(i)), padMapa(), Z_ARB + .3);   // como el mapa de Nueva York: al elegir colonia, se acerca hasta ver sus árboles
  $("panel-body").scrollTop = 0;
  marcarHistoria(); anunciar(tx("anuncio.colonia", {colonia:colTxt(i), alcaldia:munNom(COLONIAS[i].m), arboles:nArb(nCol(i))}));
  if (op.foco || enBuscador) enfocarTitulo();
}
/* Abre en el panel la cuadra del árbol dentro de su calle (calleAbierta). Sin calles cargadas todavía, la calle queda sin cuadras. */
function abrirCuadraDe(a){
  const k = calleAbierta, cs = cuadrasDe(k, arbolesDe(a.col).filter(x => calleTexto(x) === k)), c = cs && cs.find(x => x.arbs.includes(a));
  cuadraAbierta = c ? k + "|" + c.clave : null;
  if (c){ const i = c.arbs.indexOf(a); if (i >= nCalle) nCalle = Math.ceil((i + 1) / 40) * 40; }
}
const verArbolEnLista = () => requestAnimationFrame(() => { const b = document.querySelector('.lista button[aria-pressed="true"]'), c = answer.querySelector(".cuadra-t[aria-current]"); if (b) b.scrollIntoView({block:"center"}); else if (c) c.scrollIntoView({block:"nearest"}); });
/* El hueco del mapa que deja la ficha compacta: el árbol va junto a los controles (a la izquierda está la tarjeta del lugar, cuyo ancho cambia
   mientras cargan los árboles) y, si la franja es baja, pegado a la ficha. */
function verSobreFicha(a, zoom){
  const m = mapEl.getBoundingClientRect(), libre = card.getBoundingClientRect().top - m.top, t = document.querySelector(".toolbar").getBoundingClientRect(), izq = t.width ? t.left - m.left : m.width - 10;
  const x = izq - 38, y = libre < 120 ? Math.max(20, libre - 20) : libre / 2, v = {...vista, width:m.width, height:m.height};
  const en = zoom === null ? new WebMercatorViewport(v).project([a.lng, a.lat]) : null;
  if (en && en[1] > 20 && en[1] < libre - 24 && en[0] > 16 && en[0] < izq - 8) return;
  const z = zoom === null ? vista.zoom : zoom, c = new WebMercatorViewport({...v, longitude:a.lng, latitude:a.lat, zoom:z}).unproject([m.width - x, m.height - y]), r = sinMovimiento();
  irA({...vista, longitude:c[0], latitude:c[1], zoom:z, transitionDuration:r ? 0 : 800, transitionInterpolator:r ? undefined : new FlyToInterpolator()}); if (r) alSaltar();
}
function elegirArbol(a, op = {}){
  HISTORIA_PAUSA = true;   /* v30: una sola entrada en el historial (la del árbol), aunque cambie de colonia */
  try {
    if (a.col >= 0 && a.col !== selCol) elegirColonia(a.col);
    // Fuera del catálogo de colonias (4.5 % de los árboles): el panel muestra su alcaldía (antes se quedaba en la colonia anterior).
    else if (a.col < 0 && (selCol !== null || selAlc !== a.mun)) elegirAlcaldia(a.mun, {volar:false});
  } finally { HISTORIA_PAUSA = false; }
  nuevoTurno();
  if (!op.desdeLista) ARRIBA = a;   // llegó por ubicación, mapa, liga o «Mis árboles»: va primero en su lista (después de cambiar de colonia, que lo borra)
  if (selArb !== a) fichaExtra = null; selArb = a;
  if (CERCA && CERCA.idc !== a.idc) CERCA = null;   /* v30: «el más cercano» solo para el árbol que se encontró con la ubicación */
  if (a.col >= 0){   // el panel abre la calle y la cuadra del árbol elegido (en el mapa, por ubicación o desde la lista)
    const k = grupoCalle(a); filtroCalle = ""; calleAuto = false; CALLE_LIGA = null; AL_MAPA = false;
    if (!op.desdeLista) LISTA_ABIERTA = sinMapaAhora();   /* v40: la lista llega cerrada; si se eligió en ella, se queda abierta */
    if (calleAbierta !== k) $("panel-body").scrollTop = 0;
    calleAbierta = k; if (a.calle) abrirCuadraDe(a); else cuadraAbierta = null;   /* v30: también sin calle (antes se quedaba abierta otra calle) */
  }
  pintarTarjeta(a); repintarPanel(); pintarMapa(); verArbolEnLista();
  /* v32f (B1-02): con el teléfono acostado la ficha va a la derecha (estilos.css): el árbol se centra a la izquierda de la ficha y de los botones */
  const acostado = esTel() && matchMedia("(max-height:500px)").matches;
  /* v38: con la foto, la ficha compacta del celular es más alta: el árbol se pone en lo que queda libre del mapa. Si ya estaba cerca, solo se
     mueve cuando la ficha lo taparía. */
  const tel = esTel() && !acostado;
  if (op.volar && !tel){ const d = .0012; volar([a.lng - d, a.lat - d, a.lng + d, a.lat + d], acostado ? {top:30, left:20, right:Math.round(Math.min(400, innerWidth * .52)) + 70, bottom:30} : {top:60, left:60, right:400, bottom:60}, Z_TOQUE + .3); }   // siempre lo bastante cerca para tocar los árboles vecinos los arbolitos
  if (esTel()){ if (PANTALLA === "info") ARBOL_DESDE_INFO = true; else if (!RESTAURANDO) ARBOL_DESDE_INFO = false; verMapa(); }   /* v29: el árbol se ve en el mapa */
  if (tel && HAY_MAPA) verSobreFicha(a, op.volar ? Z_TOQUE + .3 : null);
  const h = card.querySelector("h2"); h.setAttribute("tabindex", "-1"); h.focus({preventScroll:true});
  marcarHistoria();
}

