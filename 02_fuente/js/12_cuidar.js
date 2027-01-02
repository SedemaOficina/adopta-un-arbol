/* ================= cuidar y reconocimiento ================= */
/* Cinco compromisos, uno por letra del ABC: lo que la persona promete es lo mismo que aprende. v39: solo su título; la explicación
   está en la guía de cuidado. */
const COMPROMISOS = [
  {l:"A", t:tx("cuidar.le_doy_agua_en_secas")},
  {l:"B", t:tx("cuidar.cuido_que_su_cajete_respire")},
  {l:"C", t:tx("cuidar.le_dejo_su_hojarasca")},
  {l:"D", t:tx("cuidar.no_lo_podo_ni_lo")},
  {l:"E", t:tx("cuidar.lo_miro_y_aviso_si")}];
/* Borrador del reconocimiento: vive solo en esta página. v30 (auditoría): uno por árbol; antes era uno solo y, al cuidar un segundo árbol,
   su reconocimiento salía con la foto, el nombre del árbol y el mensaje del primero. El nombre y el trato de la persona sí pasan al siguiente. */
const BORRADORES = new Map();
let borrador = {nombre:"", trato:null, nombreArbol:"", carta:"", foto:null};   /* v31: sin trato elegido por omisión (Liber) */
const borradorDe = a => { if (!BORRADORES.has(a.idc)) BORRADORES.set(a.idc, {nombre:borrador.nombre, trato:borrador.trato, nombreArbol:"", carta:"", foto:null}); return BORRADORES.get(a.idc); };
/* Trato: valor fijo y texto en textos.js (antes el texto visible servía de clave en tres tablas) */
const TRATOS = ["guardiana", "guardian", "persona"];
const tratoTx = (t, min) => ({guardiana:min ? tx("cuidar.trato_guardiana_min") : tx("cuidar.trato_guardiana"), guardian:min ? tx("cuidar.trato_guardian_min") : tx("cuidar.trato_guardian"),
  persona:min ? tx("cuidar.trato_persona_min") : tx("cuidar.trato_persona")})[TRATOS.includes(t) ? t : "persona"];
