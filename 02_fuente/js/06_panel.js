/* ================= panel ================= */
const answer = $("answer");   /* v30e: sin la barra de abajo «Ver los árboles en el mapa» (repetía «Ver el mapa») */
const coloniasDe = cve => COLONIAS.map((c, i) => c && c.m === cve ? i : null).filter(i => i !== null).sort((x, y) => COLONIAS[x].n.localeCompare(COLONIAS[y].n, "es"));
function mapsum(){
  const s = $("mapsum");
  if (selCol === null && selAlc === null){ s.replaceChildren(el("b", {texto:tx("general.ciudad_de_mexico")}), el("small", {texto:tx("panel.toca_tu_alcaldia_en_el")})); return; }
  const cargando = !ARB_ALC.has(selAlc) && !FALLO_ALC.has(selAlc) ? tx("panel.cargando_sus_arboles") : "";
  /* v32i (auditoría del 20 oct, B2-02; Liber, 27 nov): si parte de los árboles de la alcaldía no cae en ninguna de sus colonias, se dice cuántos
     sí («124,141 árboles; 113,645 en sus 238 colonias»; antes «124,141 árboles en 238 colonias», como si todos estuvieran en ellas) */
  if (selCol === null){ const cols = coloniasDe(selAlc), n = nAlc(selAlc), enCols = cols.reduce((s, i) => s + nCol(i), 0);
    const res = enCols < n ? tx("panel.alcaldia_resumen_parte", {n:fmt.format(n), en:fmt.format(enCols), colonias:fmt.format(cols.length)}) : tx("panel.alcaldia_resumen", {n:fmt.format(n), colonias:fmt.format(cols.length)});
    s.replaceChildren(el("b", {texto:munNom(selAlc)}), el("small", {texto:res + cargando})); return; }
  /* v40: solo el nombre (de la calle o de la colonia); con una calle y sin árbol elegido, qué hacer. Mientras cargan los árboles o si no hay, se dice. */
  const dice = cargando ? tx("panel.cargando_arboles_de", {alcaldia:munNom(selAlc)}) : !nCol(selCol) ? tx("panel.sin_arboles_registrados") : calleAbierta && !selArb ? tx("mapa.toca_un_arbol") : "";
  s.replaceChildren(el("b", {texto:calleAbierta || colTxt(selCol)}), ...(dice ? [el("small", {texto:dice})] : []));
}
function migas(){
  const n = $("crumb"), q = n.parentElement;
  /* v40 (Liber, 1 ene 2027): con una colonia elegida, en lugar del buscador y la ruta va la liga «Buscar en otro lugar» (vistaColonia) */
  q.hidden = selCol !== null;
  q.classList.toggle("plegada", selAlc !== null);   /* v32p (crítica del 8 dic, punto 8): en el celular la entrada se pliega a un renglón */
  n.hidden = selAlc === null || selCol !== null;
  if (!n.hidden) n.replaceChildren(el("button", {type:"button", texto:tx("general.ciudad_de_mexico"), onclick:otroLugar}));   /* v30f: solo los niveles de arriba */
}
function otroLugar(){ inicio(); $("omni").focus(); }
/* solo-prueba: casos para probar, en el control «Para probar» del mapa o, sin mapa, al final del panel de inicio */
function casosPrueba(alElegir){
  const listo = () => { if (alElegir) alElegir(); };
  return [[["MIH-029-01545", tx("panel.arbol_que_cuidan_5_personas"), tx("panel.polanco_avenida_horacio")], ["MIH-029-01535", tx("panel.arbol_que_espera_quien_lo"), tx("panel.polanco_avenida_horacio")],
     ["MIH-029-01536", tx("panel.arbol_que_tu_ya_cuidas"), tx("panel.abre_tu_reconocimiento_y_descarga")], ["25-MIH-TAX-19405GIMNO-0001", tx("panel.arbol_patrimonial_que_cuidan_4"), tx("panel.miguel_hidalgo")],
     ["25-CUH-TAX-19405GIMNO-0002", tx("panel.arbol_patrimonial_que_espera_quien"), tx("panel.jardin_san_fernando_cuauhtemoc")]].map(([idc, t, d]) =>
      el("button", {type:"button", class:"fila-btn", onclick:() => { listo(); const t0 = TURNO; buscarIdc(idc).then(a => { if (t0 !== TURNO) return; if (a) elegirArbol(a, {volar:true}); else if (a === null) aviso(tx("general.arbol_no_encontrado", {arbol:idc}), "error"); }); }},
        el("b", {texto:t}), el("small", {texto:d}), el("span", {class:"k", texto:tx("panel.ver")}))),
    el("button", {type:"button", class:"fila-btn", onclick:() => { listo(); elegirColonia(1583, {volar:true}); }}, el("b", {texto:tx("panel.prueba_una_colonia", {colonia:COLONIAS[1583].n})}), el("small", {texto:munNom(COLONIAS[1583].m)}), el("span", {class:"k", texto:tx("panel.ver")})),
    C.SIMULAR_GUARDIANES ? el("p", {class:"nota", texto:tx("panel.las_personas_guardianas_de_esta")}) : null].flat().filter(Boolean);
}
/* v30g: control «Para probar» sobre el mapa: un botón junto a la tarjeta del lugar que abre la lista de casos. Se cierra al elegir uno,
   con Escape, con un toque fuera o con el mismo botón. En producción no existe (index.html lo marca solo-prueba). */
(() => { const caja = $("probar"); if (!caja) return;
  if (C.MODO !== "prueba" || !HAY_MAPA || SESION){ caja.hidden = true; return; }   /* v32d: tampoco en la sesión de prueba con personas */
  const btn = $("probar-btn"), menu = $("probar-menu");
  const abrir = si => { menu.hidden = !si; btn.setAttribute("aria-expanded", String(si)); caja.parentElement.classList.toggle("con-menu", si);   /* encima de los botones del mapa */ if (si){ menu.replaceChildren(...casosPrueba(() => abrir(false))); const b = menu.querySelector("button"); if (b) b.focus(); } };
  btn.onclick = () => abrir(menu.hidden);
  menu.addEventListener("keydown", e => { if (e.key === "Escape"){ e.stopPropagation(); abrir(false); btn.focus(); } });
  document.addEventListener("pointerdown", e => { if (!menu.hidden && !caja.contains(e.target)) abrir(false); }, true);
})();
/* /solo-prueba */
/* v32 (auditoría del 20 oct, B5-04): la liga de un árbol cuya alcaldía no se pudo descargar (sin internet) deja en el inicio un recuadro con
   «Volver a intentar» que repite la liga (antes, un aviso de 10 s y nada más). Se va en cuanto la persona elige otra cosa (TURNO). */
