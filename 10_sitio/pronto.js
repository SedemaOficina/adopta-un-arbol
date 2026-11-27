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
  document.addEventListener("click", e => {
    const b = e.target && e.target.closest ? e.target.closest("#usar-ubic") : null;
    if (!b || !navigator.geolocation || window.APP_LISTA || window.UBICACION_TEMPRANA) return;   /* ya responde la página, o ya se pidió */
    const t = {pos:null, error:null};
    t.promesa = new Promise(listo => navigator.geolocation.getCurrentPosition(p => { t.pos = p; listo(); }, er => { t.error = er; listo(); },
      {timeout:12000, maximumAge:120000, enableHighAccuracy:false}));
    window.UBICACION_TEMPRANA = t;
    b.dataset.h = b.innerHTML;
    b.setAttribute("aria-disabled", "true"); b.setAttribute("aria-busy", "true");
    const g = document.createElement("span"); g.className = "girando"; g.setAttribute("aria-hidden", "true");
    b.replaceChildren(g, b.dataset.buscando || "");
  });
  document.addEventListener("input", e => {
    const o = e.target, l = document.getElementById("omni-list");
    if (window.APP_LISTA || !o || o.id !== "omni" || !l) return;
    const hay = !!o.value.trim(), li = document.createElement("li");
    li.className = "empty"; li.setAttribute("role", "option"); li.setAttribute("aria-disabled", "true"); li.textContent = o.dataset.cargando || "";
    l.replaceChildren(...(hay ? [li] : [])); l.hidden = !hay; o.setAttribute("aria-expanded", String(hay));
  });
})();
