/* ===== Lote 2: «Mis árboles». Se guarda solo el lugar del árbol, en este navegador; nada de la persona. ===== */
function guardarMeta(a){ const m = leerLocal(CLAVE.lugares, {}); m[a.idc] = {calle:calleVer(a), col:a.col, mun:a.mun, pat:a.pat ? a.pat.nombre : null}; guardarLocal(CLAVE.lugares, m); }
/* v32u (auditoría del 20 oct, B5-09): un lugar guardado que se dañó no llega a la pantalla como «[object Object]» */
const lugarLimpio = x => { if (!x || typeof x !== "object" || Array.isArray(x)) return null; const t = v => typeof v === "string" && v.trim() ? v : null;
  const r = {calle:t(x.calle), col:Number.isInteger(x.col) ? x.col : -1, mun:t(x.mun) && P.munNames[x.mun] ? x.mun : null, pat:t(x.pat)};
  return r.calle || r.pat || r.mun || r.col >= 0 ? r : null; };   /* sin nada útil: se vuelve a tomar del inventario */
/* v32u (B5-05; decisión 5 de Liber, 29 dic: solo un mensaje, sin botón para quitarlo): ¿el árbol guardado sigue en el inventario? Con la base de
   diciembre cambiaron todas las claves. Se revisa con el archivo chico de su UGA. El árbol si está, null si ya no, undefined si no se pudo saber. */
async function arbolGuardado(idc){
  const p = PAT.find(x => x.id === idc || x.inv === idc); if (p) return {idc, calle:p.calle, col:p.col, mun:p.mun, pat:p};
  const uga = idc.replace(/-[0-9]+$/, ""); if (!INV.ugas.includes(uga)) return null;
  try { return (await cargarUga(uga)).find(x => x.idc === idc) || null; } catch { return undefined; }
}
function actualizarMis(){ const n = PROPIOS.size, b = $("mis-btn"); if (!b) return; b.hidden = !n; $("mis-n").textContent = String(n); b.setAttribute("aria-label", tx("mis.boton", {n})); }
function guardaPagina(){
  return el("div", {class:"guarda"},
    el("p", {}, el("b", {texto:tx("mis.guarda_esta_pagina_para_volver")}), tx("mis.en_el_celular_abre_el")),
    el("p", {}, el("b", {texto:tx("mis.en_temporada_de_secas")}), tx("mis.recuerda_darle_agua_despacio_y")));
}
/* v31b (Liber): en la página del árbol adoptado, el recordatorio de agua es un aviso destacado, no texto corrido */
const avisoSecas = () => el("div", {class:"aviso-secas", role:"note"}, linea("gota"), el("p", {}, el("b", {texto:tx("mis.en_temporada_de_secas")}), tx("mis.recuerda_darle_agua_despacio_y")));
/* rehacer (v32): otra pestaña cuidó un árbol con la lista abierta; se rehace y el foco se queda en la ventana (si caía a la página,
   Escape ya no la cerraba) */
function abrirMis(rehacer){
  const m = $("m-mis"), mc = $("mc-mis"), meta = leerLocal(CLAVE.lugares, {}), ids = [...PROPIOS], adentro = mc.contains(document.activeElement);
  const fila = (idc, a, yaNo) => {
    const x = a ? {calle:calleVer(a), col:a.col, mun:a.mun, pat:a.pat ? a.pat.nombre : null} : lugarLimpio(meta[idc]);
    const titulo = !x ? tx(yaNo ? "mis.arbol_que_cuidabas" : "mis.buscando_tu_arbol") : x.pat ? "«" + x.pat + "»" : (x.calle || tx("mis.arbol_sin_calle_registrada"));
    const lugar = x ? [x.col >= 0 && COLONIAS[colQueda(x.col)] ? colTxt(colQueda(x.col)) : null, x.mun ? munNom(x.mun) : null].filter(Boolean).join(", ") : "";
    const ir = async paso => { const t0 = TURNO, t = a || await buscarIdc(idc); await cerrarModal(m); if (t0 !== TURNO) return; if (!t) return t === null ? aviso(tx("general.arbol_no_encontrado"), "error", null, true) : null; if (paso) abrirCuidar(t); else elegirArbol(t, {volar:true}); };
    return el("li", {}, el("b", {texto:titulo}), lugar ? el("span", {texto:lugar}) : null,
      yaNo ? el("p", {class:"nota", texto:tx("mis.ya_no_esta")}) : el("div", {class:"mis-acc"}, el("button", {type:"button", class:"btn-txt", texto:tx("mis.ver_en_el_mapa"), onclick:() => ir(0)}), el("button", {type:"button", class:"btn-txt", texto:tx("mis.mi_reconocimiento"), onclick:() => ir(1)})));
  };
  const lis = ids.map(idc => { const li = fila(idc, null);
    arbolGuardado(idc).then(a => { if (a === null) li.replaceWith(fila(idc, null, true)); else if (a && !lugarLimpio(meta[idc])){ guardarMeta(a); li.replaceWith(fila(idc, a)); } });
    return li; });
  mc.replaceChildren(el("button", {class:"close", type:"button", "data-cerrar":"", "aria-label":tx("general.cerrar")}, linea("x")),
    el("h2", {id:"t-mis", texto:tx("general.mis_arboles")}),
    el("p", {class:"sub", texto:ids.length === 1 ? tx("mis.cuidas_un_arbol_gracias") : tx("mis.cuidas_n", {n:ids.length})}),
    el("ul", {class:"mis-lista"}, lis),
    guardaPagina(),
    NO_GUARDA ? el("p", {class:"aviso-guardar", role:"note"}, linea("alerta"), tx("mis.no_se_guarda")) : el("p", {class:"nota", texto:tx("mis.esta_lista_se_guarda_solo")}));
  if (rehacer !== true) abrirModal(m);   /* el botón lo llama con el evento del clic */
  else if (adentro){ const h = mc.querySelector("h2"); h.setAttribute("tabindex", "-1"); h.focus(); }
}


/* Escala gráfica: una barra de 40 a 110 px con una distancia redonda (10 m … 20 km). */
function escala(){
  const e = $("escala"); if (!e || !vista || vista.zoom == null) return;
  const mpp = 156543.03 * Math.cos((vista.latitude || 19.4) * Math.PI / 180) / Math.pow(2, vista.zoom), max = 110 * mpp;
  const d = [10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000].filter(x => x <= max).pop() || 10;
  e.firstChild.style.width = Math.round(d / mpp) + "px"; e.lastChild.textContent = d >= 1000 ? fmt.format(d / 1000) + " km" : d + " m";
}
function repintarPanel(){
  const y = $("panel-body").scrollTop, f = document.activeElement, k = f && answer.contains(f) ? f.dataset.foco : null;
  SOLO_LISTA = !!f && f.id === "filtro";   /* v40: lo que llega tarde (las calles) no le quita la caja a quien está escribiendo */
  if (selCol !== null) try { vistaColonia(); } finally { SOLO_LISTA = false; } else if (selAlc !== null) vistaAlcaldia(); else return;
  if (k) enfocar(k);
  $("panel-body").scrollTop = y;
}
const padMapa = () => esTel() ? {top:60, left:20, right:60, bottom:70} : 60;   /* v29: abajo, el botón «Ver la colonia…» */