let LIGA_FALLIDA = null;
/* v40 (Liber, 1 ene 2027): una sola acción principal por pantalla. El lema, «Usar mi ubicación» y el buscador están en index.html; aquí, el total de
   la ciudad en un renglón y dos ligas. Los pasos y las fuentes están en «Cómo funciona»; la nube, después de cuidar. index.html trae lo mismo
   desde el principio, para que nada brinque al cargar. */
function vistaInicio(){
  const liga = LIGA_FALLIDA && LIGA_FALLIDA.turno === TURNO ? LIGA_FALLIDA.idc : null;
  /* v32f: replaceChildren escribe «null» si recibe null (el() sí lo salta): desde v32 el inicio decía «null» debajo del buscador */
  answer.replaceChildren(
    ...(liga ? [el("div", {class:"recuadro liga-fallida", role:"alert"}, el("p", {texto:tx("panel.liga_sin_conexion")}),
      el("button", {type:"button", class:"btn secondary", texto:tx("panel.volver_a_intentar"), onclick:() => { LIGA_FALLIDA = null; vistaInicio(); aplicarHash("#arbol-" + liga); }}))] : []),
    el("p", {class:"total-ciudad", texto:tx("panel.inicio_total", {arboles:fmt.format(TOTAL)})}),
    /* solo-prueba: v30g, «Para probar» es un control del mapa (Liber); aquí solo queda si el navegador no puede mostrar el mapa */
    ...(C.MODO !== "prueba" || SESION || (HAY_MAPA && $("probar")) ? [] : [el("div", {class:"grupo"}, el("p", {class:"sec-tit", texto:tx("panel.para_probar")}), casosPrueba())]),
    /* /solo-prueba */
    el("p", {class:"ligas-inicio"}, el("button", {type:"button", class:"btn-txt", texto:tx("general.como_funciona"), onclick:() => abrirModal($("m-info"))}),
      el("button", {type:"button", class:"btn-txt", texto:tx("general.aviso_de_privacidad"), onclick:() => abrirPrivacidad()})));
}
/* ===== Panel G3: cada dato es una barra con la raya del promedio de la ciudad =====
   v38 (Liber, 31 dic): se cuenta cómo está cada lugar, sin lugares ni «más que» o «menos que» otros. */
function cabecera(titulo, sub, n, frase){
  return el("div", {class:"cab"},
    el("div", {class:"scope-head"}, el("h2", {texto:titulo}), sub ? el("p", {texto:sub}) : null, frase ? el("p", {class:"cab-frase", texto:frase}) : null),
    n ? el("div", {class:"cab-n"}, el("b", {texto:fmt.format(n)}), el("span", {texto:n === 1 ? tx("panel.arbol") : tx("panel.arboles")})) : null);   /* v30h: sin «0 árboles» */
}
let ASI_ABIERTO = false;
function bloqueComparar(x, esCol){
  const p = PROM, filas = [];
  const fila = (titulo, valor, color, pct, pctCiudad, frase, tinta) => el("div", {class:"comp-fila", style:"--c:" + color + ";--ct:" + (tinta || color)},
    el("div", {class:"t"}, el("b", {texto:titulo}), el("strong", {texto:valor})),
    el("div", {class:"comp-barra", role:"img", "aria-label":titulo + ": " + valor + ". " + frase},
      el("i", {style:"width:" + Math.max(2, Math.min(100, pct)) + "%"}), el("s", {style:"left:calc(" + Math.max(0, Math.min(100, pctCiudad)) + "% - 1px)"})),
    el("p", {texto:frase}));
  if (x.v != null) filas.push(fila(tx("general.verdor_de_las_calles"), fmt0.format(x.v) + " %", "var(--hoja)", x.v, p.v,
    tx("panel.verdor_dato", {v:fmt0.format(x.v), ciudad:fmt0.format(p.v)})));
  if (x.t != null){
    const d = Math.round((x.t - p.t) * 10) / 10, pos = v => (v - 35) / 25 * 100;
    const color = d <= -1 ? "var(--calor-fresco)" : d >= 1 ? "var(--calor-caliente)" : "var(--calor-igual)", tinta = d <= -1 ? "var(--calor-ink)" : d >= 1 ? "var(--calor-caliente-ink)" : "var(--calor-igual-ink)";
    filas.push(fila(tx("panel.calor_del_suelo"), fmt1.format(x.t) + "°", color, pos(x.t), pos(p.t),
      tx("panel.calor_dato", {t:fmt1.format(p.t)}), tinta));
  }
  if (x.a != null) filas.push(fila(tx("panel.banqueta_con_arboles"), fmt0.format(x.a) + " %", "var(--arbol)", x.a, p.a,
    tx("panel.banqueta", {a:fmt0.format(x.a), ciudad:fmt0.format(p.a)}), "var(--hoja)"));
  /* v40: llega cerrado y se queda como lo dejó la persona mientras no cambie de lugar */
  return el("details", {class:"condicion renglon", open:ASI_ABIERTO, ontoggle:e => { if (e.target === e.currentTarget) ASI_ABIERTO = e.currentTarget.open; }},
    el("summary", {"data-foco":"asi"}, el("h3", {texto:esCol ? tx("panel.tu_colonia_frente_a_la") : tx("panel.la_alcaldia_frente_a_la")})),
    el("div", {class:"comp"}, el("p", {class:"comp-ley"}, el("span", {}, el("i", {class:"comp-ley-barra"}), esCol ? tx("panel.tu_colonia") : tx("panel.la_alcaldia")), el("span", {}, el("i", {class:"comp-ley-raya"}), tx("panel.promedio_de_la_ciudad"))), filas),
    el("details", {class:"que-mide"}, el("summary", {texto:tx("panel.que_mide_cada_dato")}),
      INDS.map(ind => el("div", {}, el("p", {}, el("b", {texto:ind.n + ". "}), ind.mide), el("p", {class:"nota", texto:tx("panel.fuente", {fuente:ind.fuente})})))));
}
/* ===== Mejora 7: el árbol que espera guardián más cerca de ti ===== */
function arbolLibreCerca(pt){
  const dist = a => Math.hypot((a.lng - pt[0]) * 105000, (a.lat - pt[1]) * 110700);
  for (const r of [.0015, .005, .02]){   // ~150 m, ~500 m y ~2 km: se queda con el más cercano del primer radio que tenga alguno
    const b = [pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r]; let mejor = null, dm = Infinity;
    for (const arr of ARB_ALC.values()) for (const a of enCeldas(arr, b)){
      if (guardianes(a) > 0 || !sePuedeCuidar(a)) continue; const d = dist(a); if (d < dm){ dm = d; mejor = a; } }
    if (mejor) return [mejor, dm];
  }
  return [null, 0];
}
/* v28i: un solo comportamiento para los dos botones de ubicación (el del panel y el del mapa); no se encima una búsqueda con otra; si la
   persona elige otra cosa mientras llega la ubicación, el resultado no la pisa (TURNO); y se cargan también las alcaldías a menos de
   ~500 m (cerca de un límite, el árbol más cercano puede estar en la de al lado). */