const IMG = {guinda:css("--guinda"), dorado:css("--dorado"), doradoClaro:css("--pat-crema"), gris:css("--ink-2"), tinta:css("--ink"), hoja:css("--verde-musgo"), placa:css("--menta-2"), placaBorde:css("--gris-borde"), pat:css("--pat"), linea:css("--line")};
const imgLogo = new Image(); imgLogo.src = LOGO;
const imgEmblema = new Image();   // se pide solo al abrir el reconocimiento de un árbol patrimonial
/* Librerías que solo se usan al ver o guardar el reconocimiento: se cargan entonces (Lote 5). */
const LIB = {qr:conHuella("vendor/qrcode-generator-1.4.4.js"), pdf:conHuella("vendor/jspdf-4.2.1.umd.min.js")};
const fuentes = Promise.all(["700 76px Cabin", "400 30px Roboto", "500 30px Roboto", "italic 400 30px Roboto"].map(f => document.fonts.load(f))).catch(() => {});
function abrirCuidar(a, paso){
  const m = $("m-cuidar"), mc = $("mc-cuidar"); borrador = borradorDe(a);
  /* solo-prueba: el árbol de ejemplo que «tú ya cuidas» abre con su reconocimiento lleno */
  if (C.SIMULAR_GUARDIANES && !SESION && SIM_MIOS.includes(a.idc) && !borrador.nombre) Object.assign(borrador, {nombre:tx("cuidar.ejemplo_nombre"), trato:"guardiana", nombreArbol:tx("cuidar.ej_la_sombrita").replace(/^Ej\.\s*/, ""), carta:tx("cuidar.ejemplo_mensaje")});
  /* /solo-prueba */
  mc.classList.toggle("es-pat", !!a.pat);
  if (!paso) paso = PROPIOS.has(a.idc) && borrador.nombre ? 2 : 1;
  const est = el("p", {class:"estado", "aria-live":"polite"});
  const cab = (t) => [el("button", {class:"close", type:"button", "data-cerrar":"", "aria-label":tx("general.cerrar")}, linea("x")), el("p", {class:"paso", texto:t})];
  if (paso === 1){
    mc.classList.add("angosta");
    /* v32d (auditoría del 20 oct, C1-02; decisión 8 de Liber, 26 nov): quien ya cuida el árbol no vuelve a comprometerse. En lugar de «Paso 1 de 2 ·
       Vas a cuidar este árbol», la ventana dice «Ya cuidas este árbol», sin compromisos ni casilla, y el botón es «Ver mi reconocimiento». Si
       vuelve otro día, el nombre ya no está (regla 4: no se guarda) y se le dice por qué hay que escribirlo otra vez. La primera oración de
       cuidar.ya_cuidas es el título; lo demás, la explicación. */
    const yaCuida = PROPIOS.has(a.idc), otraVisita = yaCuida && !borrador.nombre;
    /* v32r (B8-01): sin «mirar atrás» en la expresión: los iPhone anteriores a iOS 16.4 rechazaban todo app.js y su aviso nunca salía */
    const [yaTit, ...yaResto] = (tx("cuidar.ya_cuidas").match(/[^.!?]+[.!?]+/g) || [tx("cuidar.ya_cuidas")]).map(s => s.trim());
    const nombre =el("input", {type:"text", id:"f-nombre", maxlength:"60", autocomplete:"name", "aria-required":"true", placeholder:tx("cuidar.ej_fulana_de_tal"), value:borrador.nombre});
    const arbol = el("input", {type:"text", id:"f-arbol", maxlength:"40", placeholder:tx("cuidar.ej_la_sombrita"), value:borrador.nombreArbol});
    const carta = el("textarea", {id:"f-carta", maxlength:"120", rows:"2", placeholder:tx("cuidar.ej_gracias_por_la_sombra"), "aria-describedby":"a-carta"}); carta.value = borrador.carta;
    /* v39 (Liber, 1 ene 2027): la cuenta de caracteres sale solo cuando hay texto */
    const cuenta = el("small", {id:"a-carta"}), contar = () => { const n = carta.value.length; cuenta.textContent = n ? tx("cuidar.caracteres", {n}) : ""; cuenta.hidden = !n; }; contar();
    const crecer = () => { carta.style.height = "auto"; carta.style.height = carta.scrollHeight + "px"; };   /* v31: crece con lo que se escribe, sin barra */
    carta.addEventListener("input", () => { contar(); crecer(); });
    /* v39: la pregunta de una palabra pasó del paso 2 a este (16_palabra.js). No sale si está apagada o si este árbol ya tiene palabra enviada. */
    const palabra = pidePalabra(a) ? el("input", {type:"text", id:"f-palabra", autocomplete:"off", autocapitalize:"none", placeholder:tx("cuidar.ej_palabra"), value:borrador.palabra || ""}) : null;
    /* v36 (Liber, 30 dic): dejar el mensaje en el árbol. Solo sale con algo escrito y empieza sin marcar; si se borra el mensaje, se desmarca.
       Hoy no se envía ni se guarda: solo queda en el borrador de la página. */
    const dejar = C.MENSAJES_AL_ARBOL ? el("input", {type:"checkbox", id:"f-dejar", "aria-describedby":"dejar-nota", checked:borrador.dejar ? true : null}) : null;
    const cajaDejar = dejar && el("div", {class:"dejar"}, el("label", {}, dejar, el("span", {texto:tx("cuidar.dejar_mensaje")})), el("small", {id:"dejar-nota", texto:tx("cuidar.dejar_nota")}));
    if (dejar){ const ver = () => { const hay = !!limpiar(carta.value); cajaDejar.hidden = !hay; if (!hay) dejar.checked = false; borrador.dejar = dejar.checked; if (dejar.checked) prepararRevision(); };
      carta.addEventListener("input", ver); dejar.addEventListener("change", ver); ver(); }
    const foto = el("input", {type:"file", id:"f-foto", accept:"image/*", class:"foto-input", "aria-describedby":"foto-nota"});
    const acepto = el("input", {type:"checkbox", id:"f-acepto", "aria-required":"true"});
    const trato = el("div", {class:"trato", id:"f-trato", role:"radiogroup", "aria-labelledby":"etq-trato", "aria-required":"true"},   /* v30: el nombre lo da su etiqueta visible (antes se decía dos veces) */
      TRATOS.map((t, i) => el("label", {}, el("input", {type:"radio", name:"trato", id:"f-trato-" + i, value:t, checked:t === borrador.trato}), tratoTx(t))));
    /* v30: la foto se puede quitar; si no se puede leer (HEIC en algunos navegadores) se dice; «Confirmar» espera a que termine de cargar.
       v30e: caja punteada «Agregar fotografía» con ícono de cámara; con foto, su miniatura y «Cambiar fotografía» (antes, el nombre del archivo) */
    const opcional = () => el("span", {class:"opcional", texto:" " + tx("cuidar.opcional")});   /* v39: lo que se puede dejar vacío lo dice */
    const icoFoto = el("span", {class:"foto-ico", "aria-hidden":"true"});
    icoFoto.innerHTML = '<svg class="ico-svg" viewBox="0 0 24 24"><path d="M13.5 5h-4L8 7.5H5a2 2 0 0 0-2 2V17a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4.5"/><circle cx="11" cy="13.2" r="3"/><path d="M19 3v5M16.5 5.5h5"/></svg>';
    const mini = el("img", {class:"foto-mini", alt:""}), fotoT = el("span", {class:"foto-t"}), nota = el("small", {id:"foto-nota", class:"foto-nota"});
    const quitar = el("button", {type:"button", class:"btn-txt foto-quitar", texto:tx("cuidar.quitar_foto"), onclick:() => { fotoTurno++; borrador.foto = null; foto.value = ""; etiquetaFoto(); foto.focus(); }});
    const etiquetaFoto = (error) => { const hay = !!borrador.foto;
      fotoT.replaceChildren(...(hay ? [tx("cuidar.cambiar_fotografia")] : [tx("cuidar.agregar_fotografia"), opcional()]));
      icoFoto.hidden = hay; mini.hidden = !hay; if (hay) mini.src = borrador.foto.src; else mini.removeAttribute("src");
      nota.textContent = error || ""; nota.classList.toggle("error", !!error); quitar.hidden = !hay; if (error) anunciar(error); };
    etiquetaFoto();
    let fotoCargando = null, fotoTurno = 0;   /* v32u (auditoría del 20 oct, E3-06): con dos fotos elegidas seguidas queda la última, aunque la primera tarde más en abrirse */
    foto.addEventListener("change", () => { const f = foto.files[0]; if (!f) return;
      /* v33c (auditoría del 20 oct, E3-07): una foto enorme dejaba el teléfono sin memoria; y mientras se abre, se dice */
      if (f.size > 20 * 1024 * 1024){ foto.value = ""; etiquetaFoto(tx("cuidar.foto_pesada")); return; }
      nota.textContent = tx("cuidar.foto_abriendo"); nota.classList.remove("error"); anunciar(tx("cuidar.foto_abriendo"));
      const turno = ++fotoTurno, vieja = () => turno !== fotoTurno;
      fotoCargando = new Promise(listo => { const r = new FileReader();
        r.onload = () => { const im = new Image(); im.onload = () => { if (vieja()) return listo(); borrador.foto = im; etiquetaFoto(); anunciar(tx("cuidar.foto_lista")); listo(); };
          im.onerror = () => { if (vieja()) return listo(); borrador.foto = null; foto.value = ""; etiquetaFoto(tx("cuidar.foto_no_se_pudo")); listo(); }; im.src = r.result; };
        r.onerror = () => { if (vieja()) return listo(); etiquetaFoto(tx("cuidar.foto_no_se_pudo")); listo(); }; r.readAsDataURL(f); }); });
    /* v31 (Liber, con el Estándar de formularios del SIA): al confirmar con alguna obligatoria sin contestar no se envía (FRM-32), cada una muestra
       su mensaje con aria-invalid y aria-describedby (FRM-27, 29) y el foco va al resumen de arriba (FRM-28). El mensaje se quita al contestarla
       (FRM-26). v39 (Liber, 1 ene 2027): sin asteriscos ni su nota; las opcionales dicen «(opcional)» y «(obligatorio)» queda solo para lectores
       de pantalla. */
    const oblig = () => el("span", {class:"solo-lector", texto:tx("cuidar.obligatorio")});
    const errDe = id => el("p", {class:"campo-error", id, hidden:true});
    const errNombre = errDe("e-nombre"), errTrato = errDe("e-trato"), errAcepto = errDe("e-acepto"), errCarta = errDe("e-carta"), errPalabra = errDe("e-palabra");
    const marcar = (ctrl, err, t) => { const d = (ctrl.getAttribute("aria-describedby") || "").split(" ").filter(x => x && x !== err.id);
      if (t){ err.replaceChildren(linea("alerta"), t); err.hidden = false; ctrl.setAttribute("aria-invalid", "true"); d.push(err.id); }
      else { err.hidden = true; err.replaceChildren(); ctrl.removeAttribute("aria-invalid"); }
      if (d.length) ctrl.setAttribute("aria-describedby", d.join(" ")); else ctrl.removeAttribute("aria-describedby"); };
    /* v31c (Liber: «aplica el estándar»): resumen de errores arriba del formulario (FRM-28): recibe el foco, dice cuántas preguntas faltan y
       enlaza a cada una; se actualiza al contestarlas y se quita cuando ya no falta ninguna. */
    const resumen = el("div", {class:"resumen-errores", role:"alert", tabindex:"-1", hidden:true});
    const PREG = [{ctrl:nombre, err:errNombre, foco:() => nombre}, {ctrl:trato, err:errTrato, foco:() => trato.querySelector("input")},
      ...(palabra ? [{ctrl:palabra, err:errPalabra, foco:() => palabra}] : []),
      ...(yaCuida ? [] : [{ctrl:acepto, err:errAcepto, foco:() => acepto}])];
    const pintarResumen = () => { const mal = PREG.filter(p => p.ctrl.getAttribute("aria-invalid") === "true");
      if (!mal.length){ resumen.hidden = true; resumen.replaceChildren(); return 0; }
      resumen.replaceChildren(el("strong", {class:"resumen-errores-titulo", texto:mal.length === 1 ? tx("cuidar.resumen_uno") : tx("cuidar.resumen_varios", {n:mal.length})}),
        el("ul", {class:"resumen-errores-lista"}, mal.map(p => el("li", {}, el("a", {class:"resumen-errores-enlace", href:"#" + p.ctrl.id, texto:p.err.textContent,
          onclick:e => { e.preventDefault(); const f = p.foco(); f.focus({preventScroll:true}); f.scrollIntoView({block:"center"}); }})))));   /* v32 (B4-01): al centro */
      resumen.hidden = false; return mal.length; };
    /* v37: el mensaje que no pasó la revisión se conserva y dice por qué, hasta que se corrige */
    if (mensajeRechazado() && borrador.msj.t === borrador.carta) marcar(carta, errCarta, tx(TX_MENSAJE[borrador.msj.res]));
    carta.addEventListener("input", () => { if (!errCarta.hidden) marcar(carta, errCarta); });
    const alCambiar = () => { if (!resumen.hidden) pintarResumen(); };
    nombre.addEventListener("input", () => { if (limpiar(nombre.value)){ marcar(nombre, errNombre); alCambiar(); } });
    trato.addEventListener("change", () => { marcar(trato, errTrato); alCambiar(); });
    /* v39: avisa mientras se escribe solo si ya no puede ser una palabra; el aviso no se repite con cada letra */
    if (palabra) palabra.addEventListener("input", () => { borrador.palabra = palabra.value; const mal = unaPalabra(palabra.value) === null;
      if (mal !== !errPalabra.hidden){ marcar(palabra, errPalabra, mal ? tx("cuidar.una_palabra_error") : null); alCambiar(); } });
    /* v32 (auditoría del 20 oct, C2-03): lo escrito pasa al borrador al escribirlo (solo en la memoria de la página): al cerrar la ventana sin
       querer (Escape, la X, un toque fuera o «atrás») y volver a abrirla, sigue ahí (antes se perdía todo menos la foto) */
    nombre.addEventListener("input", () => { borrador.nombre = limpiar(nombre.value); });
    arbol.addEventListener("input", () => { borrador.nombreArbol = limpiar(arbol.value); });
    carta.addEventListener("input", () => { borrador.carta = limpiar(carta.value); });
    trato.addEventListener("change", () => { const t = trato.querySelector("input:checked"); borrador.trato = t ? t.value : null; });
    acepto.addEventListener("change", () => { if (acepto.checked){ marcar(acepto, errAcepto); alCambiar(); } });
    let enviando = false;
    const confirmar = async () => {
      if (enviando) return;   /* v30: un doble toque no confirma dos veces (en la etapa 2 contaría doble) */
      const tr = trato.querySelector("input:checked");
      borrador.nombre = limpiar(nombre.value); borrador.nombreArbol = limpiar(arbol.value); borrador.carta = limpiar(carta.value); borrador.trato = tr ? tr.value : null;
      const pal = palabra ? unaPalabra(palabra.value) : "";   /* al confirmar, una letra o un signo sueltos también se avisan: no se pierden en silencio */
      const revisar = [[!borrador.nombre, nombre, errNombre, tx("cuidar.escribe_tu_nombre_como_quieres"), nombre],
        [!tr, trato, errTrato, tx("cuidar.elige_una_opcion"), trato.querySelector("input")],
        ...(palabra ? [[pal === null || (!pal && !!limpiar(palabra.value)), palabra, errPalabra, tx("cuidar.una_palabra_error"), palabra]] : []),
        ...(yaCuida ? [] : [[!acepto.checked, acepto, errAcepto, tx("cuidar.marca_me_comprometo_a_cuidarlo"), acepto]])];
      for (const [mal, ctrl, err, t] of revisar) marcar(ctrl, err, mal ? t : null);
      if (pintarResumen()){ est.textContent = ""; resumen.focus(); return; }   /* FRM-28: el foco va al resumen */
      /* v32d (C2-02, FRM-37): mientras guarda, el botón dice que está ocupado (aria-disabled y aria-busy) y conserva el foco */
      est.textContent = tx("cuidar.guardando"); enviando = true; enviar.setAttribute("aria-disabled", "true"); enviar.setAttribute("aria-busy", "true");
      if (fotoCargando) await Promise.race([fotoCargando, new Promise(r => setTimeout(r, 8000))]);
      /* v37: el resultado se dice en el paso 2 y nunca frena el reconocimiento; un mensaje ya revisado no se manda dos veces */
      if (!(revisarMensaje && dejar && dejar.checked)) borrador.msj = null;
      else if (!borrador.msj || borrador.msj.t !== borrador.carta || borrador.msj.res === "sin_red"){ const t = borrador.carta, bo = borrador; bo.msj = {t, res:await revisarMensaje(t, a).catch(() => "sin_red")}; }
      const r = yaCuida ? "ya" : await registrarGuardian(a); enviando = false;
      if (palabra){ borrador.envio = null; if (pal) mandarPalabra(a, pal); }   /* v39: no se espera; el paso 2 dice si llegó */
      abrirCuidar(a, r === "nuevo" ? 2.1 : 2);
    };
    /* v39 (Liber, 1 ene 2027; cambia la decisión 7 del 26 nov): nada va plegado. Orden: nombre › trato › nombre del árbol › palabra › mensaje ›
       fotografía › compromisos › casilla › aviso corto de privacidad › botón. Sin pie fijo: la casilla va justo debajo de lo que acepta. El
       botón dice lo que hace (FRM-36) y el aviso de privacidad se abre desde la nota de arriba del botón (FRM-56). */
    const casilla = yaCuida ? null : el("div", {class:"campo campo-acepto"},
      el("label", {class:"acepto"}, acepto, el("span", {}, tx("cuidar.me_comprometo_a_cuidarlo"), oblig())), errAcepto);
    const campo = (id, t, ...resto) => el("div", {class:"campo"}, el("label", {for:id}, tx(t), opcional()), resto);
    const privCorta = C.PREGUNTA_PALABRA && C.MENSAJES_AL_ARBOL ? "cuidar.privacidad_corta_palabra" : C.PREGUNTA_PALABRA ? "cuidar.privacidad_corta_solo_palabra"
      : C.MENSAJES_AL_ARBOL ? "cuidar.privacidad_corta_solo_mensaje" : "cuidar.privacidad_corta";
    const enviar = el("button", {type:"submit", class:"btn grande", texto:yaCuida ? tx("ficha.ver_mi_reconocimiento") : tx("cuidar.confirmar_lo_voy_a_cuidar")});
    mc.replaceChildren(...cab(yaCuida ? tx("cuidar.tu_reconocimiento") : tx("cuidar.paso_1_de_2_tu")),
      el("h2", {id:"t-cuidar", texto:yaCuida ? yaTit.replace(/\.$/, "") : a.pat ? tx("cuidar.vas_a_cuidar_patrimonial", {nombre:a.pat.nombre}) : tx("cuidar.vas_a_cuidar_este_arbol")}),
      el("p", {class:"sub", texto:(calleVerTexto(a) ? calleVerTexto(a) + " · " : "") + lugarArbol(a)}),
      ...(otraVisita && yaResto.length ? [el("p", {class:"ya-cuidas", texto:yaResto.join(" ")})] : []),   /* replaceChildren no salta null */
      el("form", {novalidate:true, onsubmit:e => { e.preventDefault(); confirmar(); }},
        resumen,
        el("div", {class:"campo"}, el("label", {for:"f-nombre"}, tx("cuidar.tu_nombre_como_quieres_que"), oblig()), nombre, errNombre),
        el("div", {class:"campo"}, el("span", {class:"etq-campo", id:"etq-trato"}, tx("cuidar.como_te_nombramos"), oblig()), trato, errTrato),
        campo("f-arbol", "cuidar.ponle_nombre_a_tu_arbol", arbol),
        palabra && campo("f-palabra", "cuidar.una_palabra", palabra, el("div", {"aria-live":"polite"}, errPalabra)),
        campo("f-carta", "cuidar.escribele_un_mensaje", carta, errCarta, cuenta, cajaDejar),
        el("div", {class:"campo campo-foto"}, foto, el("label", {for:"f-foto", class:"foto-caja"}, icoFoto, mini, fotoT), nota, quitar),
        yaCuida ? null : el("div", {class:"compromiso"}, el("b", {texto:tx("cuidar.al_cuidarlo_me_propongo")}),
          el("ol", {class:"comp-lista"}, COMPROMISOS.map(c => el("li", {}, el("i", {"aria-hidden":"true", texto:c.l}), el("strong", {texto:c.t}))))),
        casilla,
        el("p", {class:"nota nota-simbolico"}, tx(privCorta) + " ",
          el("button", {type:"button", class:"btn-txt", onclick:() => abrirPrivacidad()}, tx("general.aviso_de_privacidad"))),
        el("div", {class:"enviar"}, enviar, est)));
    abrirModal(m); requestAnimationFrame(crecer); return;
  }
  mc.classList.add("angosta");   /* v32d (C1-03): el paso 2 también en una columna */
  const lz =el("canvas", {class:"lienzo", width:"1650", height:"1275", role:"img", "aria-label":tx("cuidar.tu_reconocimiento")});
  const lzG = el("canvas", {class:"lienzo lienzo-guia", width:"1275", height:"1650", role:"img", "aria-label":tx("cuidar.tu_guia_de_cuidado")});   /* v31b */
  const dib = () => { dibujar(lz, a, est); dibujarGuia(lzG, a); }, n = guardianes(a);
  const verbo = tratoTx(borrador.trato, true);
  /* v30: antes de guardar se espera a las letras, el logo y el QR (sin internet el QR quedaba vacío sin aviso); un toque a la vez.
     v32c (auditoría del 20 oct, B5-07): un toque a la vez por formato (antes, si la librería del QR tardaba, el otro formato tampoco
     respondía) y las librerías con tiempo máximo (cargarScript). E3-03: sin el QR, el mensaje final lo dice (antes decía solo «Listo»). */
  const bajando = new Set();
  /* v32 (auditoría del 20 oct, B4-03): mientras prepara, el botón se marca aria-disabled y no disabled: un botón desactivado suelta el foco,
     que caía a la página, y Escape ya no cerraba la ventana */
  const descargar = formato => async ev => { if (bajando.has(formato)) return; bajando.add(formato); const bt = ev && ev.currentTarget; if (bt){ bt.setAttribute("aria-disabled", "true"); bt.setAttribute("aria-busy", "true"); } est.textContent = tx("cuidar.preparando");
    try {
      await Promise.allSettled([fuentes, imgLogo.decode(), cargarScript(LIB.qr, "qrcode")]); dib();
      const sinQR = typeof qrcode !== "function"; if (sinQR) est.textContent = tx("cuidar.sin_qr");
      /* v31b (Liber): la descarga incluye la guía de cuidado: en PDF, en la segunda hoja; en imagen, como un segundo archivo */
      /* v32u (auditoría del 20 oct, B5-10): si el navegador no puede convertir el lienzo en archivo, lo dice (antes se quedaba en «Preparando…») */
      const png = c => new Promise((r, mal) => { setTimeout(() => mal(new Error("El lienzo tardó demasiado")), 60000); c.toBlob(x => x ? r(x) : mal(new Error("Lienzo sin archivo")), "image/png"); });
      let ok;
      if (formato === "pdf") ok = await guardarPDF(lz, a, est);
      else { ok = await guardarArchivo(await png(lz), "reconocimiento-" + a.idc + ".png");
        await new Promise(r => setTimeout(r, 700));   /* dos descargas seguidas: algunos navegadores no aceptan la segunda al mismo tiempo */
        ok = ok && await guardarArchivo(await png(lzG), "guia-de-cuidado-" + a.idc + ".png"); }
      if (ok) est.textContent = sinQR ? tx("cuidar.listo_sin_qr") : formato === "pdf" ? tx("cuidar.listo_tu_reconocimiento_quedo_guardado") : tx("cuidar.listo_imagenes");
    } catch (e) { console.error(e); est.textContent = tx(formato === "pdf" ? "cuidar.no_se_pudo_preparar_el" : "cuidar.no_se_pudo_la_imagen"); }
    finally { bajando.delete(formato); if (bt){ bt.removeAttribute("aria-disabled"); bt.removeAttribute("aria-busy"); } } };   /* v32d: y aria-busy (FRM-37) */
  /* v31b (Liber): un solo botón «Descargar» que pregunta el formato (antes «Descargar imagen» y «Descargar PDF») */
  const formatos = el("div", {class:"formatos", id:"formatos", hidden:true},
    el("p", {class:"formatos-t", texto:tx("cuidar.en_que_formato")}),
    el("div", {class:"formatos-bts"},
      /* v32d (C2-02, FRM-36): los botones de descarga dicen formato y peso */
      el("button", {type:"button", class:"btn secondary grande", onclick:descargar("png")}, el("b", {texto:tx("cuidar.formato_imagen")}), el("small", {texto:tx("cuidar.formato_imagen_peso")})),
      el("button", {type:"button", class:"btn secondary grande", onclick:descargar("pdf")}, el("b", {texto:tx("cuidar.formato_pdf")}), el("small", {texto:tx("cuidar.formato_pdf_peso")}))),
    el("p", {class:"nota", texto:tx("cuidar.incluye_la_guia")}));
  const btDesc = el("button", {type:"button", class:"btn grande", "aria-expanded":"false", "aria-controls":"formatos", texto:tx("cuidar.descargar"), onclick:() => {
    const abre = formatos.hidden; formatos.hidden = !abre; btDesc.setAttribute("aria-expanded", String(abre)); if (abre) formatos.querySelector("button").focus(); }});
  mc.replaceChildren(...cab(tx("cuidar.paso_2_de_2_tu")),
    el("h2", {id:"t-cuidar", texto:tx("cuidar.listo", {nombre:borrador.nombre, trato:verbo})}),
    el("p", {class:"sub", texto:n <= 1 ? tx("cuidar.eres_la_primera_persona_que") : tx("cuidar.ahora_lo_cuidan", {n})}),
    ...(NO_GUARDA ? [el("p", {class:"aviso-guardar", role:"alert"}, linea("alerta"), tx("mis.no_se_guarda"))] : []),   /* v32 (E3-01) */
    ...avisoMensaje(a),   /* v37 */
    /* v40 (Liber, 1 ene 2027): primero el reconocimiento, luego «Descargar» y compartir; la guía de cuidado y la nube, a un toque (reemplaza el orden
       de la v32d; en el teléfono «Descargar» sigue dentro de la primera vista). */
    el("div", {class:"recono"},
      el("figure", {class:"previa"}, lz),
      el("div", {class:"descargar"}, btDesc, formatos), est, bloquePalabra(a),   /* v37; v39: solo el resultado del envío */
      el("div", {class:"cuentalo"}, el("p", {class:"etq-campo", texto:tx("cuidar.comparte_que_ya_cuidas_este")}), compartir(a, est, true)),
      el("div", {class:"renglones"},
        el("details", {class:"renglon"}, el("summary", {}, el("h3", {texto:tx("guia.como_cuidarlo_el_abc_de")})),
          guiaCuidado(el("figure", {class:"previa-guia"}, lzG, el("figcaption", {texto:tx("cuidar.guia_de_cuidado")})), avisoSecas())),
        C.PREGUNTA_PALABRA ? renglon(tx("nube.titulo"), () => abrirNube(), {id:"renglon-nube"}) : null),
      el("div", {class:"recono-links"}, el("button", {type:"button", class:"btn-txt", texto:tx("cuidar.cambiar_mis_datos"), onclick:() => abrirCuidar(a, 1)}), el("button", {type:"button", class:"btn-txt", "data-cerrar":"", texto:tx("cuidar.volver_al_mapa")}))));
  sinNubeDoble();
  abrirModal(m); dib(); fuentes.then(dib); imgLogo.decode().then(dib, () => {});
  cargarScript(LIB.qr, "qrcode").then(dib, () => {});
  if (a.pat){ if (!imgEmblema.src) imgEmblema.src = EMBLEMA; imgEmblema.decode().then(dib, () => {}); }
  if (paso === 2.1) est.textContent = "";
}
/* v32i (auditoría del 20 oct, E3-05): lo que solo tiene espacios o caracteres invisibles (U+200B y otros de formato, el relleno coreano)
   cuenta como vacío; antes un nombre de un solo U+200B pasaba como escrito y el reconocimiento salía sin nombre. */
