/* ================= datos ================= */
const setLoad = (msg, p) => { $("loader").classList.remove("fallo"); $("load-otra").hidden = true;   /* v33c: si app.js llegó tarde, después del aviso de falla */
  $("load-msg").textContent = msg; $("load-bar").style.width = (p * 100) + "%"; };
const deBase64 = t => { const s = atob(t.trim()), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u; };
/* v30g: el trabajo largo (calles y árboles) va por pedazos de ~8 ms y entre uno y otro la pantalla responde (antes se congelaba de 0.5 a 1 s
   en un celular de gama media). ceder() da el turno sin el freno de los temporizadores en pestañas ocultas. */
const ceder = () => window.scheduler && scheduler.yield ? scheduler.yield() : new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => r(); c.port2.postMessage(0); });
const ratos = () => { let t0 = performance.now(); return async () => { if (performance.now() - t0 > 8){ await ceder(); t0 = performance.now(); } }; };
async function deBase64EnRatos(t){ const s = atob(t.trim()), u = new Uint8Array(s.length), pausa = ratos();
  for (let i = 0; i < s.length; i += 65536){ const fin = Math.min(s.length, i + 65536); for (let k = i; k < fin; k++) u[k] = s.charCodeAt(k); await pausa(); }
  return u; }
/* Todo el archivo entra de una vez: en pedazos (Blob.stream) la descompresión espera turno entre cuadro y cuadro del mapa
   y, con el mapa en movimiento, tardaba segundos en lugar de milisegundos (medido en el Lote 4.2). */
async function gunzip(b){ const ds = new DecompressionStream("gzip"), w = ds.writable.getWriter(); w.write(b).catch(() => {}); w.close().catch(() => {}); return new Uint8Array(await new Response(ds.readable).arrayBuffer()); }
/* Lote 4.2: las calles (2.3 MB) se descargan aparte (datos/calles.txt) y en paralelo. El panel y el mapa de alcaldías y colonias
   aparecen sin esperarlas; al llegar, se agregan sus capas, etiquetas, cuadras y el buscador de calles (ver «calles» en el arranque). */
/* v30: los errores que puede ver la persona van en español (textos.js) y marcados con paraPersona; los demás se cambian por uno general (cierre.txt) */
const errorPersona = t => Object.assign(new Error(t), {paraPersona:true});
if (!("DecompressionStream" in window)) throw Object.assign(errorPersona(tx("carga.navegador_viejo")), {sinReintento:true});   /* Safari anterior a 16.4 */
const coloniasTexto = fetch(conHuella("datos/colonias.txt")).then(r => { if (!r.ok) throw errorPersona(tx("carga.error_colonias")); return r.text(); }, () => { throw errorPersona(tx("carga.error_colonias")); });
/* v32c (auditoría del 20 oct, D4-01): las calles se piden después: al terminar el arranque o, si se abrió una liga (árbol, colonia o
   alcaldía), cuando ya llegaron los árboles de su alcaldía (soltarCalles; a más tardar a los 25 s). Antes se pedían al empezar y, con 4G
   lenta, se repartían la red con los árboles: la ficha de la liga de un árbol tardaba unos 30 s. Los nombres de los ejes ya no van en
   colonias.txt: llegan con las calles (datos/nombres_calles.txt). */
let soltarCalles; const PUEDEN_CALLES = new Promise(r => { soltarCalles = r; setTimeout(r, 25000); });
const callesTexto = PUEDEN_CALLES.then(() => Promise.all([fetch(conHuella("datos/calles.txt")), fetch(conHuella("datos/nombres_calles.txt"))]))
  .then(rs => { for (const r of rs) if (!r.ok) throw new Error("HTTP " + r.status); return Promise.all(rs.map(r => r.text())); });
