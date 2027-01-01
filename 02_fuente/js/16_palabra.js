/* ================= la pregunta de una palabra y la nube (v37; Liber, 30 dic 2026) ================= */
/* «¿Qué te da este árbol, en una palabra?», opcional; desde la v39, en el paso 1 (12_cuidar.js). Solo con C.PREGUNTA_PALABRA (00_config.js; apagada en producción).
   Se envían la palabra y la alcaldía del árbol, nada más; en el navegador queda solo que ese árbol ya tiene palabra enviada. La nube es de la
   ciudad o de una alcaldía, nunca de un árbol, colonia o calle. Servicio (por construir) y sus reglas: 04_sia/servicio/. */
const pedirApi = (ruta, op) => { let t; return Promise.race([fetch("api/" + ruta, op), new Promise((_, mal) => { t = setTimeout(() => mal(new Error("Tardó demasiado")), 15000); })]).finally(() => clearTimeout(t)); };
let enviarPalabra = async (palabra, alcaldia) => { const r = await pedirApi("palabras", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({palabra, alcaldia})});
  if (!r.ok) throw Object.assign(new Error("HTTP " + r.status), {noEsPalabra:r.status === 400}); };
let pedirNube = async alc => { const r = await pedirApi("palabras" + (alc ? "?alcaldia=" + alc : "")); if (!r.ok) throw new Error("HTTP " + r.status); return (await r.json()).palabras; };
/* solo-prueba: palabras simuladas, de la lista que se aprueba sola; no se envía nada. Milpa Alta va vacía para ver ese caso. */
const SIM_PALABRAS = "sombra vida frescura calma aire pájaros alegría compañía paz casa color abrigo barrio belleza orgullo silencio memoria infancia descanso esperanza raíces lluvia hogar magia salud".split(" ");
if (C.SIMULAR_GUARDIANES){
  enviarPalabra = async () => { await new Promise(r => setTimeout(r, 300)); if (!navigator.onLine) throw new Error("Sin internet"); };
  pedirNube = async alc => alc === "009" ? [] : SIM_PALABRAS.map((palabra, i) => ({palabra, veces:Math.max(3, Math.round((alc ? 14 : 128) / (1 + i * .22) * (alc ? .5 + simHash(alc + palabra) / 4294967296 : 1)))}))
    .sort((x, y) => y.veces - x.veces).slice(0, alc ? 14 : 60);
}
/* /solo-prueba */
/* La misma regla del servidor (limpiar_palabra): sin espacios ni signos en los extremos, NFC, minúsculas y de 2 a 20 letras.
   Da la palabra; "" si aún no hay nada que avisar (vacío o una letra); null si no es una sola palabra. */
function unaPalabra(t){
  const p = t.normalize("NFC").replace(/^[\s.,;:!¡?¿"«»]+|[\s.,;:!¡?¿"«»]+$/g, "").toLowerCase();
  return /^[a-zñáéíóúü]{2,20}$/.test(p) ? p : /^[a-zñáéíóúü]?$/.test(p) ? "" : null; }
const CON_PALABRA = new Set(leerLocal(CLAVE.palabras, []).filter(x => typeof x === "string"));
const pidePalabra = a => { const e = borradorDe(a).envio; return C.PREGUNTA_PALABRA && !CON_PALABRA.has(a.idc) && !(e && e.res === "enviando"); };
/* v39: se envía al confirmar el paso 1, sin esperar la respuesta: una falla nunca frena el reconocimiento. El resultado queda en el borrador del
   árbol (envio.res: enviando, llego, no_llego o no_es_palabra) y la palabra se conserva hasta que llega. */