let UBICANDO = false;
/* v32g (auditoría del 20 oct, D4-02): «temprana» es la ubicación que pronto.js ya pidió porque la persona tocó el botón antes de que
   terminara de cargar la página; se sigue con ella en lugar de pedirla otra vez (el botón ya está marcado como ocupado). */
function cercaDeMi(boton, temprana){
  if (!navigator.geolocation) return aviso(tx("general.este_navegador_no_puede_ubicarte"), "error", null, true);
  if (UBICANDO) return; UBICANDO = true; const t0 = TURNO, texto0 = $("omni").value;
  /* Sin «largo» (ya se tiene la ubicación) solo cambia el botón y se quita el aviso: el resultado llega en un instante (decisión de Liber, 11 oct). */
  const paso = (corto, largo) => { if (boton) boton.replaceChildren(el("span", {class:"girando", "aria-hidden":"true"}), corto); if (largo) aviso(largo, "espera"); else $("aviso").hidden = true; };
  /* v32d (C2-02, FRM-37): ocupado con aria-disabled y no disabled (un botón desactivado suelta el foco); UBICANDO ya evita la segunda búsqueda */
  if (boton){ boton.setAttribute("aria-disabled", "true"); boton.setAttribute("aria-busy", "true"); if (!temprana || !boton.dataset.h) boton.dataset.h = boton.innerHTML; }
  paso(tx("panel.buscando_tu_ubicacion"), tx("panel.buscando_tu_ubicacion_puede_tardar"));
  const fin = () => { clearTimeout(limite); UBICANDO = false; if (boton){ boton.removeAttribute("aria-disabled"); boton.removeAttribute("aria-busy"); boton.innerHTML = boton.dataset.h; } };
  /* v30 (auditoría): escribir en el buscador mientras tanto también es «otra cosa» (antes la ubicación borraba lo escrito) */
  const otraCosa = () => { if (TURNO === t0 && $("omni").value === texto0) return false; fin(); if ($("aviso").classList.contains("t-espera")) $("aviso").hidden = true; return true; };
  /* v30: si el navegador nunca responde (la persona no contesta el permiso), a los 25 s se sueltan los botones. v32r (B6-03): y se dice que la
     ubicación no llegó, con «Volver a intentar» (antes el aviso se iba sin explicar). Si ya llegó y lo que tarda son los árboles, solo se sueltan. */
  let respondio = false;
  const reintentar = {t:tx("panel.volver_a_intentar"), f:() => cercaDeMi(boton)};
  const limite = setTimeout(() => { if (!UBICANDO || otraCosa()) return; fin();
    if (respondio){ if ($("aviso").classList.contains("t-espera")) $("aviso").hidden = true; } else aviso(tx("general.ubicacion_no_llego"), "error", reintentar, true); }, 25000);
  const llega = async p => {
    respondio = true; if (otraCosa()) return;
    miPos = [p.coords.longitude, p.coords.latitude]; const c = coloniaEn(miPos);
    if (c === null){ fin(); aviso(tx("general.tu_ubicacion_esta_fuera_de"), "guia"); pintarMapa(); return; }
    /* v32i (auditoría del 20 oct, B6-01): con más de 150 m de margen la ubicación no sirve para decir «a unos 10 m» de un árbol (con 5 km lo decía):
       se muestra la colonia donde parece estar la persona y se avisa que es aproximada */
    if (p.coords.accuracy > 150){ fin(); limpiarBusqueda(); elegirColonia(c, {volar:true}); aviso(tx("panel.ubicacion_aproximada", {d:distTxt(p.coords.accuracy)}), "guia"); return; }
    paso(tx("panel.buscando_el_arbol_mas_cercano"));
    const r = .005, propia = COLONIAS[c].m, vecinas = ALC.map(A => A.cve).filter(k => { const b = ALC_BB.get(k); return k !== propia && b[0] < miPos[0] + r && b[2] > miPos[0] - r && b[1] < miPos[1] + r && b[3] > miPos[1] - r; });
    try { await Promise.all([cargarAlcaldia(propia), ...vecinas.map(k => cargarAlcaldia(k).catch(() => null))]); } catch (e){ if (otraCosa()) return; fin(); aviso(e.message, "error", null, true); return; }
    await new Promise(r => setTimeout(r, 30));
    if (otraCosa()) return;
    const [a, d] = arbolLibreCerca(miPos); fin();
    limpiarBusqueda();
    // "Cerca" es lo que se camina en unos minutos: hasta 500 m. Más lejos ya no es tu árbol de todos los días.
    if (!a){ elegirColonia(c, {volar:true}); aviso(tx("panel.cerca_de_ti_no_hay"), "guia"); return; }
    /* v29 (Liber: el aviso flotante estorbaba): la distancia va en la ficha, debajo del nombre; los lectores de pantalla la oyen igual */
    const m = Math.max(10, Math.round(d / 10) * 10), min = Math.max(1, Math.round(d / 80));
    const verlo = () => { CERCA = {idc:a.idc, t:tx(d > 120 ? "ficha.cerca_minutos" : "ficha.cerca", {m:fmt.format(m), min})};
      elegirArbol(a, {volar:true});   // cambia solo de colonia (o, fuera del catálogo, a su alcaldía)
      anunciar(CERCA.t); };
    /* v32b (auditoría del 20 oct, C1-01): a más de 500 m se muestra la colonia de la persona y el aviso ofrece «Verlo» (antes decía la
       distancia y dejaba la colonia, muchas veces sin árboles) */
    if (d > 500){ elegirColonia(c, {volar:true}); aviso(tx("panel.ubicacion_lejos", {d:distTxt(d)}), "guia", {t:tx("panel.verlo"), f:verlo}); return; }
    verlo();
  };
  /* v32b (C2-04 del revisor 3): se queda con «Volver a intentar». v32i (auditoría del 20 oct, B6-02): si la ubicación tardó o no está disponible
     (códigos 2 y 3), el aviso ya no culpa al permiso; solo el código 1 es un permiso negado */
  const falla = er => { if (otraCosa()) return; fin(); aviso(tx(er && er.code > 1 ? "general.ubicacion_no_llego" : "general.no_pudimos_usar_tu_ubicacion"), "error", reintentar, true); };
  if (temprana) return temprana.promesa.then(() => temprana.pos ? llega(temprana.pos) : falla(temprana.error));   /* termina cuando ya llegaron los árboles (99_arranque.js suelta las calles) */
  else navigator.geolocation.getCurrentPosition(llega, falla, {timeout:12000, maximumAge:120000, enableHighAccuracy:false});   /* v30: si ya se eligió otra cosa, se quita el aviso de espera */
}
function vistaAlcaldia(){
  const cols = coloniasDe(selAlc), vis = verCols ? cols : cols.slice(0, 15);
  answer.replaceChildren(
    cabecera(munNom(selAlc), cols.length === 1 ? tx("panel.una_colonia") : tx("panel.n_colonias", {n:fmt.format(cols.length)}), nAlc(selAlc)),
    el("h3", {class:"sec-tit", texto:tx("panel.elige_tu_colonia")}),
    el("ul", {class:"lista lista-col", "aria-label":tx("panel.colonias_de", {alcaldia:munNom(selAlc)})},
      vis.map(i => el("li", {}, el("button", {type:"button", onclick:() => elegirColonia(i, {volar:true, foco:true})}, el("span", {class:"n", texto:COLONIAS[i].n}), el("span", {class:"c", texto:nArb(nCol(i))}))))),
    cols.length > vis.length ? el("button", {type:"button", class:"btn secondary", texto:tx("panel.ver_las_colonias", {n:fmt.format(cols.length)}), onclick:() => { verCols = true; vistaAlcaldia(); enfocarN(".lista-col button", 15); }}) : "",
    bloqueComparar(P.alcInd[selAlc], false));
}
function eligeUno(arb){
  const libres = arb.filter(a => guardianes(a) === 0 && sePuedeCuidar(a)); if (!libres.length) return;
  const [x, y] = [vista.longitude, vista.latitude];
  const cerca = libres.slice().sort((p, q) => Math.hypot(p.lng - x, p.lat - y) - Math.hypot(q.lng - x, q.lat - y)).slice(0, 25);
  elegirArbol(cerca[Math.floor(Math.random() * cerca.length)], {volar:true});
}
/* Renglón de un árbol. Con «lugar» (lista de una cuadra), arriba va dónde está y abajo su estado; sin él, arriba el estado y abajo la calle,
   salvo «enSuCalle» (lista bajo el nombre de su calle): ahí la calle no se repite. */
