/* ================= retrato de la colonia (v34; Liber, 30 dic 2026) ================= */
/* La forma de la colonia dibujada solo con sus árboles, en una imagen para compartir (1080 × 1350), con un QR que trae a esa colonia.
   Se comparte la imagen porque WhatsApp y Facebook muestran la misma vista previa para todas las ligas (no leen lo que va después de «#»).
   Se dibuja en el navegador con los árboles ya cargados: no pide nada más que la librería del QR. */
const RETRATO_MIN = 300;   // con menos árboles salen puntos sueltos, no la forma de la colonia, y no se ofrece
const urlColonia = i => C.URL_SITIO + "#colonia-" + i;
function dibujarRetrato(lz, i){
  const cx = lz.getContext("2d"), W = 1080, H = 1350, PIE = 1130, arb = arbolesDe(i), noche = css("--ficha-noche"), punto = css("--ficha-acento");
  cx.fillStyle = noche; cx.fillRect(0, 0, W, H); cx.fillStyle = "#FFFFFF"; cx.fillRect(0, PIE, W, H - PIE); cx.textBaseline = "alphabetic";
  const nom = COLONIAS[i].n; let tam = 84; cx.font = `700 ${tam}px Cabin`;
  while (tam > 52 && cx.measureText(nom).width > W - 128){ tam -= 4; cx.font = `700 ${tam}px Cabin`; }
  const y0 = escribir(cx, nom, 64, 128, `700 ${tam}px Cabin`, "#FFFFFF", W - 128, 60, 2);
  escribir(cx, tx("retrato.imagen", {n:fmt.format(arb.length)}), 64, y0 + 58, "400 36px Roboto", "#FFFFFF", W - 128);
  /* Unos cuantos árboles mal ubicados, lejos de los demás, no deben encoger el retrato: se encuadra sin el 0.2 % de cada orilla */
  const kx = Math.cos(arb[0].lat * Math.PI / 180), xs = arb.map(a => a.lng * kx).sort((a, b) => a - b), ys = arb.map(a => a.lat).sort((a, b) => a - b);
  const c = Math.floor(arb.length * .002), x0 = xs[c], x1 = xs[xs.length - 1 - c], b0 = ys[c], b1 = ys[ys.length - 1 - c];
  const ar = y0 + 100, al = PIE - 40 - ar, an = W - 120, k = Math.min(an / Math.max(x1 - x0, 1e-6), al / Math.max(b1 - b0, 1e-6));
  const ox = (W - (x1 - x0) * k) / 2, oy = ar + (al - (b1 - b0) * k) / 2;
  const r = Math.max(1.6, Math.min(6, Math.sqrt((x1 - x0) * (b1 - b0) * k * k / arb.length) * .28));
  cx.fillStyle = punto;
  for (const a of arb){ const x = ox + (a.lng * kx - x0) * k, y = oy + (b1 - a.lat) * k; if (x < 20 || x > W - 20 || y < ar - 20 || y > PIE - 20) continue;
    cx.beginPath(); cx.arc(x, y, r, 0, Math.PI * 2); cx.fill(); }
  if (imgLogo.complete && imgLogo.naturalWidth) cx.drawImage(imgLogo, 64, PIE + 36, 700, 700 * imgLogo.naturalHeight / imgLogo.naturalWidth);
  escribir(cx, tx("retrato.invita"), 64, PIE + 172, "600 36px Cabin", IMG.hoja, 700);
  dibujarQR(cx, urlColonia(i), W - 64 - 180, PIE + 20, 180);
}
function abrirRetrato(i){
  const n = fmt.format(arbolesDe(i).length), colonia = conCol(COLONIAS[i].n), url = urlColonia(i);
  const est = el("p", {class:"nota", role:"status"}), estLiga = el("p", {class:"nota", role:"status"});
  const lz = el("canvas", {class:"lienzo", width:"1080", height:"1350", role:"img", "aria-label":tx("retrato.alt", {colonia, n})}), dib = () => dibujarRetrato(lz, i);
  let bajando = false;
  const bajar = async ev => { if (bajando) return; bajando = true; const bt = ev.currentTarget; bt.setAttribute("aria-disabled", "true"); bt.setAttribute("aria-busy", "true"); est.textContent = tx("retrato.preparando");
    try {
      await Promise.allSettled([fuentes, imgLogo.decode(), cargarScript(LIB.qr, "qrcode")]); dib();
      const blob = await new Promise((r, mal) => { setTimeout(() => mal(new Error("El lienzo tardó demasiado")), 60000); lz.toBlob(x => x ? r(x) : mal(new Error("Lienzo sin archivo")), "image/png"); });
      await guardarArchivo(blob, "retrato-" + plano(COLONIAS[i].n).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") + ".png");
      est.textContent = tx(typeof qrcode === "function" ? "retrato.listo" : "retrato.listo_sin_qr");
    } catch (e) { console.error(e); est.textContent = tx("cuidar.no_se_pudo_la_imagen"); }
    finally { bajando = false; bt.removeAttribute("aria-disabled"); bt.removeAttribute("aria-busy"); } };
  const plantilla = tx("retrato.mensaje", {colonia, n});
  $("mc-retrato").replaceChildren(
    el("button", {class:"close", type:"button", "data-cerrar":"", "aria-label":tx("general.cerrar")}, linea("x")),
    el("h2", {id:"t-retrato", texto:tx("retrato.titulo")}), el("p", {class:"sub", texto:tx("retrato.explica")}),
    el("div", {class:"retrato"}, lz, el("div", {class:"retrato-ac"},
      el("button", {type:"button", class:"btn grande", texto:tx("retrato.descargar"), onclick:bajar}), est,
      el("p", {class:"etq-campo", texto:tx("retrato.solo_la_liga")}),
      botonesCompartir(plantilla.replace("{LIGA}", url), plantilla.replace(/:?\s*\{LIGA\}/, ""), url, estLiga), estLiga)));
  abrirModal($("m-retrato")); dib(); fuentes.then(dib); imgLogo.decode().then(dib, () => {}); cargarScript(LIB.qr, "qrcode").then(dib, () => {});
}
