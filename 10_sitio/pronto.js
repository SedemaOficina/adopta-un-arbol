/* Guardianes de árboles · el panel responde desde el primer segundo (v32g; auditoría del 20 oct, D4-02).
   Con 4G lenta, el resto de la página (deck.gl, 563 KB, y app.js) tarda unos 8 s en llegar, pero el panel se ve desde el primer segundo:
   antes, tocar «Usar mi ubicación» o escribir en el buscador no hacía nada hasta entonces. Este archivo chico va al principio de index.html
   (async: se pide primero y corre en cuanto llega) y atiende el panel mientras tanto:
   - «Usar mi ubicación» se marca como ocupado («Buscando tu ubicación…», que index.html trae en data-buscando) y pide la ubicación de una
     vez, así el permiso y el GPS corren mientras carga lo demás. El resultado queda en window.UBICACION_TEMPRANA y, al terminar de cargar,
     la página sigue desde ahí (99_arranque.js y cercaDeMi en 06_panel.js).
   - Lo que se escriba en el buscador muestra «Cargando…» (data-cargando); al terminar de cargar salen los resultados (99_arranque.js).
   Escucha en el documento porque puede llegar antes que el panel. Va en su propio archivo porque index.html no puede llevar código (política
   de seguridad). armar.py lo copia a 10_sitio/pronto.js; no entra en app.js. */
(() => {
  /* v32u (auditoría del 20 oct, B5-02 y B5-03): si app.js no llega o llega cortado, la página se quedaba en «Preparando el mapa…» para siempre.
     Cuando el navegador termina de cargar (o a los 45 s) y app.js no corrió, sale el mensaje de error que index.html trae en data-error; y el
     panel deja de esperar. cierre.txt usa la misma función cuando el arranque falla. Si app.js llega después, sigue como siempre. */
  /* v33c (B5-12): sin la barra ni «Cargando el mapa» y con «Volver a intentar», que vuelve a cargar la página (sinBoton: no serviría de nada) */
  window.fallaCarga = (texto, sinBoton) => {
    const caja = document.getElementById("loader"), otra = document.getElementById("load-otra");
    if (caja) caja.classList.add("fallo");
    if (otra){ otra.hidden = !!sinBoton; otra.onclick = () => location.reload(); }
    const m = document.getElementById("load-msg"), b = document.getElementById("usar-ubic"), l = document.getElementById("omni-list"), o = document.getElementById("omni");
    if (m) m.textContent = texto || m.dataset.error || "";
    window.CARGA_FALLO = true;
    for (const x of [b, document.getElementById("llevame")]) if (x && x.dataset.h && x.getAttribute("aria-busy")){ x.innerHTML = x.dataset.h; x.removeAttribute("aria-disabled"); x.removeAttribute("aria-busy"); }
    if (l) l.hidden = true;
    if (o) o.setAttribute("aria-expanded", "false");
  };
  const revisar = () => { if (!window.CONFIG) window.fallaCarga(); };   /* CONFIG es lo primero que pone app.js */
  if (document.readyState === "complete") revisar(); else addEventListener("load", revisar);
  setTimeout(revisar, 45000);
  document.addEventListener("click", e => {
    const b = e.target && e.target.closest ? e.target.closest("#usar-ubic") : null;
    if (!b || !navigator.geolocation || window.APP_LISTA || window.UBICACION_TEMPRANA || (window.CARGA_FALLO && !window.CONFIG)) return;   /* ya responde la página, o ya se pidió */
    const t = {pos:null, error:null};
    t.promesa = new Promise(listo => navigator.geolocation.getCurrentPosition(p => { t.pos = p; listo(); }, er => { t.error = er; listo(); },
      {timeout:12000, maximumAge:120000, enableHighAccuracy:false}));
    window.UBICACION_TEMPRANA = t;
    b.dataset.h = b.innerHTML;
    b.setAttribute("aria-disabled", "true"); b.setAttribute("aria-busy", "true");
    const g = document.createElement("span"); g.className = "girando"; g.setAttribute("aria-hidden", "true");
    b.replaceChildren(g, b.dataset.buscando || "");
  });
  /* v36: «Llévame a un árbol» picado antes de tiempo se marca como ocupado y la página sigue con él al terminar de cargar (99_arranque.js) */
  document.addEventListener("click", e => {
    const b = e.target && e.target.closest ? e.target.closest("#llevame") : null;
    if (!b || window.APP_LISTA || window.LLEVAME_TEMPRANO || (window.CARGA_FALLO && !window.CONFIG)) return;
    window.LLEVAME_TEMPRANO = true; b.dataset.h = b.innerHTML;
    b.setAttribute("aria-disabled", "true"); b.setAttribute("aria-busy", "true");
    const g = document.createElement("span"), i = b.querySelector("svg"); g.className = "girando"; g.setAttribute("aria-hidden", "true"); if (i) i.replaceWith(g);
  });
  document.addEventListener("input", e => {
    const o = e.target, l = document.getElementById("omni-list");
    if (window.APP_LISTA || window.CARGA_FALLO || !o || o.id !== "omni" || !l) return;
    const hay = !!o.value.trim(), li = document.createElement("li");
    li.className = "empty"; li.setAttribute("role", "option"); li.setAttribute("aria-disabled", "true"); li.textContent = o.dataset.cargando || "";
    l.replaceChildren(...(hay ? [li] : [])); l.hidden = !hay; o.setAttribute("aria-expanded", String(hay));
  });
})();