function filaArbol(a, lugar, enSuCalle){
  const g = guardianes(a), pat = a.pat ? tx("panel.arbol_patrimonial_nombre", {nombre:a.pat.nombre}) : null;
  const estado = PROPIOS.has(a.idc) ? tx("panel.tu_lo_cuidas") : g ? (g === 1 ? tx("panel.lo_cuida_1_persona") : tx("panel.lo_cuidan_n", {n:g})) : tx("general.espera_quien_lo_cuide");
  /* v32m (crítica del 8 dic, punto 4): al pasar el puntero o el foco por el renglón, el árbol se marca en el mapa */
  return el("li", {}, el("button", {type:"button", "data-idc":a.idc, "aria-pressed":String(selArb === a), onclick:() => elegirArbol(a, {volar:true, desdeLista:true}),
      onmouseenter:() => resaltarArb(a), onmouseleave:() => resaltarArb(null), onfocus:() => resaltarArb(a), onblur:() => resaltarArb(null)},
    el("i", {class:"mk " + (a.pat ? "mk-pat-" : "mk-arbol-") + (g ? "con" : "sin"), "aria-hidden":"true"}),
    el("span", {class:"n", texto:lugar || estado}),
    (lugar || pat || !enSuCalle) ? el("span", {class:"c", texto:lugar ? (pat ? estado + " · " + pat : estado) : pat || calleTexto(a)}) : null));
}
/* v32b (auditoría del 20 oct, C1-01; decisión de Liber): una colonia sin árboles en el inventario (574 de 2,019; 28 %) dice que los estamos
   registrando y ofrece el árbol más cercano que espera quien lo cuide (desde el punto del nombre de la colonia) y hasta tres colonias
   cercanas con árboles. Antes decía «¿En qué calle vives?» sin caja para contestar y no había ningún botón. Si la colonia está cerca de
   otra alcaldía, también se cargan sus árboles (como «Usar mi ubicación»). */