callesTexto.catch(() => {});   // el error se atiende en el arranque
setLoad(tx("carga.descomprimiendo_colonias"), .1);
const P = JSON.parse(new TextDecoder().decode(await gunzip(deBase64(await coloniasTexto))));
P.names = P.names || [];   /* v32c: llegan con las calles */
const Q = P.Q, PROM = P.prom;
setLoad(tx("carga.preparando_el_mapa"), .4); await new Promise(r => setTimeout(r, 16));
/* Ejes de vialidad (INEGI 2020): NF tramos; FN nombre, FC colonia, FS inicio de sus vértices en FPOS (lng, lat). Vacíos hasta que llegan. */
let NF = 0, FN = new Int32Array(0), FC = new Int32Array(0), FS = new Uint32Array(1), FPOS = new Float64Array(0), CALLES_LISTAS = false, CALLES_FALLO = false;
async function leerCalles(raw){
  let rp = 0; const pausa = ratos(); const rv = () => { let res = 0, sh = 0, b; do { b = raw[rp++]; res += (b & 0x7f) * Math.pow(2, sh); sh += 7; } while (b & 0x80); return res % 2 ? -((res + 1) / 2) : res / 2; };
  const nf = rv(), fn = new Int32Array(nf), fc = new Int32Array(nf), fs = new Uint32Array(nf + 1), tmp = new Float64Array(raw.length);
  let px = 0, py = 0, nv = 0;
  for (let i = 0; i < nf; i++){ if ((i & 2047) === 0) await pausa();
    fn[i] = rv(); fc[i] = rv(); const k = rv(); fs[i] = nv; for (let j = 0; j < k; j++){ px += rv(); py += rv(); tmp[2*nv] = px / Q; tmp[2*nv+1] = py / Q; nv++; } }
  fs[nf] = nv; NF = nf; FN = fn; FC = fc; FS = fs; FPOS = tmp.slice(0, nv * 2);
}

const ring = r => r.map(p => [p[0] / Q, p[1] / Q]);
const COLS = P.cols.map(c => ({i:c.i, paths:c.rings.map(ring)}));
const COL_GEO = new Map(); for (const c of COLS){ const a = COL_GEO.get(c.i) || []; a.push(...c.paths); COL_GEO.set(c.i, a); }
const ALC = P.alc.map(a => ({cve:a.cve, nom:a.nom, polys:a.rings.map(ring)}));
const COLONIAS = P.colonias;   // índice = id de colonia; sin prioridad, rezago ni pobreza (decisión del proyecto)
/* v28i: las colonias partidas del catálogo se unieron (colonias_unidas.py); una liga o un lugar guardado con el número de una parte lleva a la que quedó. */
const ALIAS_COL = P.alias || {}, colQueda = i => ALIAS_COL[i] ?? i;
const munNom = m => P.munNames[m];
function bbox(paths){ let w = 180, s = 90, e = -180, n = -90; for (const p of paths) for (const q of p){ if (q[0] < w) w = q[0]; if (q[0] > e) e = q[0]; if (q[1] < s) s = q[1]; if (q[1] > n) n = q[1]; } return [w, s, e, n]; }
function centroCaja(paths){ const b = bbox(paths); return [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2]; }
/* Punto más «adentro» del polígono mayor (lejos de sus bordes): ahí va la etiqueta, aunque la forma sea alargada o en L. */
function centro(paths, N = 24){
  const g = paths.reduce((m, p) => p.length > m.length ? p : m, paths[0]); if (!g || g.length < 4) return centroCaja(paths);
  const [w, s, e, n] = bbox([g]), dx = (e - w) / N, dy = (n - s) / N;
  const dist = (x, y) => { let d = Infinity; for (let i = 0, j = g.length - 1; i < g.length; j = i++){ const [x1, y1] = g[j], [x2, y2] = g[i], vx = x2 - x1, vy = y2 - y1, L = vx * vx + vy * vy;
      let t = L ? ((x - x1) * vx + (y - y1) * vy) / L : 0; t = Math.max(0, Math.min(1, t)); const px = x1 + t * vx - x, py = (y1 + t * vy - y) * 1.05; d = Math.min(d, px * px + py * py); } return d; };
  let mejor = null, md = -1;
  for (let a = 0; a <= N; a++) for (let b = 0; b <= N; b++){ const x = w + a * dx, y = s + b * dy; if (!dentro([x, y], g)) continue; const d = dist(x, y); if (d > md){ md = d; mejor = [x, y]; } }
  if (!mejor) return centroCaja(paths);
  // afinar alrededor del mejor punto
  for (const f of [.5, .25, .12]) for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++){ const x = mejor[0] + a * dx * f, y = mejor[1] + b * dy * f; if (!dentro([x, y], g)) continue; const d = dist(x, y); if (d > md){ md = d; mejor = [x, y]; } }
  return mejor;
}
function dentro(pt, poly){ let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++){ const [xi, yi] = poly[i], [xj, yj] = poly[j]; if ((yi > pt[1]) !== (yj > pt[1]) && pt[0] < (xj - xi) * (pt[1] - yi) / (yj - yi) + xi) c = !c; } return c; }
function coloniaEn(pt){ for (const c of COLS) for (const p of c.paths) if (dentro(pt, p)) return c.i; return null; }
function alcaldiaEn(pt){ for (const a of ALC) for (const p of a.polys) if (dentro(pt, p)) return a.cve; return null; }