function mandarPalabra(a, palabra){ const b = borradorDe(a), v = b.envio = {res:"enviando"};
  v.fin = enviarPalabra(palabra, a.mun).then(() => {
    for (const x of leerLocal(CLAVE.palabras, [])) if (typeof x === "string") CON_PALABRA.add(x);   /* lo que haya guardado otra pestaña */
    CON_PALABRA.add(a.idc); guardarLocal(CLAVE.palabras, [...CON_PALABRA]); b.palabra = ""; v.res = "llego"; },
    x => { console.warn(x); v.res = x.noEsPalabra ? "no_es_palabra" : "no_llego"; });
  return v.fin; }
/* Paso 2: nada si no se escribió; gracias si llegó; si falló, la palabra sigue ahí para reintentar. */
function bloquePalabra(a){
  const b = borradorDe(a);
  if (!C.PREGUNTA_PALABRA || !(CON_PALABRA.has(a.idc) || b.envio)) return null;
  const caja = el("section", {class:"palabra", "aria-labelledby":"t-palabra"});
  const gracias = foco => { const t = el("p", {class:"palabra-t", id:"t-palabra", tabindex:"-1", texto:tx("cuidar.una_palabra_gracias")});
    caja.replaceChildren(t, el("p", {class:"palabra-nota", texto:tx("cuidar.una_palabra_revision")}),
      ...(C.SIMULAR_GUARDIANES ? [el("p", {class:"palabra-nota", texto:tx("cuidar.una_palabra_prueba")})] : []),
      el("button", {type:"button", class:"btn-txt", texto:tx("nube.ver"), onclick:() => abrirNube()}));
    if (foco) t.focus({preventScroll:true}); };
  const reintento = () => {
    const campo = el("input", {type:"text", id:"f-palabra", autocomplete:"off", autocapitalize:"none", enterkeyhint:"send", "aria-describedby":"palabra-nota e-palabra", value:b.palabra || ""});
    const err = el("p", {class:"campo-error", id:"e-palabra", hidden:true}), enviar = el("button", {type:"submit", class:"btn secondary", texto:tx("cuidar.una_palabra_enviar")});
    let ocupado = false;
    const error = t => { if (t){ if (err.hidden || err.dataset.t !== t) err.replaceChildren(linea("alerta"), t); err.dataset.t = t; err.hidden = false; campo.setAttribute("aria-invalid", "true"); } else { err.hidden = true; err.replaceChildren(); campo.removeAttribute("aria-invalid"); } };
    const activo = si => si ? enviar.removeAttribute("aria-disabled") : enviar.setAttribute("aria-disabled", "true");
    const revisar = () => { const p = unaPalabra(campo.value); b.palabra = campo.value; error(p === null ? tx("cuidar.una_palabra_error") : null); activo(!!p && !ocupado); return p; };
    const fallo = () => error(tx(b.envio.res === "no_es_palabra" ? "cuidar.una_palabra_error" : "cuidar.una_palabra_no_llego"));
    campo.addEventListener("input", revisar);
    const mandar = async e => { e.preventDefault(); const p = revisar(); if (!p || ocupado) return;
      ocupado = true; activo(false); enviar.setAttribute("aria-busy", "true"); campo.readOnly = true;
      await mandarPalabra(a, p);
      if (CON_PALABRA.has(a.idc)) return gracias(caja.contains(document.activeElement));
      ocupado = false; campo.readOnly = false; enviar.removeAttribute("aria-busy"); activo(true); fallo(); };
    caja.replaceChildren(el("form", {novalidate:true, onsubmit:mandar}, el("label", {class:"palabra-t", id:"t-palabra", for:"f-palabra", texto:tx("cuidar.una_palabra")}),
      el("div", {class:"palabra-campo"}, campo, enviar), el("div", {"aria-live":"polite"}, err),
      el("p", {class:"palabra-nota", id:"palabra-nota", texto:tx(C.SIMULAR_GUARDIANES ? "cuidar.una_palabra_prueba" : "cuidar.una_palabra_nota")})));
    revisar(); fallo(); };
  if (CON_PALABRA.has(a.idc)) gracias();
  else if (b.envio.res !== "enviando") reintento();
  else { caja.append(el("p", {class:"palabra-t", id:"t-palabra", texto:tx("cuidar.guardando")}));
    b.envio.fin.then(() => { if (!caja.isConnected) return; if (CON_PALABRA.has(a.idc)){ gracias(); anunciar(tx("cuidar.una_palabra_gracias")); } else { reintento(); anunciar($("e-palabra").textContent); } }); }
  return caja;
}
/* La nube: la más repetida al centro. Es un dibujo (aria-hidden); la misma información va en lista. */
function dibujarNube(ps, chica){
  const max = Math.sqrt(ps[0].veces), min = Math.sqrt(ps[ps.length - 1].veces), a = chica ? 15 : 17, z = chica ? 36 : 52, orden = [];
  ps.forEach((p, i) => { const px = a + (z - a) * (max > min ? (Math.sqrt(p.veces) - min) / (max - min) : .4);
    const s = el("span", {class:"n" + i % 4, texto:p.palabra, style:`font-size:min(${px.toFixed(1)}px,calc((100vw - 80px)/${(p.palabra.length * .62).toFixed(1)}))`}); if (i % 2) orden.unshift(s); else orden.push(s); });
  return el("div", {class:"nube" + (chica ? " chica" : ""), "aria-hidden":"true"}, orden);
}
const simulada = () => C.SIMULAR_GUARDIANES ? tx("panel.simulado") : "";
/* En el inicio, después del dato: las diez más repetidas. Sin palabras o sin red, no sale. */
function tarjetaNube(){
  const caja = el("section", {class:"nube-inicio", "aria-labelledby":"t-nube-inicio", hidden:true});
  pedirNube("").then(ps => { if (!ps.length) return;
    caja.append(el("h3", {id:"t-nube-inicio"}, tx("nube.titulo"), C.SIMULAR_GUARDIANES ? el("small", {texto:simulada()}) : null), dibujarNube(ps.slice(0, 10), true),
      el("button", {type:"button", class:"btn-txt", texto:tx("nube.ver"), onclick:() => abrirNube()})); caja.hidden = false; }).catch(() => {});
  return caja;
}
function abrirNube(){
  const caja = el("div", {class:"nube-caja"}), estado = el("p", {class:"nube-estado", role:"status"});
  const elige = el("select", {id:"f-nube"}, el("option", {value:"", texto:tx("general.ciudad_de_mexico")}), ALC.map(x => ({v:x.cve, t:munNom(x.cve)})).sort((x, y) => x.t.localeCompare(y.t, "es")).map(x => el("option", {value:x.v, texto:x.t})));
  let turno = 0;
  const pintar = async () => { const t = ++turno; let ps = null; try { ps = await pedirNube(elige.value); } catch (e) { console.warn(e); } if (t !== turno) return;
    estado.textContent = ps && ps.length ? "" : tx(ps ? "nube.sin_palabras" : "nube.no_llego");
    const abierta = caja.querySelector("details[open]");
    caja.replaceChildren(...(ps && ps.length ? [dibujarNube(ps), el("details", {class:"nube-lista", open:!!abierta}, el("summary", {texto:tx("nube.en_lista")}), el("ol", {}, ps.map(p => el("li", {}, p.palabra + " ", el("small", {texto:fmt.format(p.veces)})))))] : [])); };
  elige.addEventListener("change", pintar);
  $("mc-nube").replaceChildren(el("button", {class:"close", type:"button", "data-cerrar":"", "aria-label":tx("general.cerrar")}, linea("x")),
    el("h2", {id:"t-nube", texto:tx("nube.titulo")}), el("p", {class:"sub", texto:tx("nube.nota") + simulada()}),
    el("div", {class:"campo"}, el("label", {for:"f-nube", texto:tx("nube.elegir")}), elige), estado, caja);
  abrirModal($("m-nube")); pintar();
}