const distTxt = d => d < 1000 ? fmt.format(Math.max(10, Math.round(d / 10) * 10)) + " m" : fmt1.format(d / 1000) + " km";
function coloniasVecinas(i, n){
  const c0 = centroCol(i), d = j => { const c = centroCol(j); return Math.hypot((c[0] - c0[0]) * 105000, (c[1] - c0[1]) * 110700); };
  return COLONIAS.map((c, j) => c && j !== i && nCol(j) ? j : null).filter(j => j !== null && d(j) < 4000).sort((a, b) => d(a) - d(b)).slice(0, n);
}
function sinArboles(i){
  const c = COLONIAS[i], pt = centroCol(i), r = .01;
  const faltan = ALC.map(A => A.cve).filter(k => { const b = ALC_BB.get(k); return !ARB_ALC.has(k) && !FALLO_ALC.has(k) && b[0] < pt[0] + r && b[2] > pt[0] - r && b[1] < pt[1] + r && b[3] > pt[1] - r; });
  if (faltan.length) Promise.all(faltan.map(k => cargarAlcaldia(k).catch(() => null))).then(() => { if (selCol === i) repintarPanel(); });
  const [a, d] = arbolLibreCerca(pt), vecinas = coloniasVecinas(i, 3);
  return [el("p", {class:"recuadro", texto:tx("panel.esta_colonia_no_tiene_arboles")}),
    a ? el("button", {type:"button", class:"btn btn-cerca", onclick:() => elegirArbol(a, {volar:true})}, linea("hoja"), tx("panel.ver_arbol_mas_cercano", {d:distTxt(d)})) : null,
    vecinas.length ? el("div", {class:"vecinas"}, el("p", {class:"sec-tit", texto:tx("panel.colonias_cercanas_con_arboles")}),
      el("ul", {class:"lista"}, vecinas.map(j => el("li", {}, el("button", {type:"button", onclick:() => elegirColonia(j, {volar:true, foco:true})},
        el("span", {class:"n", texto:COLONIAS[j].n}), el("span", {class:"c", texto:nArb(nCol(j)) + (COLONIAS[j].m !== c.m ? " · " + munNom(COLONIAS[j].m) : "")})))))) : null].filter(Boolean);
}
/* v40 (Liber, 1 ene 2027): solo el total; ya no dice cuántos se cuidan (reemplaza a la v35). */
const fraseColonia = i => { const n = nCol(i); return !n ? null : n === 1 ? tx("panel.colonia_total_1") : tx("panel.colonia_total", {n:fmt.format(n)}); };
/* Mientras llegan los árboles de la alcaldía, o si no llegaron */
const esperaArboles = c => FALLO_ALC.has(c.m)
  ? [el("p", {class:"nota", texto:tx("carga.error_arboles", {alcaldia:munNom(c.m)})}),
     el("button", {type:"button", class:"btn secondary", texto:tx("panel.volver_a_intentar"), onclick:() => { FALLO_ALC.delete(c.m); elegirColonia(selCol); repintarPanel(); enfocarTitulo(); }})]
  : [el("p", {class:"nota", texto:tx("panel.cargando_arboles_de", {alcaldia:munNom(c.m)})})];
/* Liga para regresar («‹ Buscar en otro lugar», «‹ Col. …») y renglón del final del panel (y del paso 2) */
const volverA = (t, f) => el("button", {type:"button", class:"volver", "data-foco":"volver", onclick:f}, el("span", {"aria-hidden":"true", texto:"‹"}), t);
const renglon = (t, f, op = {}) => el("button", {type:"button", class:"renglon", "data-foco":t, ...op, onclick:f}, t);
const sinMapaAhora = () => document.body.classList.contains("sin-mapa");

/* ===== v40: la calle es una vista propia, con su dirección (#calle-<colonia>-<nombre>) =====
   calleAbierta: la calle que se ve (null, la colonia). LISTA_ABIERTA: «Ver los árboles en lista». CALLE_LIGA: la calle de una dirección mientras
   llegan los árboles. SIN_CUADRAS: la calle que se ve no se divide. AL_MAPA: en el celular, una calle sin cuadras pasa directo al mapa. */
let LISTA_ABIERTA = false, CALLE_LIGA = null, SIN_CUADRAS = false, AL_MAPA = false;
const claveCalle = k => plano(k).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "calle";
function olvidarCalle(){ filtroCalle = ""; calleAbierta = null; cuadraAbierta = null; ARRIBA = null; nCalle = 40; calleAuto = false; CALLE_LIGA = null; LISTA_ABIERTA = false; AL_MAPA = false; }
function porCalle(arb){ const g = new Map(); for (const a of arb){ const k = grupoCalle(a), l = g.get(k); if (l) l.push(a); else g.set(k, [a]); } return g; }
/* v32b (auditoría del 20 oct, C2-01 y C1-07): palabra por palabra y sin el tipo de vía, como el buscador (compararPalabras); primero las que
   coinciden mejor y, entre iguales, las de más árboles. comparar da null si no coincide. */