/* ================= inventario de arbolado (real) ================= */
/* Capa arbolado_cdmx (corte de diciembre de 2026; claves de cinco dígitos). Un archivo por alcaldía (datos/arboles_<cve>.txt) que se descarga solo al abrirla.
   Por árbol: colonia, posición, UGA y consecutivo (= número del árbol), calle (frente INEGI más cercano) y la toma de Street View. */
const INV = P.inv, ABR2MUN = {"AZC":"002","COY":"003","CUJ":"004","GAM":"005","IZC":"006","IZP":"007","MAC":"008","MLP":"009","AOB":"010","TLH":"011","TLP":"012","XOC":"013","BJU":"014","CUH":"015","MIH":"016","VCA":"017"};
const ARB_ALC = new Map(), CARGANDO = new Map(), FALLO_ALC = new Set();   // FALLO_ALC: alcaldías cuyos árboles no se pudieron descargar (sin internet)
let COL_FR = null;
function frentesDe(c){ if (!COL_FR){ COL_FR = new Map(); for (let i = 0; i < NF; i++){ const a = COL_FR.get(FC[i]); if (a) a.push(i); else COL_FR.set(FC[i], [i]); } } return COL_FR.get(c) || []; }
/* v32c (auditoría del 20 oct, D4-04): los nombres de calle de los árboles ya no van en colonias.txt: llegan con el primer archivo de árboles
   (datos/calles_arboles.txt, se pide al mismo tiempo); si falla, se vuelve a pedir con el siguiente. */
let CALLES_ARB = null;
const callesArboles = () => CALLES_ARB || (CALLES_ARB = fetch(conHuella("datos/calles_arboles.txt")).then(r => { if (!r.ok) throw new Error("HTTP " + r.status); return r.text(); })
  .then(async t => JSON.parse(new TextDecoder().decode(await gunzip(deBase64(t))))).catch(e => { CALLES_ARB = null; throw e; }));