function limpiar(s){ return /^[\s\p{Cf}ᅟᅠㅤﾠ]*$/u.test(s) ? "" : s.trim(); }
/* v32i (E3-05): una palabra más ancha que el renglón (un nombre o un mensaje sin espacios) se parte por letras; antes se salía del reconocimiento */
function lineas(cx, t, ancho){ const out = []; let l = "";
  const partir = w => { const ps = []; let p = ""; for (const ch of w){ if (p && cx.measureText(p + ch).width > ancho){ ps.push(p); p = ch; } else p += ch; } if (p) ps.push(p); return ps; };
  for (const w0 of t.split(/\s+/)) for (const w of cx.measureText(w0).width > ancho ? partir(w0) : [w0]){ const p = l ? l + " " + w : w; if (cx.measureText(p).width > ancho && l){ out.push(l); l = w; } else l = p; }
  if (l) out.push(l); return out; }
function escribir(cx, t, x, y, fuente, color, ancho, inter = 40, max = 0){ cx.font = fuente; cx.fillStyle = color; let ls = lineas(cx, t, ancho);
  if (max && ls.length > max){ ls = ls.slice(0, max); ls[max - 1] = ls[max - 1].replace(/»$/, "") + (t.endsWith("»") ? "…»" : "…"); }   /* v30: conserva las comillas de cierre */ ls.forEach((l, i) => cx.fillText(l, x, y + i * inter)); return y + (ls.length - 1) * inter; }