const callesQue = (grupos, comparar) => [...grupos].map(([k, as]) => [k, as, comparar(palabrasClave(k))]).filter(x => x[2] !== null).sort((x, y) => x[2] - y[2] || y[1].length - x[1].length);
/* La calle que pidió el buscador (calleAuto: la que se llama exactamente así o la que mejor coincide) o una dirección, cuando ya hay árboles */
function resolverCalle(){
  if (!(calleAuto || CALLE_LIGA) || !ARB_ALC.has(COLONIAS[selCol].m)) return;
  const grupos = porCalle(arbolesDe(selCol)), liga = CALLE_LIGA; let k = null;
  if (liga) k = [...grupos.keys()].find(x => claveCalle(x) === liga.clave) || null;
  else { const qt = palabrasClave(filtroCalle), cs = callesQue(grupos, t => compararPalabras(qt, t)); if (cs.length) k = (cs.find(x => x[2] === 0) || cs[0])[0]; }
  calleAuto = false; CALLE_LIGA = null;
  if (k){ calleAbierta = k; cuadraAbierta = null; filtroCalle = ""; LISTA_ABIERTA = sinMapaAhora(); AL_MAPA = !liga; }
  if (!liga){ if (k) marcarHistoria(); return; }
  if (k) volarCalle(k); else if (!RESTAURANDO) history.replaceState(history.state, "", location.pathname + location.search + hashDe());
}
function volarCalle(k){ const cc = centroDe(porCalle(arbolesDe(selCol)).get(k).map(a => [a.lng, a.lat])); volar(cc.b, padMapa(), Z_CALLE, cc.c); }   /* v32j: sobre la calle (crítica del 8 dic, punto 1) */
function abrirCalle(k){
  nuevoTurno(); olvidarCalle(); calleAbierta = k; LISTA_ABIERTA = sinMapaAhora(); AL_MAPA = true; selArb = null; card.hidden = true;
  marcarHistoria(); volarCalle(k); vistaColonia(); $("panel-body").scrollTop = 0; if (!esTel() || PANTALLA === "info") enfocarTitulo();
}
function abrirCuadra(c){
  nuevoTurno(); cuadraAbierta = calleAbierta + "|" + c.clave; LISTA_ABIERTA = sinMapaAhora(); nCalle = 40; ARRIBA = null;
  if (selArb){ selArb = null; card.hidden = true; marcarHistoria(); }   /* la ficha abierta era de un árbol que puede no estar en esta cuadra */
  vistaColonia(); enfocar("cuadra:" + cuadraAbierta);
  const xs = c.arbs.map(a => a.lng), ys = c.arbs.map(a => a.lat), m = .0004;
  volar([Math.min(...xs) - m, Math.min(...ys) - m, Math.max(...xs) + m, Math.max(...ys) + m], padMapa());
  if (esTel()) verMapa({foco:true});
}
let SOLO_LISTA = false;   /* v30d: la caja de calle pide rehacer solo la lista */
function vistaColonia(){
  resolverCalle();
  const enTitulo = document.activeElement && document.activeElement.matches("#answer .cab h2");   /* el título que tenía el foco se vuelve a dibujar */
  if (calleAbierta) vistaCalle(); else vistaSoloColonia();
  if (enTitulo) enfocarTitulo();
  mapsum(); rotuloInfo();
  const kc = selCol + "|" + calleAbierta + "|" + cuadraAbierta; if (kc !== ultimaCalleMapa){ ultimaCalleMapa = kc; pintarMapa(); }
}
/* Las calles (o, si es un número que ninguna lleva, los árboles) que coinciden con lo escrito. Nada mientras la caja está vacía (v40). */
function resultadosCalle(arb){
  const q = plano(filtroCalle); if (!q) return [];
  const qt = palabrasClave(filtroCalle), grupos = porCalle(arb); let casi = false, calles = callesQue(grupos, t => compararPalabras(qt, t));
  /* v33: con un error de escritura, si la calle bien escrita no está ni aquí ni en otra colonia (así «Horacio» no se cambia por una calle parecida) */
  if (q.length > 3 && !calles.length && CALLES_LISTAS && !buscarCalles(q, centroCol(selCol)).length){ const memo = new Map();
    calles = callesQue(grupos, t => compararCasi(qt, t, null, memo)); casi = calles.length > 0; }
  /* v32b (C1-07): un número busca primero calles («5» encuentra «Calle 5») y solo si ninguna coincide, números de árbol */
  const porNumero = !calles.length && /\d/.test(q) ? arb.filter(a => plano(a.idc).includes(q)) : [];
  if (porNumero.length) return [el("ul", {class:"lista", "aria-label":tx("panel.arboles_que_coinciden")}, porNumero.slice(0, 40).map(a => filaArbol(a)))];
  if (!calles.length) return [sinCoincidencias(q)];
  return [casi ? el("p", {class:"nota", texto:tx("buscador.quiza", {texto:filtroCalle.trim()})}) : null,
    el("ul", {class:"calles-lista", "aria-label":tx("panel.arboles_por_calle")}, calles.map(([k, as]) => el("li", {},
      el("button", {type:"button", class:"calle-btn", "data-foco":"calle:" + k, onclick:() => abrirCalle(k)}, el("span", {class:"n", texto:k}), el("span", {class:"k", texto:nArb(as.length)})))))].filter(Boolean);
}
function vistaSoloColonia(){
  const c = COLONIAS[selCol], arb = arbolesDe(selCol), listos = ARB_ALC.has(c.m), viejo = $("filtro");
  if (SOLO_LISTA && viejo && listos && arb.length){ while (viejo.nextSibling) viejo.nextSibling.remove(); viejo.after(...resultadosCalle(arb)); return; }
  let cuerpo;
  if (!listos) cuerpo = esperaArboles(c);
  else if (!arb.length) cuerpo = sinArboles(selCol);
  else {
    const filtro = el("input", {class:"filtro filtro-calle", type:"search", id:"filtro", placeholder:tx("panel.escribe_tu_calle"), "aria-labelledby":"t-filtro", value:filtroCalle});
    /* v30d: con cada letra se rehace solo la lista y la caja se queda (rehacerla duplicaba lo escrito con teclados que arman la palabra, como Gboard en Android) */
    filtro.addEventListener("input", () => { filtroCalle = filtro.value; SOLO_LISTA = true; try { vistaColonia(); } finally { SOLO_LISTA = false; } });
    cuerpo = [el("h3", {class:"sec-tit", id:"t-filtro", texto:tx("panel.buscas_uno_de_tu_calle")}), filtro, ...resultadosCalle(arb)];
  }
  const hayLibres = arb.some(a => guardianes(a) === 0 && sePuedeCuidar(a));
  answer.replaceChildren(
    volverA(tx("panel.buscar_en_otro_lugar"), otroLugar),
    cabecera(conCol(c.n), tx("panel.colonia_sub", {alcaldia:munNom(c.m), cp:c.cp}), 0, fraseColonia(selCol)),
    ...(hayLibres ? [el("div", {class:"acciones-col"}, el("button", {type:"button", class:"btn", texto:tx("panel.elige_un_arbol_que_espera"), onclick:() => eligeUno(arb)}))] : []),
    el("div", {class:"tabpanel", id:"tp"}, cuerpo),
    el("div", {class:"renglones"}, bloqueComparar(c, true),
      arb.length >= RETRATO_MIN ? renglon(tx("panel.retrato_boton"), () => abrirRetrato(selCol)) : null,
      C.MENSAJES_AL_ARBOL && arb.length ? renglon(tx("mapa.con_mensaje"), mensajesDesdePanel, {"aria-pressed":String(CON_MENSAJE)}) : null));
}
/* Solo esa calle: sus cuadras (sin cuadras, el mapa) y, a un toque, los árboles en lista: la necesita quien no puede tocar el mapa. */
function vistaCalle(){
  const c = COLONIAS[selCol], k = calleAbierta, grupo = esGrupoSinCalle(k), listos = ARB_ALC.has(c.m), as = listos ? porCalle(arbolesDe(selCol)).get(k) || [] : [], n = as.length;
  const esperaCalles = listos && !grupo && !CALLES_LISTAS && !CALLES_FALLO, cs = listos && !grupo && !esperaCalles ? cuadrasDe(k, as) : null;   /* v30: sin calle y patrimoniales no tienen cuadras */
  SIN_CUADRAS = listos && !esperaCalles && !cs;
  const verLista = (arbs, lugares) => { const [orden, lug] = primeroArriba(arbs, lugares);
    return [el("button", {type:"button", class:"btn-txt ver-lista", "data-foco":"lista", "aria-expanded":String(LISTA_ABIERTA), texto:tx("panel.ver_arboles_en_lista"), onclick:() => { LISTA_ABIERTA = !LISTA_ABIERTA; vistaColonia(); enfocar("lista"); }}),
      LISTA_ABIERTA ? el("ul", {class:"lista"}, orden.slice(0, nCalle).map((a, i) => filaArbol(a, lug ? lug[i] : null, true)),
        orden.length > nCalle ? el("li", {}, el("button", {type:"button", class:"mas", texto:tx("panel.ver_mas_restantes", {n:fmt.format(orden.length - nCalle)}), onclick:() => { const d = nCalle; nCalle += 40; vistaColonia(); enfocarN(".lista button[data-idc]", d); }})) : null) : null]; };
  const cuerpo = !listos ? esperaArboles(c)
    : cs ? [el("h3", {class:"sec-tit", texto:tx(sinMapaAhora() ? "panel.elige_tu_cuadra_sin_mapa" : "panel.elige_tu_cuadra")}),
      el("ul", {class:"cuadras", "aria-label":tx("panel.cuadras_de", {calle:k})}, cs.map(x => { const id = k + "|" + x.clave, esta = cuadraAbierta === id;
        return el("li", {}, el("button", {type:"button", class:"cuadra-t", "data-foco":"cuadra:" + id, "aria-current":esta ? "true" : null, texto:x.etq, onclick:() => abrirCuadra(x)}), esta ? verLista(x.arbs, x.lugares) : null); }))]
    : [esperaCalles ? el("p", {class:"nota", texto:tx("buscador.cargando_calles")}) : sinMapaAhora() ? null : el("h3", {class:"sec-tit", texto:tx("mapa.toca_un_arbol")}), el("div", {}, verLista(as))];
  answer.replaceChildren(
    volverA(colTxt(selCol), () => elegirColonia(selCol, {volar:true, limpiar:true, foco:true})),
    cabecera(k, null, 0, !n ? null : grupo ? nArb(n) : n === 1 ? tx("panel.calle_total_1") : tx("panel.calle_total", {n:fmt.format(n)})),
    ...cuerpo.filter(Boolean));
  if (AL_MAPA && SIN_CUADRAS && esTel()) verMapa({foco:true});
  if (listos) AL_MAPA = false;
}
/* ===== Lote 2: la calle por cuadras, con los cruces de los ejes de vialidad de INEGI =====
   Los ejes de INEGI se cortan en cada cruce: los extremos de cada tramo son nodos. Los tramos de la misma calle que siguen
   sin cruce se juntan en una cuadra; cada árbol va al tramo más cercano; la cuadra se nombra con las calles que la cruzan. */