/* Árboles de un archivo (texto en base64, formato heredado del prototipo en Claude; dentro, el binario comprimido) de la alcaldía cve. */
async function leerArboles(t, cve){
  const [b, nombres] = await Promise.all([deBase64EnRatos(t).then(gunzip), callesArboles()]);
  let q = 0; const v = () => { let res = 0, sh = 0, x; do { x = b[q++]; res += (x & 0x7f) * Math.pow(2, sh); sh += 7; } while (x & 0x80); return res % 2 ? -((res + 1) / 2) : res / 2; };
  const n = v(), out = new Array(n), pausa = ratos(); let c = 0, x = 0, y = 0;
  for (let i = 0; i < n; i++){ if ((i & 1023) === 0) await pausa();
    c += v(); x += v(); y += v(); const u = v(), s = v(), calle = v(), cx = v(), cy = v(), h = v(), pt = v(), f = v();
    out[i] = {idc:INV.ugas[u] + "-" + String(s).padStart(5, "0"), lng:x / 1e6, lat:y / 1e6, col:c, mun:cve, calle:calle >= 0 ? nombres[calle] : null,
      cam:[(x + cx) / 1e6, (y + cy) / 1e6], rumbo:h, incl:pt, fecha:INV.fechas[f], pat:null};
  }
  return out;
}
function cargarAlcaldia(cve){
  if (ARB_ALC.has(cve)) return Promise.resolve(ARB_ALC.get(cve));
  if (CARGANDO.has(cve)) return CARGANDO.get(cve);
  const falla = () => errorPersona(tx("carga.error_arboles", {alcaldia:munNom(cve)}));
  callesArboles().catch(() => {});
  const pr = (async () => {
    const r = await fetch(conHuella("datos/arboles_" + cve + ".txt")).catch(() => { throw falla(); });   // sin internet: aviso en español, no «Failed to fetch»
    if (!r.ok) throw falla();
    const out = await r.text().then(t => leerArboles(t, cve)).catch(() => { throw falla(); });   /* v30: descarga cortada o archivo dañado: el mismo aviso */
    const pats = PAT.filter(p => p.mun === cve), porIdc = pats.length ? new Map(out.map(x => [x.idc, x])) : null;   /* v30: con índice (antes se recorría la alcaldía por cada patrimonial) */
    for (const p of pats){
      const t = p.inv && porIdc.get(p.inv);
      if (t) t.pat = p;
      else out.push({idc:p.id, lng:p.lng, lat:p.lat, col:p.col, mun:cve, calle:p.calle, cam:null, rumbo:0, incl:0, fecha:null, pat:p});
    }
    ARB_ALC.set(cve, out); FALLO_ALC.delete(cve); quitarError(tx("carga.error_arboles", {alcaldia:munNom(cve)})); cambiarParciales(out); return out;
  })();
  CARGANDO.set(cve, pr); pr.catch(() => { CARGANDO.delete(cve); FALLO_ALC.add(cve); });
  return pr;
}
/* v32c (auditoría del 20 oct, D4-01; presupuesto de Liber: la ficha por liga en 15 s con 4G lenta): los árboles de una UGA
   (datos/uga/<UGA>.txt, de inventario.py; una parte por alcaldía), unos 16 KB en lugar de los de toda la alcaldía (hasta 1.5 MB). Solo para
   abrir pronto la liga de un árbol: esos objetos llevan parcial y se cambian por los de la alcaldía cuando llegan (cambiarParciales). */
const UGA_CARGADA = new Map();
function cargarUga(uga){
  if (UGA_CARGADA.has(uga)) return UGA_CARGADA.get(uga);
  callesArboles().catch(() => {});
  const pr = fetch(conHuella("datos/uga/" + uga + ".txt")).then(r => { if (!r.ok) throw new Error("HTTP " + r.status); return r.text(); }).then(async t => {
    const out = [];
    for (const linea of t.split("\n")){ const k = linea.indexOf(":"); if (k > 0) out.push(...await leerArboles(linea.slice(k + 1), linea.slice(0, k))); }
    for (const a of out){ a.parcial = true; const p = PAT.find(x => x.inv === a.idc); if (p) a.pat = p; }
    return out; });
  UGA_CARGADA.set(uga, pr); pr.catch(() => UGA_CARGADA.delete(uga));
  return pr;
}
/* Al llegar los árboles de la alcaldía, el árbol que se abrió desde su UGA se cambia por el de la alcaldía (el mismo objeto que usan el mapa
   y la lista del panel), y se abre su cuadra. */