function dibujarQR(cx, url, x, y, tam){
  if (typeof qrcode !== "function"){ cx.strokeStyle = IMG.placaBorde; cx.strokeRect(x, y, tam, tam); return; }
  const qr = qrcode(0, "M"); qr.addData(url); qr.make(); const n = qr.getModuleCount(), m = tam / (n + 2);
  cx.fillStyle = "#fff"; cx.fillRect(x, y, tam, tam); cx.fillStyle = IMG.tinta;
  for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) if (qr.isDark(r, c)) cx.fillRect(Math.round(x + (c + 1) * m), Math.round(y + (r + 1) * m), Math.ceil(m), Math.ceil(m));
}
/* El cuerpo se dibuja con un factor k; si invade el pie se compacta. Solo si ni así cabe se avisa. */
function dibujar(lz, a, est){
  for (const k of [1, .92, .85, .78]) if (!dibujarCon(lz, a, k)){ if (est.dataset.largo){ est.textContent = ""; delete est.dataset.largo; } return; }
  est.textContent = tx("cuidar.el_texto_es_largo_y"); est.dataset.largo = "1";
}
/* Reconocimiento horizontal, tipo diploma (carta horizontal, 1650 × 1275). Patrimonial: morado del registro. */
function dibujarCon(lz, a, k){
  const ACC = a.pat ? IMG.pat : IMG.guinda, FIL = a.pat ? IMG.pat : IMG.dorado;
  const cx = lz.getContext("2d"), b = borrador, W = 1650, H = 1275, CX = W / 2, f = n => Math.round(n * k);
  cx.clearRect(0, 0, W, H); cx.fillStyle = "#FFFFFF"; cx.fillRect(0, 0, W, H); cx.textBaseline = "alphabetic";
  // marco doble
  cx.strokeStyle = ACC; cx.lineWidth = 6; cx.strokeRect(44, 44, W - 88, H - 88);
  cx.strokeStyle = FIL; cx.lineWidth = 2; cx.strokeRect(62, 62, W - 124, H - 124);
  if (imgLogo.complete && imgLogo.naturalWidth){ const lw = 900, lh = lw * imgLogo.naturalHeight / imgLogo.naturalWidth; cx.drawImage(imgLogo, CX - lw / 2, 118, lw, lh); }
  // Árbol patrimonial: el emblema de Árboles Patrimoniales como sello, arriba a la izquierda (el logo institucional sigue al centro)
  if (a.pat && imgEmblema.complete && imgEmblema.naturalWidth) cx.drawImage(imgEmblema, 104, 98, 196, 196 * imgEmblema.naturalHeight / imgEmblema.naturalWidth);
  const centro = (t, y, fuente, color, ancho = 1300, inter = 44, max = 1) => { cx.textAlign = "center"; const r = escribir(cx, t, CX, y, fuente, color, ancho, inter, max); cx.textAlign = "left"; return r; };
  cx.fillStyle = FIL; cx.fillRect(CX - 90, 238, 180, 3);
  cx.save(); cx.font = "600 26px Cabin"; cx.fillStyle = IMG.gris; cx.textAlign = "center"; if ("letterSpacing" in cx) cx.letterSpacing = "6px"; cx.fillText(tx("cuidar.reconocimiento_simbolico"), CX, 300); cx.restore();
  centro(tx("cuidar.se_reconoce_a"), 372, "400 32px Roboto", IMG.gris);
  // nombre, del tamaño que quepa
  /* v30 (auditoría): con foto, el nombre termina antes de ella (la foto va de x 1290 a 1530 y tapaba el final de nombres de unas 20
     letras); si aun a 56 px no cabe, va en dos renglones (antes se cortaba con «…») y lo de abajo baja. */
  const nom = b.nombre || tx("cuidar.tu_nombre"), anchoN = b.foto ? 890 : 1180;
  let tam = f(104), dy = 0; cx.font = `700 ${tam}px Cabin`; while (tam > 56 && cx.measureText(nom).width > anchoN){ tam -= 4; cx.font = `700 ${tam}px Cabin`; }
  if (cx.measureText(nom).width > anchoN){ tam = f(58); dy = 46; centro(nom, 452, `700 ${tam}px Cabin`, b.nombre ? ACC : IMG.placaBorde, anchoN, 62, 2); }
  else centro(nom, 480, `700 ${tam}px Cabin`, b.nombre ? ACC : IMG.placaBorde, anchoN);
  const comoQue = {guardiana:tx("cuidar.como_guardiana_del_arbol"), guardian:tx("cuidar.como_guardian_del_arbol"), persona:tx("cuidar.como_persona_guardiana_del_arbol")}[b.trato] || tx("cuidar.como_guardiana_del_arbol");
  centro(comoQue, 548 + dy, "400 34px Roboto", IMG.tinta);
  const nombreArbol = b.nombreArbol || (a.pat ? a.pat.nombre : "");
  let y = 548 + dy;
  if (nombreArbol){ y = centro("«" + nombreArbol + "»", 628 + dy, `700 ${f(60)}px Cabin`, IMG.tinta, 1300); }
  const lugar = (a.pat ? tx("general.arbol_patrimonial") : "") + (calleVer(a) ? calleVer(a) + " · " : "") + lugarArbol(a);
  y = centro(lugar, y + 56, "400 26px Roboto", IMG.gris, 1300, 32, 2);
  if (b.carta){ y = centro("«" + b.carta + "»", y + 64, `italic 400 ${f(32)}px Roboto`, IMG.tinta, 1100, f(42), 2); }
  // foto (opcional), en círculo a la derecha del nombre
  if (b.foto){ const im = b.foto, l = Math.min(im.naturalWidth, im.naturalHeight), r = 120, fx = W - 120 - 2 * r, fy = 330;
    cx.save(); cx.beginPath(); cx.arc(fx + r, fy + r, r, 0, Math.PI * 2); cx.clip(); cx.drawImage(im, (im.naturalWidth - l) / 2, (im.naturalHeight - l) / 2, l, l, fx, fy, 2 * r, 2 * r); cx.restore();
    cx.strokeStyle = FIL; cx.lineWidth = 4; cx.beginPath(); cx.arc(fx + r, fy + r, r, 0, Math.PI * 2); cx.stroke(); }
  // pie: compromisos · fecha · QR
  const yb = 930;
  cx.fillStyle = IMG.linea; cx.fillRect(120, yb - 40, W - 240, 2);
  escribir(cx, tx("cuidar.al_cuidarlo_me_propongo_2"), 130, yb + 10, "700 26px Cabin", IMG.tinta, 520);
  cx.font = "400 24px Roboto";
  COMPROMISOS.forEach((c, i) => { const yy = yb + 50 + i * 34; cx.fillStyle = ACC; cx.beginPath(); cx.arc(144, yy - 8, 13, 0, Math.PI * 2); cx.fill();
    cx.fillStyle = "#FFFFFF"; cx.font = "700 16px Cabin"; cx.textAlign = "center"; cx.fillText(c.l, 144, yy - 2); cx.textAlign = "left";
    cx.fillStyle = IMG.tinta; cx.font = "400 23px Roboto"; cx.fillText(c.t, 168, yy); });
  centro(fechaHoy(), yb + 70, "500 30px Roboto", IMG.tinta);
  cx.fillStyle = IMG.tinta; cx.fillRect(CX - 170, yb + 90, 340, 1.5);
  centro(tx("general.ciudad_de_mexico"), yb + 124, "400 22px Roboto", IMG.gris);
  const q = 170, qx = W - 130 - q, qy = yb - 14;
  dibujarQR(cx, urlArbol(a), qx, qy, q);
  cx.textAlign = "center"; escribir(cx, tx("cuidar.visita_tu_arbol"), qx + q / 2, qy + q + 30, "400 20px Roboto", IMG.gris, 220); cx.textAlign = "left";
  centro(tx("cuidar.reconocimiento_simbolico_no_otorga_derechos"), H - 92, "400 19px Roboto", IMG.gris, 1300);
  return y > yb - 70;
}
/* PDF tamaño carta: página 1, el reconocimiento; página 2, el ABC de tu árbol. */
async function guardarPDF(lz, a, est){
  try { await cargarScript(LIB.pdf, "jspdf"); } catch {}
  if (!window.jspdf){ est.textContent = tx("cuidar.no_se_pudo_preparar_el"); return false; }
  const doc = new window.jspdf.jsPDF({unit:"mm", format:"letter", orientation:"landscape"}), W = 215.9;
  doc.addImage(lz.toDataURL("image/png"), "PNG", 0, 0, 279.4, 215.9, undefined, "FAST");   // comprimida sin pérdida (sin esto el PDF pesaba 8 MB)
  doc.addPage("letter", "portrait");
  /* v30 (auditoría): colores del tablero (antes escritos a mano y algunos fuera de él); en un patrimonial, jacarandá como su hoja 1 */
  const ACC = a.pat ? IMG.pat : IMG.guinda, GRIS = IMG.gris, TINTA = IMG.tinta;
  doc.setDrawColor(ACC); doc.setLineWidth(1); doc.line(20, 20, W - 20, 20);
  doc.setFont("helvetica", "bold"); doc.setFontSize(22); doc.setTextColor(ACC); doc.text(tx("general.el_abc_de_tu_arbol"), 20, 34);
  doc.setFont("helvetica", "normal"); doc.setFontSize(11); doc.setTextColor(GRIS);
  doc.text((calleVerTexto(a) ? calleVerTexto(a) + ", " : "") + lugarArbol(a) + ".", 20, 43, {maxWidth:W - 40});
  let y = 56;
  for (const r of ABC){
    doc.setFillColor(css("--hoja")); doc.circle(26, y - 1.5, 5.5, "F");
    doc.setFont("helvetica", "bold"); doc.setFontSize(13); doc.setTextColor("#FFFFFF"); doc.text(r.l, 26, y + .3, {align:"center"});
    doc.setTextColor(TINTA); doc.text(r.t, 37, y);
    doc.setFont("helvetica", "normal"); doc.setFontSize(10); doc.setTextColor(GRIS);
    const ls = doc.splitTextToSize(r.largo, W - 57); doc.text(ls, 37, y + 5.5); y += 12 + ls.length * 4.4;
  }
  // Recuadro con lo que no se hace, a todo el ancho (v32r: sin «Avisa si ves»; en media caja el renglón de la poda no cabe: aquí el texto no se parte)
  const caja = (x, w, titulo, items, color, fondo) => {
    const alto = 11 + items.length * 4.6;
    doc.setFillColor(fondo); doc.roundedRect(x, y, w, alto, 3, 3, "F");
    doc.setFont("helvetica", "bold"); doc.setFontSize(10.5); doc.setTextColor(color); doc.text(titulo, x + 4, y + 6.5);
    doc.setFont("helvetica", "normal"); doc.setFontSize(9.5); doc.setTextColor(css("--tinta-suave"));
    items.forEach((t, i) => doc.text("· " + t, x + 4, y + 12 + i * 4.6));
    return alto;
  };
  if (y > 212){ doc.addPage("letter", "portrait"); y = 28; }
  y += 2;
  y += caja(20, W - 40, tx("general.aunque_parezca_cuidado_no"), NO_HACER, ACC, css("--guinda-velo"));
  doc.setFont("helvetica", "normal"); doc.setFontSize(8.5); doc.setTextColor(GRIS);
  doc.text(tx("cuidar.reconocimiento_simbolico_no_otorga_derechos_2"), 20, 262, {maxWidth:W - 40});
  doc.text(tx("cuidar.secretaria_del_medio_ambiente_de"), 20, 270);
  return guardarArchivo(doc.output("blob"), "reconocimiento-" + a.idc + ".pdf");
}
/* v31b: la guía de cuidado como imagen (el segundo archivo al descargar en imagen), con el contenido de la hoja 2 del PDF y las letras del
   sitio. Carta vertical a 150 ppp (1275 px de ancho), medidas en milímetros y puntos como en el PDF; si no cabe, la imagen crece hacia abajo. */