let NODOS = null, EJES_NOM = null, NOM_IDX = null;
const kNodo = v => Math.round(FPOS[2 * v] * Q) + "," + Math.round(FPOS[2 * v + 1] * Q);
function indicesCuadras(){
  if (NODOS) return;
  NODOS = new Map(); EJES_NOM = new Map(); NOM_IDX = new Map();
  P.names.forEach((n, i) => { const k = plano(n); if (!k) return; const l = NOM_IDX.get(k); if (l) l.push(i); else NOM_IDX.set(k, [i]); });
  for (let e = 0; e < NF; e++){
    if (FS[e + 1] - FS[e] < 2) continue;
    for (const v of [FS[e], FS[e + 1] - 1]){ const k = kNodo(v); const l = NODOS.get(k); if (l) l.push(e); else NODOS.set(k, [e]); }
    if (FN[e] >= 0){ const l = EJES_NOM.get(FN[e]); if (l) l.push(e); else EJES_NOM.set(FN[e], [e]); }
  }
}
/* El nombre del árbol trae el tipo de vialidad («Avenida Horacio»); el eje, solo el nombre («Horacio»). */
function nombresEje(calle){
  const w = (calle || "").split(/\s+/);
  const s = new Set();   // se juntan todas las formas: «Avenida Horacio» y «Horacio»
  for (let d = 0; d <= Math.min(2, w.length - 1); d++) for (const i of NOM_IDX.get(plano(w.slice(d).join(" "))) || []) s.add(i);
  return s.size ? s : null;
}
function cuadrasDe(calle, arbs){
  if (!calle || arbs.length < 2) return null;
  indicesCuadras();
  const idxs = nombresEje(calle); if (!idxs) return null;
  const KX = 105000, KY = 110700, xs = arbs.map(a => a.lng), ys = arbs.map(a => a.lat), mg = .0007;
  const caja = [Math.min(...xs) - mg, Math.min(...ys) - mg, Math.max(...xs) + mg, Math.max(...ys) + mg];
  // La calle se mide a lo largo de su dirección principal (este-oeste o norte-sur), en metros.
  const largo = (caja[2] - caja[0]) * KX >= (caja[3] - caja[1]) * KY, med = (x, y) => largo ? x * KX : y * KY;
  // Cortes: vértices de la calle donde termina un tramo de otra calle con nombre (los ejes de INEGI se cortan en los cruces).
  const cortes = [];
  for (const n of idxs) for (const e of EJES_NOM.get(n) || []) for (let v = FS[e]; v < FS[e + 1]; v++){
    const x = FPOS[2 * v], y = FPOS[2 * v + 1]; if (x < caja[0] || x > caja[2] || y < caja[1] || y > caja[3]) continue;
    const nombres = [];
    for (const o of NODOS.get(kNodo(v)) || []) if (FN[o] >= 0 && !idxs.has(FN[o])){ const t = P.names[FN[o]]; if (t && !SIN_NOMBRE.test(t) && !nombres.includes(t)) nombres.push(t); }
    if (nombres.length) cortes.push({m:med(x, y), x, y, nombres});
  }
  if (!cortes.length) return null;
  // Un mismo cruce aparece dos veces en avenidas con camellón: se juntan los cortes a menos de 18 m.
  cortes.sort((p, q) => p.m - q.m);
  const cs = [];
  /* v30d: y los de una misma calle a menos de 60 m (calles que no cruzan derecho): dejaban tramitos «Junto a» repetidos; el corte queda a la mitad */
  for (const c of cortes){ const u = cs[cs.length - 1], misma = u && c.m - u.m < 60 && c.nombres.some(n => u.nombres.includes(n));
    if (u && (c.m - u.m < 18 || misma)){ for (const n of c.nombres) if (!u.nombres.includes(n)) u.nombres.push(n);
      if (misma && c.m - u.m >= 18){ u.m = (u.m + c.m) / 2; u.x = (u.x + c.x) / 2; u.y = (u.y + c.y) / 2; } }
    else cs.push({m:c.m, x:c.x, y:c.y, nombres:[...c.nombres]}); }
  const grupos = new Map();
  for (const a of arbs){
    const m = med(a.lng, a.lat); let i = 0; while (i < cs.length && cs[i].m <= m) i++;   // entre cs[i-1] y cs[i]
    const l = grupos.get(i); if (l) l.push(a); else grupos.set(i, [a]);
  }
  if (grupos.size < 2) return null;   // una sola cuadra: no hace falta dividir
  const nom = c => c ? c.nombres[0] : null;
  const unidad = (p, q) => { const dx = (q.x - p.x) * KX, dy = (q.y - p.y) * KY, l = Math.hypot(dx, dy) || 1; return [dx / l, dy / l]; };
  const DIR = cs.length > 1 ? unidad(cs[0], cs[cs.length - 1]) : largo ? [1, 0] : [0, 1];   // dirección de toda la calle
  const res = [...grupos.entries()].sort((p, q) => p[0] - q[0]).map(([i, as]) => {
    const A = nom(cs[i - 1]), B = nom(cs[i]);
    // Dónde está cada árbol: a cuántos metros de la esquina más cercana, para encontrarlo en la calle. Se mide A LO LARGO de la cuadra
    // (de esquina a esquina; en las de la orilla, la dirección de toda la calle): en avenidas con camellón, lo ancho no cuenta.
    const u = A && B ? unidad(cs[i - 1], cs[i]) : DIR;
    /* v32m (crítica del 8 dic, punto 4): los árboles van en el orden en que se encuentran al caminar la cuadra, con la misma medida que su
       distancia (antes se ordenaban de oeste a este o de sur a norte: en calles en diagonal o con camellón salía «25 m, 15 m, 15 m, 20 m»). */
    const ref = cs[i - 1] || cs[i], aLoLargo = a => (a.lng - ref.x) * KX * u[0] + (a.lat - ref.y) * KY * u[1];
    as.sort((p, q) => aLoLargo(p) - aLoLargo(q));
    const dist = (a, c) => c ? Math.abs((a.lng - c.x) * KX * u[0] + (a.lat - c.y) * KY * u[1]) : Infinity;
    const lugar = a => { const dA = A ? dist(a, cs[i - 1]) : Infinity, dB = B ? dist(a, cs[i]) : Infinity, d = Math.min(dA, dB), calle = dA <= dB ? A : B;
      return d < 10 ? tx("panel.en_la_esquina_con", {calle}) : tx("panel.a_m_de_calle", {m:fmt.format(Math.round(d / 5) * 5), calle}); };
    const junto = !(A && B && A !== B);
    return {etq:junto ? tx("panel.cuadra_junto", {calle:A || B}) : tx("panel.cuadra_entre", {a:A, b:B}), junto, calleJ:A || B, despues:!!A, arbs:as, lugares:as.map(lugar)};
  });
  /* v30d: dos cuadras «Junto a» la misma calle (una de cada lado del cruce) llevan el lado; y cada cuadra, una clave única para abrirla sola */
  const LADO = largo ? [tx("panel.lado_poniente"), tx("panel.lado_oriente")] : [tx("panel.lado_sur"), tx("panel.lado_norte")];
  const rep = c => res.filter(x => x.etq === c.etq).length > 1;
  for (const c of res.filter(c => c.junto && rep(c))) c.etq2 = tx("panel.cuadra_junto_lado", {calle:c.calleJ, lado:LADO[c.despues ? 1 : 0]});
  for (const c of res) if (c.etq2) c.etq = c.etq2;
  res.forEach((c, j) => { c.clave = c.etq + "|" + res.slice(0, j).filter(x => x.etq === c.etq).length; });
  return res;
}
/* Foco después de rehacer el panel (v28i): el mismo botón o el primero de lo que se acaba de mostrar («Ver más»). */
const enfocar = k => { const b = [...answer.querySelectorAll("[data-foco]")].find(x => x.dataset.foco === k); if (b) b.focus({preventScroll:true}); };
const enfocarN = (sel, n) => requestAnimationFrame(() => { const b = answer.querySelectorAll(sel)[n]; if (b) b.focus(); });
/* Sin coincidencias en la caja de calle de la colonia (v28i): si la calle está en la colonia pero sin árboles en el inventario, se dice así;
   si no, se busca en toda la ciudad y se ofrecen hasta 5 lugares donde sí está, los más cercanos primero (antes solo «Ninguna calle o
   árbol coincide», también cuando la calle era de otra alcaldía). */