function cambiarParciales(out){
  const viejo = selArb && selArb.parcial ? selArb : null, arriba = ARRIBA && ARRIBA.parcial ? ARRIBA : null; if (!viejo && !arriba) return;
  const por = new Map(out.map(t => [t.idc, t]));
  if (viejo && por.has(viejo.idc)){ selArb = por.get(viejo.idc); if (selArb.col >= 0 && calleAbierta && !cuadraAbierta && selArb.calle) abrirCuadraDe(selArb); }
  if (arriba && por.has(arriba.idc)) ARRIBA = por.get(arriba.idc);
}
/* Árboles patrimoniales (hoja Salida_Publica del padrón): siempre visibles en el mapa, aun sin abrir su alcaldía. */
const PAT = P.pat;
const POR_COL = new Map();
function arbolesDe(c){ if (POR_COL.has(c)) return POR_COL.get(c); const a = ARB_ALC.get(COLONIAS[c] && COLONIAS[c].m); if (!a) return []; const r = a.filter(t => t.col === c); POR_COL.set(c, r); return r; }
/* null: no existe ese árbol. undefined: no se pudieron cargar los árboles de su alcaldía (sin internet); ya se avisó (v28i: antes decía «No encontramos ese árbol»).
   v32 (auditoría del 20 oct, B2-01): se busca en las alcaldías donde la UGA de la clave tiene árboles (INV.ugaAlc, la de más árboles
   primero; casi siempre es una sola). Antes, solo en la de sus tres letras, y la liga de 55,176 árboles (QR, invitar, «Mis árboles») decía
   «No encontramos ese árbol»: cada árbol va en el archivo de la alcaldía de su colonia y hay UGA que cruzan el límite. */
async function buscarIdc(idc){
  const cargar = cve => cargarAlcaldia(cve).catch(e => { aviso(e.message, "error"); return undefined; });
  const p = PAT.find(x => x.id === idc || x.inv === idc); if (p){ const a = await cargar(p.mun); return a ? a.find(t => t.pat === p) || null : a; }
  const uga = idc.replace(/-\d+$/, ""), u = INV.ugas.indexOf(uga), alcs = u >= 0 && INV.ugaAlc ? INV.ugaAlc[u] : [ABR2MUN[idc.slice(0, 3)]].filter(Boolean);
  /* v32c: si ya llegaron los árboles de su alcaldía, de ahí (el mismo objeto que usan el mapa y la lista); si no, del archivo chico de su UGA;
     si ese falla, de la alcaldía, como antes */
  for (const cve of alcs){ const a = ARB_ALC.get(cve), t = a && a.find(x => x.idc === idc); if (t) return t; }
  if (u >= 0 && C.HUELLAS["datos/uga/"]){ const r = await cargarUga(uga).catch(() => null); if (r) return r.find(x => x.idc === idc) || null; }
  for (const cve of alcs){ const a = await cargar(cve); if (!a) return a; const t = a.find(x => x.idc === idc); if (t) return t; }
  return null; }
/* v32c: con la liga de un árbol, su UGA se pide en cuanto se leen las colonias (antes de terminar de armar el mapa) */
{ const m = location.hash.match(/^#arbol-([A-Z]{3}-\d{3})-\d+$/); if (m && INV.ugas.includes(m[1]) && C.HUELLAS["datos/uga/"]) cargarUga(m[1]).catch(() => {}); }

/* Conteos reales del inventario por colonia y alcaldía (vienen en el paquete de datos). */
const nCol = c => (COLONIAS[c] && COLONIAS[c].arb) || 0, nAlc = m => (INV.alc[m] || {arb:0}).arb;
const TOTAL = Object.values(INV.alc).reduce((s, x) => s + x.arb, 0);
/* Cinco tonos de verde por número de árboles, calculados entre las piezas que se comparan (alcaldías entre sí, o las colonias de una alcaldía). */
const VERDES = ["--verdor-1", "--verdor-2", "--verdor-3", "--verdor-4", "--verdor-5"].map(t => hex(css(t)).slice(0, 3));
/* El color del mapa es el verdor de las calles (satélite, igual en toda la ciudad), con cortes fijos para que alcaldías y colonias se lean con la misma escala.
   El número de árboles del inventario NO colorea el mapa: depende de cuánto se ha levantado en cada alcaldía. */
const CORTES_V = [40, 55, 70, 80], SIN_DATO = hex(css("--mapa-sin-dato")).slice(0, 3);
const colorV = v => v == null ? SIN_DATO : VERDES[CORTES_V.filter(x => v >= x).length];
const vAlc = m => (P.alcInd[m] || {}).v, vCol = i => COLONIAS[i] ? COLONIAS[i].v : null;

