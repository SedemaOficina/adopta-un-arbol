/* ================= «Lo que le han escrito» (v36) ================= */
/* Mensajes que otras personas le dejaron a un árbol: solo con C.MENSAJES_AL_ARBOL (00_config.js; encendido en prueba, apagado en producción).
   Hoy no se envía ni se guarda ninguno: los que se ven son simulados (03_registro.js, solo-prueba). Para encenderlo en producción faltan el
   servicio del SIA, quien revise los mensajes, el aviso de privacidad y cambiar privacidad.reconocimiento (pendientes.md). */
function bloqueMensajes(a){
  if (!C.MENSAJES_AL_ARBOL) return null;
  /* En la ficha compacta del teléfono, solo al leerlos desde «Árboles con mensaje», y uno: el botón guinda debe seguir a la vista. */
  const corta = esTel() && !fichaAmplia, ms = mensajesDe(a).slice(0, corta ? (CON_MENSAJE ? 1 : 0) : 3);
  if (!ms.length) return null;
  const meses = tx("general.meses").split(",");
  return el("section", {class:"escrito", "aria-labelledby":"t-escrito"},
    el("h3", {id:"t-escrito"}, tx("ficha.le_han_escrito"), C.SIMULAR_GUARDIANES ? el("small", {texto:tx("panel.simulado")}) : null),
    el("ul", {}, ms.map(m => el("li", {}, el("p", {texto:m.t}), el("small", {texto:meses[m.mes].charAt(0).toUpperCase() + meses[m.mes].slice(1)})))));
}
/* «Árboles con mensaje»: bajo la tarjeta del lugar, desde que el mapa muestra los árboles. Encendido, el mapa solo deja esos (05_mapa.js). */
function botonMensajes(z){
  let b = $("con-mensaje");
  if (!b){ b = el("button", {type:"button", id:"con-mensaje", class:"msj-btn", "aria-pressed":"false", hidden:true, onclick:() => {
      CON_MENSAJE = !CON_MENSAJE; b.setAttribute("aria-pressed", String(CON_MENSAJE)); pintarMapa(); if (selArb && !card.hidden) pintarTarjeta(selArb); }}, linea("mensaje"), tx("mapa.con_mensaje"));
    $("mapsum").parentElement.append(b); }
  const ver = z >= Z_ARB; if (b.hidden === ver){ if (!ver && document.activeElement === b) $("zout").focus({preventScroll:true}); b.hidden = !ver; document.body.classList.toggle("con-msj", ver); }
  document.body.classList.toggle("solo-msj", ver && CON_MENSAJE);   /* sin simbología: ninguno de sus tres tipos de árbol se ve */
}