let COL_CENTRO = null;
const centroCol = i => { if (!COL_CENTRO) COL_CENTRO = new Map(COL_LBL.map(d => [d.i, d.pos])); return COL_CENTRO.get(i) || [vista.longitude, vista.latitude]; };
function sinCoincidencias(q){
  const nota = t => el("p", {class:"nota", texto:t});
  if (!q || (/^\d+$/.test(q) ? q.length > 4 : q.length < 3) || !CALLES_LISTAS) return nota(tx("panel.ninguna_calle_o_arbol_coincide"));
  const qt = palabrasClave(q);   /* v32b: por palabras, como el buscador */
  if (frentesDe(selCol).some(f => FN[f] >= 0 && compararPalabras(qt, palabrasClave(P.names[FN[f]] || "")) !== null)) return nota(tx("panel.calle_sin_arboles", {colonia:colTxt(selCol)}));
  let otros = buscarCalles(q, centroCol(selCol), x => x.i !== selCol).slice(0, 5); const casi = !otros.length;
  if (casi) otros = buscarCalles(q, centroCol(selCol), x => x.i !== selCol, true).slice(0, 5);
  if (!otros.length) return nota(tx("panel.ninguna_calle_o_arbol_coincide"));
  return el("div", {class:"en-otra"}, nota(casi ? tx("buscador.quiza", {texto:filtroCalle.trim()}) : tx("panel.no_esta_en", {colonia:colTxt(selCol)})),
    el("ul", {class:"lista"}, otros.map(x => el("li", {}, el("button", {type:"button", onclick:() => { irACalle(x); enfocarTitulo(); }}, el("span", {class:"n", texto:P.names[x.calle]}),
      el("span", {class:"c", texto:tx("panel.en_colonia_alcaldia", {colonia:colTxt(x.i), alcaldia:munNom(COLONIAS[x.i].m)})}))))));
}
/* El árbol que llegó de fuera de la lista (ARRIBA) va primero; los demás conservan su orden. */
let ARRIBA = null;
const primeroArriba = (arr, extra) => { const i = ARRIBA ? arr.indexOf(ARRIBA) : -1; if (i <= 0) return [arr, extra];
  const mover = x => x && [x[i], ...x.slice(0, i), ...x.slice(i + 1)]; return [mover(arr), mover(extra)]; };
