/* ================= «Llévame a un árbol» (v36) ================= */
/* Para quien llega con curiosidad y todavía no quiere escribir su calle ni dar su ubicación: un árbol al azar que espera quien lo cuide, en
   cualquier parte de la ciudad. Se elige primero la alcaldía (con más probabilidad la que tiene más árboles) y solo se descarga esa. Mientras
   llega, la ciudad con todos sus árboles en gris (img/ciudad.webp, imagen fija de hacer_imagenes.py); luego la vista entra hasta el árbol y se
   abre su ficha. Con «reducir movimiento» o sin mapa, la ficha se abre directo.
   La ficha de ese árbol (LLEVADO) lleva «Ver otro árbol» y «Uno cerca de mí»; VISTOS: los de esta visita, para no repetirlos. */
let LLEVADO = null;
const VISTOS = new Set();
/* Cada alcaldía pesa hasta 1.5 MB y se queda en la memoria: con cinco ya abiertas, los siguientes salen de esas cinco (un teléfono no aguanta las 16). */
const TOPE_ALC = 5;
function alcaldiaAlAzar(){
  const cves = ALC.map(a => a.cve).filter(c => ARB_ALC.size < TOPE_ALC || ARB_ALC.has(c));
  let r = Math.random() * cves.reduce((s, c) => s + nAlc(c), 0);
  for (const c of cves){ r -= nAlc(c); if (r < 0) return c; }
  return cves[cves.length - 1];
}
/* «la calle Nochebuena», «el andador 3», «el Eje 5 Sur»; un nombre que no empieza con el tipo de vía va tal cual. */
function calleConArticulo(calle){
  const min = calle.charAt(0).toLowerCase() + calle.slice(1);
  if (/^(Calle|Cerrada|Privada|Avenida|Prolongación|Calzada|Continuación|Carretera|Diagonal|Autopista|Peatonal) /.test(calle)) return tx("panel.entre_todos_la", {calle:min});
  if (/^(Andador|Callejón|Retorno|Corredor|Pasaje) /.test(calle)) return tx("panel.entre_todos_el", {calle:min});
  if (/^(Eje|Circuito|Periférico|Boulevard|Viaducto) /.test(calle)) return tx("panel.entre_todos_el", {calle});
  return calle;
}
/* Si la persona elige otra cosa mientras llega el árbol, la escena se quita y el árbol ya no la interrumpe. */
function soltarLlevame(){ if (LLEVANDO) LLEVANDO.soltar(); }
async function llevame(boton){
  if (LLEVANDO) return;
  nuevoTurno();   /* suelta una ubicación pendiente y quita el error anterior */
  const cve = alcaldiaAlAzar(), texto0 = $("omni").value, directo = sinMovimiento() || !HAY_MAPA, desdeInfo = esTel() && PANTALLA === "info", html = boton ? boton.innerHTML : "";
  const enFicha = !!boton && card.contains(boton);
  let escena = null;
  const esta = LLEVANDO = {soltar(){
    if (LLEVANDO !== esta) return; LLEVANDO = null;
    document.body.classList.remove("llevando"); if (escena) escena.quitar();
    if (boton){ boton.removeAttribute("aria-disabled"); boton.removeAttribute("aria-busy"); boton.innerHTML = html; }
    if ($("aviso").classList.contains("t-espera")) $("aviso").hidden = true; }};
  if (boton){ boton.setAttribute("aria-disabled", "true"); boton.setAttribute("aria-busy", "true");
    const ico = boton.querySelector("svg"), gira = el("span", {class:"girando", "aria-hidden":"true"}); if (ico) ico.replaceWith(gira); else boton.prepend(gira); }
  if (directo){ if (!ARB_ALC.has(cve)) aviso(tx("panel.cargando_arboles_de", {alcaldia:munNom(cve)}), "espera"); }
  else { escena = abrirEscena(); document.body.classList.add("llevando");
    if (esTel()) pantalla("mapa"); else if (enFicha) escena.caja.focus({preventScroll:true});
    anunciar(tx("panel.entre_todos", {n:fmt.format(TOTAL)})); }
  /* también es «otra cosa» escribir en el buscador o abrir una ventana */
  const otraCosa = () => { if (LLEVANDO !== esta) return true; if ($("omni").value === texto0 && !VENTANAS.length) return false; esta.soltar(); return true; };
  let arb;
  try { arb = await cargarAlcaldia(cve); } catch (e){
    if (otraCosa()) return;
    if (desdeInfo && escena){ LLEVANDO = null; verInfo(); LLEVANDO = esta; }
    esta.soltar(); if (boton && boton.isConnected) boton.focus({preventScroll:true});
    aviso(e.message, "error", {t:tx("panel.volver_a_intentar"), f:() => llevame(boton && boton.isConnected ? boton : null)}, true); return; }
  if (otraCosa()) return;
  const a = eligeUno(arb, true);
  if (escena){ await escena.mostrar(a); if (otraCosa()) return; }
  LLEVANDO = null; document.body.classList.remove("llevando");   /* desde aquí la escena termina sola */
  if (boton){ boton.removeAttribute("aria-disabled"); boton.removeAttribute("aria-busy"); boton.innerHTML = html; }
  if ($("aviso").classList.contains("t-espera")) $("aviso").hidden = true;
  LLEVADO = a.idc; VISTOS.add(a.idc);
  elegirArbol(a, {volar:true});
  if (desdeInfo) ARBOL_DESDE_INFO = true;   /* «atrás» regresa a la información, de donde se picó el botón */
  if (escena) escena.entrar(a);
}
/* La escena: la ciudad en gris, el texto y, cuando ya se sabe cuál, el árbol en su lugar. Un toque la adelanta. */
function abrirEscena(){
  const img = el("img", {class:"le-ciudad", src:conHuella("img/ciudad.webp"), alt:""}), punto = el("span", {class:"le-punto", "aria-hidden":"true", hidden:true}, el("i"), el("i"));
  const lugar = el("p", {class:"le-lugar"}), texto = el("div", {class:"le-texto"}, el("p", {class:"le-t", texto:tx("panel.entre_todos", {n:fmt.format(TOTAL)})}), lugar);
  const campo = el("div", {class:"le-campo"}, img, punto), caja = el("div", {class:"llevame-escena", tabindex:"-1"}, texto, campo);
  const lista = new Promise(r => { img.onload = r; img.onerror = () => { img.hidden = true; r(); }; setTimeout(r, 1500); });
  let adelantar = () => {}; caja.addEventListener("click", () => adelantar());
  mapEl.parentElement.append(caja);
  /* La imagen abarca CITY en la proyección del mapa (Mercator) y cabe completa en el campo (object-fit:contain). */
  const merc = lat => Math.log(Math.tan(Math.PI / 4 + lat * Math.PI / 360)), [w, s, e, n] = CITY, W = (e - w) * Math.PI / 180, H = merc(n) - merc(s);
  let x = 0, y = 0;
  return {caja, quitar:() => caja.remove(),
    async mostrar(a){
      await lista; if (!caja.isConnected) return;
      const r = campo.getBoundingClientRect(), k = Math.min(r.width / W, r.height / H);
      x = r.width / 2 + ((a.lng - w) * Math.PI / 180 - W / 2) * k; y = r.height / 2 + (merc(n) - merc(a.lat) - H / 2) * k;
      punto.style.left = x + "px"; punto.style.top = y + "px"; punto.hidden = false;
      const calle = calleVer(a), donde = calle ? tx("panel.entre_todos_lugar", {calle:calleConArticulo(calle), colonia:COLONIAS[a.col] ? COLONIAS[a.col].n : munNom(a.mun)}) : "";
      lugar.textContent = donde; if (donde) anunciar(donde);
      await new Promise(r => { adelantar = r; setTimeout(r, 1800); });
    },
    entrar(a){
      const r = campo.getBoundingClientRect(), m = mapEl.getBoundingClientRect(), p = new WebMercatorViewport({...vista, width:m.width, height:m.height}).project([a.lng, a.lat]);
      const mover = "translate(" + (p[0] + m.left - r.left - x) + "px," + (p[1] + m.top - r.top - y) + "px)";
      img.style.transformOrigin = x + "px " + y + "px"; void caja.offsetWidth;
      caja.classList.add("entra"); img.style.transform = mover + " scale(6)"; punto.style.transform = mover;
      setTimeout(() => caja.remove(), 1400);
    }};
}
$("llevame").onclick = () => llevame($("llevame"));
