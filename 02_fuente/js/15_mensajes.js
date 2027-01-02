/* ================= «Lo que le han escrito» (v36) ================= */
/* Mensajes que otras personas le dejaron a un árbol: solo con C.MENSAJES_AL_ARBOL (00_config.js; encendido en prueba, apagado en producción).
   Hoy no se envía ni se guarda ninguno: los que se ven son simulados (03_registro.js, solo-prueba). Para encenderlo en producción faltan el
   servicio del SIA (POST y GET de mensajes, y el reporte; 04_sia/servicio/), el aviso de privacidad y cambiar privacidad.reconocimiento (pendientes.md). */
/* v37: «Reportar». Con un reporte el mensaje deja de verse; hoy solo en esta visita y sin enviar nada. En producción: POST …/mensajes/:id/reporte. */
const REPORTADOS = new Set(), claveMsj = (a, m) => a.idc + "|" + m.mes + "|" + m.t;
const mensajesVisibles = a => mensajesDe(a).filter(m => !REPORTADOS.has(claveMsj(a, m)));
function reportar(a, m, li){
  REPORTADOS.add(claveMsj(a, m)); CON_MSJ = new WeakMap(); verG++; pintarMapa();   /* si era el único, el árbol sale de «Árboles con mensaje» */
  const p = el("p", {class:"reportado", tabindex:"-1", texto:tx("ficha.reportado")}); li.replaceChildren(p); p.focus({preventScroll:true}); }
/* v37: lo que contestó la revisión del mensaje, al principio del paso 2 */
const TX_MENSAJE = {recibido:"cuidar.mensaje_recibido", groseria:"cuidar.mensaje_groseria", contacto:"cuidar.mensaje_contacto", sin_red:"cuidar.mensaje_no_llego"};
const mensajeRechazado = () => !!borrador.msj && borrador.msj.res !== "recibido";
function avisoMensaje(a){
  if (!borrador.msj) return [];
  const t = tx(TX_MENSAJE[borrador.msj.res]), dicho = el("span"); requestAnimationFrame(() => { dicho.textContent = t; });   /* llega después, para que el lector lo diga */
  if (!mensajeRechazado()) return [el("p", {class:"msj-res", role:"status"}, dicho)];
  return [el("div", {class:"aviso-guardar msj-res"}, linea("alerta"), el("div", {}, el("p", {role:"alert"}, dicho),
    el("button", {type:"button", class:"btn-txt", texto:tx("cuidar.cambiar_mis_datos"), onclick:() => { abrirCuidar(a, 1); const c = $("f-carta"); requestAnimationFrame(() => { c.focus({preventScroll:true}); c.scrollIntoView({block:"center"}); }); }})))]; }
function bloqueMensajes(a){
  if (!C.MENSAJES_AL_ARBOL) return null;
  /* En la ficha compacta del teléfono, solo al leerlos desde «Árboles con mensaje», y uno: el botón guinda debe seguir a la vista. */
  const corta = esTel() && !fichaAmplia, ms = mensajesVisibles(a).slice(0, corta ? (CON_MENSAJE ? 1 : 0) : 3);
  if (!ms.length) return null;
  const meses = tx("general.meses").split(",");
  return el("section", {class:"escrito", "aria-labelledby":"t-escrito"},
    el("h3", {id:"t-escrito"}, tx("ficha.le_han_escrito"), C.SIMULAR_GUARDIANES ? el("small", {texto:tx("panel.simulado")}) : null),
    el("ul", {}, ms.map(m => { const li = el("li", {}, el("p", {texto:m.t}), el("div", {class:"escrito-pie"}, el("small", {texto:meses[m.mes].charAt(0).toUpperCase() + meses[m.mes].slice(1)}),
      el("button", {type:"button", class:"btn-txt", texto:tx("ficha.reportar"), "aria-label":tx("ficha.reportar") + ": " + m.t, onclick:() => reportar(a, m, li)}))); return li; })));
}
/* «Árboles con mensaje» (v40: un renglón del panel de la colonia; antes, un botón fijo sobre el mapa). Encendido, el mapa solo deja esos (05_mapa.js) y lo
   dice bajo la tarjeta del lugar, con el botón para apagarlo. */
function ponerMensajes(si){
  CON_MENSAJE = si; pintarMapa(); repintarPanel(); if (selArb && !card.hidden) pintarTarjeta(selArb); }
function mensajesDesdePanel(){
  ponerMensajes(!CON_MENSAJE); if (!CON_MENSAJE) return;
  if ((vista.zoom || 10) < Z_ARB) volar(bbox(COL_GEO.get(selCol)), padMapa(), Z_ARB + .3);   /* de lejos no se ven árboles */
  if (esTel()) verMapa({foco:true}); }
function botonMensajes(){
  let b = $("con-mensaje");
  if (!b){ b = el("button", {type:"button", id:"con-mensaje", class:"msj-btn", "aria-pressed":"true", hidden:true, onclick:() => { ponerMensajes(false); $("zout").focus({preventScroll:true}); }}, linea("mensaje"), tx("mapa.con_mensaje"), linea("x"));
    $("mapsum").parentElement.append(b); }
  b.hidden = !CON_MENSAJE; document.body.classList.toggle("con-msj", CON_MENSAJE);
  document.body.classList.toggle("solo-msj", CON_MENSAJE && (vista.zoom || 10) >= Z_ARB);   /* sin simbología: ninguno de sus tres tipos de árbol se ve */
}