function dibujarGuia(cv, a){
  const s = 1275 / 215.9, pt = 150 / 72, W = 215.9, cx = cv.getContext("2d");
  const ACC = a.pat ? IMG.pat : IMG.guinda, GRIS = IMG.gris, TINTA = IMG.tinta, SUAVE = css("--tinta-suave");
  const f = (peso, tam, fam) => peso + " " + Math.round(tam * pt) + "px " + fam + ", sans-serif";
  const pasada = pintar => {
    const txt = (t, x, y, fuente, color, alinear) => { if (!pintar) return; cx.font = fuente; cx.fillStyle = color; cx.textAlign = alinear || "left"; cx.fillText(t, x * s, y * s); };
    const parrafo = (t, x, y, ancho, fuente, color, inter) => { cx.font = fuente; const ls = lineas(cx, t, ancho * s);
      if (pintar){ cx.fillStyle = color; cx.textAlign = "left"; ls.forEach((l, i) => cx.fillText(l, x * s, (y + i * inter) * s)); } return ls.length; };
    if (pintar){ cx.fillStyle = "#FFFFFF"; cx.fillRect(0, 0, cv.width, cv.height); cx.strokeStyle = ACC; cx.lineWidth = s; cx.beginPath(); cx.moveTo(20 * s, 20 * s); cx.lineTo((W - 20) * s, 20 * s); cx.stroke(); }
    cx.textBaseline = "alphabetic";
    txt(tx("general.el_abc_de_tu_arbol"), 20, 34, f("700", 22, "Cabin"), ACC);
    const lugar = (calleVerTexto(a) ? calleVerTexto(a) + ", " : "") + lugarArbol(a) + ".";
    let y = 43 + (parrafo(lugar, 20, 43, W - 40, f("400", 11, "Roboto"), GRIS, 5) - 1) * 5 + 13;
    for (const r of ABC){
      if (pintar){ cx.fillStyle = css("--hoja"); cx.beginPath(); cx.arc(26 * s, (y - 1.5) * s, 5.5 * s, 0, 2 * Math.PI); cx.fill();
        cx.textBaseline = "middle"; txt(r.l, 26, y - 1.4, f("700", 13, "Cabin"), "#FFFFFF", "center"); cx.textBaseline = "alphabetic"; }
      txt(r.t, 37, y, f("700", 13, "Cabin"), TINTA);
      y += 12 + parrafo(r.largo, 37, y + 5.5, W - 57, f("400", 10, "Roboto"), GRIS, 4.4) * 4.4;
    }
    y += 2;
    const caja = (x, w, titulo, items, color, fondo) => {
      cx.font = f("400", 9.5, "Roboto"); const ls = items.map(t => lineas(cx, "· " + t, (w - 8) * s)), nl = ls.reduce((n, l) => n + l.length, 0);
      const alto = 13 + nl * 4.6;
      if (pintar){ cx.fillStyle = fondo; cx.beginPath(); if (cx.roundRect) cx.roundRect(x * s, y * s, w * s, alto * s, 3 * s); else cx.rect(x * s, y * s, w * s, alto * s); cx.fill(); }
      txt(titulo, x + 4, y + 6.5, f("700", 10.5, "Cabin"), color);
      let k = 0; for (const l of ls) for (const ln of l){ txt(ln, x + 4, y + 12 + k * 4.6, f("400", 9.5, "Roboto"), SUAVE); k++; }
      return alto; };
    y += caja(20, W - 40, tx("general.aunque_parezca_cuidado_no"), NO_HACER, ACC, css("--guinda-velo")) + 10;
    y += (parrafo(tx("cuidar.reconocimiento_simbolico_no_otorga_derechos_2"), 20, y, W - 40, f("400", 8.5, "Roboto"), GRIS, 4) - 1) * 4 + 6;
    txt(tx("cuidar.secretaria_del_medio_ambiente_de"), 20, y, f("400", 8.5, "Roboto"), GRIS);
    y += 6;
    if (imgLogo.complete && imgLogo.naturalWidth){ const lw = 110, lh = lw * imgLogo.naturalHeight / imgLogo.naturalWidth; if (pintar) cx.drawImage(imgLogo, 20 * s, y * s, lw * s, lh * s); y += lh; }
    return y + 14; };
  const alto = Math.max(1650, Math.ceil(pasada(false) * s)); if (cv.height !== alto) cv.height = alto;
  pasada(true);
}
/* Descarga con un enlace temporal. */
async function guardarArchivo(blob, archivo){
  const u = URL.createObjectURL(blob), aa = el("a", {href:u, download:archivo}); document.body.append(aa); aa.click(); aa.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000);   /* v30: 60 s (con 2 s algunos celulares no alcanzaban a guardar) */
  return true;
}

