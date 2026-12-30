/* ================= utilidades ================= */
const $ = id => document.getElementById(id);
const C = window.CONFIG;
/* v31d (Lote 7): cada archivo se pide con la huella de su contenido (?v=…, de CONFIG.HUELLAS, que escribe armar.py). Al publicar una
   versión nueva, quien ya visitó el sitio descarga otra vez solo los archivos que cambiaron, y nunca mezcla uno viejo con uno nuevo. */
const conHuella = ruta => ruta + "?v=" + (C.HUELLAS[ruta] || C.HUELLAS[ruta.replace(/[^/]+$/, "")] || C.VERSION);   /* v32c: o la de su carpeta (datos/uga/) */
const LOGO = conHuella(window.LOGO_INST), EMBLEMA = conHuella(window.EMBLEMA_PAT);
for (const i of document.querySelectorAll(".logo-src")) i.src = LOGO;
/* Textos: todos viven en textos.js (window.TEXTOS). tx("clave") devuelve el texto; tx("clave", {n:3}) cambia {n} por 3. */
if (!window.TEXTOS) throw new Error("No llegó textos.js");   /* v32u (B5-03): antes la página salía con los nombres internos de los textos */
const T = window.TEXTOS;
const tx = (k, d) => { const s = T[k]; if (s == null){ console.error("Falta el texto «" + k + "» en textos.js"); return k; }
  return d ? s.replace(/\{(\w+)\}/g, (m, n) => n in d ? String(d[n]) : m) : s; };
const fmt = new Intl.NumberFormat("es-MX"), fmt0 = new Intl.NumberFormat("es-MX", {maximumFractionDigits:0}), fmt1 = new Intl.NumberFormat("es-MX", {minimumFractionDigits:1, maximumFractionDigits:1});
/* v32i (decisión 14 de la auditoría del 20 oct, E3-09; Liber, 27 nov): la fecha del reconocimiento es la de la Ciudad de México (antes, la de la
   zona horaria del teléfono). Si el navegador no conoce la zona, se usa la del equipo. */
const fechaHoy = () => { const d = new Date(); let dia = d.getDate(), mes = d.getMonth() + 1, anio = d.getFullYear();
  try { const p = Object.fromEntries(new Intl.DateTimeFormat("en-US", {timeZone:"America/Mexico_City", year:"numeric", month:"numeric", day:"numeric"}).formatToParts(d).map(x => [x.type, x.value]));
    dia = +p.day; mes = +p.month; anio = +p.year; } catch {}
  return tx("general.fecha", {dia, mes:tx("general.meses").split(",")[mes - 1], anio}); };
/* v32i (auditoría del 20 oct, B4-05): «reducir movimiento» del sistema; con él, el mapa y la ficha cambian sin animación */
const sinMovimiento = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
/* v30: «1 árbol» en singular (antes «1 árboles») */
const nArb = n => n === 1 ? tx("general.un_arbol") : !n ? tx("general.sin_arboles") : tx("general.n_arboles", {n:fmt.format(n)});   /* v30h: con 0, «aún sin árboles» (decisión de Liber) */
const plano = t => (t || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim();
const esTel = () => matchMedia("(max-width:860px)").matches;
// La ciudad entera: en celular deja libre la franja de la tarjeta de arriba y la columna de botones de la derecha.
const padCiudad = () => esTel() ? {top:70, left:14, right:56, bottom:66} : 20;   /* v29: abajo, el botón «Buscar tu árbol» */
function el(tag, at, ...hijos){
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(at || {})){
    if (v === null || v === undefined || v === false) continue;
    if (k === "class") n.className = v; else if (k === "texto") n.textContent = v;
    else if (k.startsWith("on")) n.addEventListener(k.slice(2), v); else if (k === "style") n.style.cssText = v; else n.setAttribute(k, v === true ? "" : v);
  }
  for (const h of hijos.flat(Infinity)) if (h !== null && h !== undefined && h !== false) n.append(h.nodeType ? h : document.createTextNode(h));
  return n;
}
/* Carga un script de vendor/ solo cuando hace falta (una sola vez). Así jsPDF y el QR no pesan al abrir la página.
   v32c (auditoría del 20 oct, B5-07 y E3-04): con tiempo máximo (15 s) y revisando que el script dejó lo que debe (global). Si tarda o
   llega cortado, se olvida y la próxima vez se vuelve a pedir (antes «Preparando…» esperaba sin fin o recordaba el archivo dañado). */
const cargarScript = (() => { const hechos = {}; return (src, global) => hechos[src] || (hechos[src] = new Promise((ok, mal) => {
  const s = document.createElement("script"), falla = m => { clearTimeout(t); delete hechos[src]; s.remove(); mal(new Error(m + " " + src)); };
  const t = setTimeout(() => falla("Tardó demasiado"), 15000);
  s.src = src; s.onload = () => { clearTimeout(t); if (global && !window[global]) falla("Llegó incompleto"); else ok(); }; s.onerror = () => falla("No se pudo cargar");
  document.head.append(s); })); })();
/* v30 (auditoría): lo leído debe ser del mismo tipo que el valor por omisión (arreglo u objeto); antes, un dato dañado («{}» donde va un
   arreglo) impedía abrir el sitio en ese navegador. */
/* v32 (auditoría del 20 oct, E3-01): guardarLocal dice si pudo guardar. Con el almacenamiento lleno o bloqueado (navegación privada estricta)
   el sitio decía «¡Listo!» y al volver el árbol ya no estaba; ahora avisa (NO_GUARDA, en el paso 2 y en «Mis árboles»). */
let NO_GUARDA = false;
const leerLocal = (k, d) => { let s; try { s = localStorage.getItem(k); } catch { NO_GUARDA = true; return d; }
  try { const v = JSON.parse(s); return v == null || Array.isArray(v) !== Array.isArray(d) || typeof v !== typeof d ? d : v; } catch { return d; } };
const guardarLocal = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch { NO_GUARDA = true; return false; } };
/* Colores: los tokens de css/estilos.css (:root) son la única fuente; el código los lee con css("--token") y hex() los pasa a [r, g, b, a]. */
const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const hex = (h, a = 255) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16), a];
