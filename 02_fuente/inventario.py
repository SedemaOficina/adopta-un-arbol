"""Prepara el inventario de arbolado (capa arbolado_cdmx, corte de diciembre de 2026, entregada por Liber el 29 dic 2026) para Guardianes de árboles.
Solo registros 'Árbol'. A cada árbol se le asigna su colonia (punto en polígono) y su calle (la de su frente de manzana INEGI 2020, con su nombre vigente
en las vialidades INEGI MGN 2025; ver calles_2025()).
Salida: un archivo binario comprimido por alcaldía (se descarga solo al abrir esa alcaldía) y conteos reales por colonia y alcaldía."""
import base64
from rutas import META, FRENTES_PKL, INV_PKL, INV_META, DATOS, LIMITES_MGN2025, exigir
exigir(META, FRENTES_PKL, INV_PKL, LIMITES_MGN2025); DATOS.mkdir(parents=True, exist_ok=True)
import pandas as pd, numpy as np, json, pickle, gzip, re
from shapely import points, linestrings, polygons, STRtree
m = json.load(open(META, encoding='utf-8')); Q = m['Q']
fr = pickle.load(open(FRENTES_PKL, 'rb'))
df = pd.read_pickle(INV_PKL)
total = len(df); df = df[df.registro == 'Árbol'].reset_index(drop=True)
KX, KY = 105000.0, 110700.0   # metros por grado (aprox. a 19.4° N), para medir distancias en el plano
X = df.lng.values * KX; Y = df.lat.values * KY
# --- colonia de cada árbol ---
polys, pid = [], []
for c in m['cols']:
    for r in c['rings']:
        a = np.array(r, float) / Q
        if len(a) >= 4: polys.append(polygons(np.c_[a[:, 0] * KX, a[:, 1] * KY])); pid.append(c['i'])
pid = np.array(pid); arbol_pt = points(np.c_[X, Y])
t = STRtree(polys); ia, ip = t.query(arbol_pt, predicate='within')
col = np.full(len(df), -1, np.int32); col[ia] = pid[ip]
print('árboles', len(df), 'de', total, '| sin colonia (dentro de polígono)', int((col < 0).sum()))
# v25h (11 oct 2026): los árboles de banqueta que quedan fuera de un polígono de colonia por pocos metros van a la colonia más cercana (hasta 30 m).
sinc = np.flatnonzero(col < 0)
jn, jp = t.query_nearest(arbol_pt[sinc], max_distance=30, all_matches=False)
col[sinc[jn]] = pid[jp]
print('asignados a la colonia más cercana (<=30 m)', len(jn), '| siguen sin colonia', int((col < 0).sum()))
# v28i: colonias partidas del catálogo (mismo nombre, C.P. y alcaldía) cuentan como una sola (colonias_unidas.py)
from colonias_unidas import tabla as tabla_colonias
UNE = tabla_colonias(m); col = np.where(col >= 0, UNE[np.maximum(col, 0)], -1).astype(np.int32)
print('colonias partidas unidas', int((UNE != np.arange(len(UNE))).sum()))
# --- calle de cada árbol (v28f, decisión de Liber del 11 oct 2026: vialidades INEGI MGN 2025, «variante conservadora») ---
# El frente de manzana INEGI 2020 más cercano (hasta 40 m) dice a qué calle da el árbol. Si esa calle sigue a 80 m o menos en las vialidades
# 2025 (mismo nombre completo o, si no, mismo nombre sin el tipo), se queda esa calle con su nombre 2025; si ya no está (renombrada o trazo
# nuevo), el eje 2025 más cercano hasta 40 m. Así cambia el nombre, no la calle. Medición previa (v28f): 97.7 % igual (medir_calles_2025.py, en la historia del repositorio).
def calles_2025():
    import unicodedata
    from shapely import box, distance
    from vialidades import leer_ejes
    TIPOS, NO_TIPO = m['tipos'], ('Rasgo', 'Otro', 'Ninguno', 'Sin Referencia')
    def nombre(t, n):   # tipo de vialidad + nombre (INEGI), p. ej. «Calle 5», «Avenida Revolución»
        if not n or n.lower().startswith(('ninguno', 'sin nombre')): return ''
        return (t + ' ' + n) if t and t not in NO_TIPO and not n.lower().startswith(t.lower()) else n
    plano = lambda s: ' '.join(unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower().split())
    # Frentes 2020
    fnom = np.array([nombre(TIPOS[f[2]] if 0 <= f[2] < len(TIPOS) else '', m['names'][f[1]] if f[1] >= 0 else '') for f in fr], dtype=object)
    fbase = np.array([plano(m['names'][f[1]]) if f[1] >= 0 else '' for f in fr], dtype=object)
    ia, il = STRtree([linestrings(np.array(f[5], float) / Q * [KX, KY]) for f in fr]).query_nearest(arbol_pt, max_distance=40, all_matches=False)
    fr_de = np.full(len(df), -1); fr_de[ia] = il
    hoy = np.full(len(df), '', dtype=object); hoy[ia] = fnom[il]; A = np.array([plano(x) for x in hoy], dtype=object)
    # Ejes 2025
    ejes = leer_ejes(); EL = np.array([linestrings(np.array(p) * [KX, KY]) for _, _, _, p in ejes], dtype=object)
    enom = np.array([nombre(t, n) for _, t, n, _ in ejes], dtype=object)
    Efull = np.array([plano(x) for x in enom], dtype=object); Ebase = np.array([plano(n) for _, _, n, _ in ejes], dtype=object)
    TE = STRtree(EL)
    ie_, ee_ = TE.query_nearest(arbol_pt, max_distance=40, all_matches=False)
    nuevo = np.full(len(df), '', dtype=object); nuevo[ie_] = enom[ee_]   # sin calle de hoy, o ya no está: el eje 2025 más cercano
    it, ie = TE.query(box(X - 80, Y - 80, X + 80, Y + 80)); d = distance(arbol_pt[it], EL[ie]); ok = d <= 80; it, ie, d = it[ok], ie[ok], d[ok]
    tf = fr_de[it] >= 0
    full = tf & (A[it] != '') & (Efull[ie] == A[it])
    base = tf & ~full & (Ebase[ie] != '') & (Ebase[ie] == fbase[np.maximum(fr_de[it], 0)])
    cand = full | base; k = np.where(full, 0, 1) * 1e6 + d
    o = np.lexsort((k[cand], it[cand])); ci, ce = it[cand][o], ie[cand][o]; pr = np.r_[True, ci[1:] != ci[:-1]]
    nuevo[ci[pr]] = enom[ce[pr]]   # la calle de hoy, con su nombre 2025
    N = np.array([plano(x) for x in nuevo], dtype=object); hoy_ = A != ''
    print('calles 2025: misma calle y nombre', int((hoy_ & (N == A)).sum()), '| otro nombre o calle', int((hoy_ & (N != A) & (N != '')).sum()),
          '| pierden calle', int((hoy_ & (N == '')).sum()), '| ganan calle', int((~hoy_ & (N != '')).sum()))
    CALLES = sorted(set(nuevo) - {''}); cidx = {c: i for i, c in enumerate(CALLES)}
    return CALLES, np.array([cidx.get(x, -1) for x in nuevo], np.int32)
CALLES, calle = calles_2025()
print('con calle', int((calle >= 0).sum()))
# --- Street View: cámara, rumbo e inclinación desde pano_url ---
pv = df.pano_url.str.extract(r'viewpoint=([-\d.]+),([-\d.]+)&heading=([-\d.]+)&pitch=([-\d.]+)').astype(float).values
fechas = sorted(df.pano_date.unique()); fidx = {f: i for i, f in enumerate(fechas)}
ugas = sorted(df.uga.unique()); uidx = {u: i for i, u in enumerate(ugas)}
seq = df.idc.str.rsplit('-', n=1).str[1].astype(int).values
mun_col = {i: c['m'] for i, c in enumerate(m['colonias'])}
mun = np.array([mun_col.get(int(c), '') if c >= 0 else '' for c in col])
# alcaldía de los árboles sin colonia: la del límite MGN 2025 donde están (pendiente 25); la de su UGA solo si caen fuera de la Ciudad
ABR2MUN = {'AZC':'002','COY':'003','CUJ':'004','GAM':'005','IZC':'006','IZP':'007','MAC':'008','MLP':'009','AOB':'010','TLH':'011','TLP':'012','XOC':'013','BJU':'014','CUH':'015','MIH':'016','VCA':'017'}
def alcaldia_por_lugar(ii):
    """Clave de alcaldía (002 a 017) de los árboles ii según el límite MGN 2025; vacía si caen fuera."""
    import io, zipfile, shapefile
    from pyproj import Transformer
    from shapely import transform
    from shapely.geometry import shape
    z = zipfile.ZipFile(LIMITES_MGN2025); lee = lambda e: io.BytesIO(z.read('LimitesAlcaldia.' + e))
    rd = shapefile.Reader(shp=lee('shp'), dbf=lee('dbf'), shx=lee('shx'), encoding='latin-1')
    T = Transformer.from_crs('EPSG:3857', 'EPSG:4326', always_xy=True)
    alc = [transform(shape(s.shape.__geo_interface__), lambda a: np.c_[T.transform(a[:, 0], a[:, 1])]).buffer(0) for s in rd.iterShapeRecords()]
    cve = [str(r['CVEMUN_05'])[-3:] for r in rd.records()]
    out = np.full(len(ii), '', dtype='<U3'); q, k = STRtree(alc).query(points(np.c_[df.lng.values[ii], df.lat.values[ii]]), predicate='within')
    out[q] = np.array(cve)[k]; return out
sin = np.flatnonzero(mun == ''); lugar = alcaldia_por_lugar(sin); uga3 = np.array([ABR2MUN[u.split('-')[0]] for u in df.uga.values[sin]])
mun[sin] = np.where(lugar != '', lugar, uga3)
print('sin colonia: alcaldía por su lugar', int((lugar != '').sum()), '(distinta de la de su UGA', int(((lugar != '') & (lugar != uga3)).sum()), ') | por su UGA', int((lugar == '').sum()))
# v32 (auditoría del 20 oct 2026, B2-01): la clave del árbol empieza con su UGA, pero el árbol va en el archivo de la alcaldía de su colonia,
# y 55,176 árboles son de una UGA que cruza el límite. Para cada UGA, las alcaldías donde tiene árboles (la de más árboles primero): ahí
# busca la página la liga de un árbol (antes solo en la de las tres letras de la clave, y esas ligas decían «No encontramos ese árbol»).
cuenta = pd.crosstab(df.uga.values, mun)
uga_alc = [[k for k, n in cuenta.loc[u].sort_values(ascending=False, kind='stable').items() if n > 0] for u in ugas]
print('UGA con árboles en más de una alcaldía', sum(len(x) > 1 for x in uga_alc), 'de', len(ugas))
def varints(v):
    """Enteros con signo en zigzag y de 7 en 7 bits (el formato que lee 02_datos.js), todos a la vez."""
    v = np.asarray(v, np.int64); v = np.where(v >= 0, v * 2, -v * 2 - 1)
    largo = np.ones(len(v), np.int64)
    for k in range(1, 9): largo += v >= (1 << (7 * k))
    ini = np.cumsum(largo) - largo; o = np.zeros(int(largo.sum()), np.uint8)
    for k in range(int(largo.max())):
        q = largo > k; o[ini[q] + k] = ((v[q] >> (7 * k)) & 0x7f) | np.where(largo[q] > k + 1, 0x80, 0)
    return o.tobytes()
E = 1e6
uga_n = df.uga.map(uidx).values; fecha_n = df.pano_date.map(fidx).values
if np.isnan(pv).any(): raise SystemExit(f'{int(np.isnan(pv).any(1).sum())} árboles sin toma de Street View legible en pano_url')
conteo_col, conteo_alc, tamanos = {}, {}, {}
def codificar(idx):
    """Los árboles idx en el formato que lee la página (02_datos.js, leerArboles), comprimido."""
    idx = idx[np.lexsort((df.lng.values[idx], df.lat.values[idx], col[idx]))]
    ent = lambda x: np.rint(x).astype(np.int64); dif = lambda x: np.diff(x, prepend=0)
    x, y = ent(df.lng.values[idx] * E), ent(df.lat.values[idx] * E); p = pv[idx]
    t = np.c_[dif(col[idx].astype(np.int64)), dif(x), dif(y), uga_n[idx], seq[idx], calle[idx],
              ent(p[:, 1] * E) - x, ent(p[:, 0] * E) - y, ent(p[:, 2]) % 360, ent(p[:, 3]), fecha_n[idx]]
    o = varints(np.r_[len(idx), t.ravel()])
    return gzip.compress(o, 9, mtime=0)
for cve in sorted(set(mun)):
    idx = np.flatnonzero(mun == cve)
    g = codificar(idx); (DATOS / f'arboles_{cve}.txt').write_text(base64.b64encode(g).decode()); tamanos[cve] = len(g)   # la página lee el gzip en base64
    conteo_alc[cve] = int(len(idx))
# v32c (auditoría del 20 oct, D4-01; presupuesto de Liber: la ficha por liga en 15 s con 4G lenta): un archivo chico por UGA (las tres letras
# y el número de la clave del árbol), con sus árboles en el mismo formato, una parte por alcaldía («016:<base64>» por renglón). La liga de un
# árbol pide solo ese (unos 20 KB) en lugar de los árboles de toda la alcaldía (hasta 1.5 MB); los de la alcaldía llegan después.
UGA_DIR = DATOS / 'uga'; UGA_DIR.mkdir(exist_ok=True); ugas_arbol = df.uga.values; tam_uga = []
for u in ugas:
    iu = np.flatnonzero(ugas_arbol == u)
    partes = [f'{cve}:' + base64.b64encode(codificar(iu[mun[iu] == cve])).decode() for cve in sorted(set(mun[iu]))]
    (UGA_DIR / f'{u}.txt').write_text('\n'.join(partes), newline='\n'); tam_uga.append(sum(len(x) for x in partes))   # fin de línea LF, como en git (si no, la huella no coincide)
print('archivos por UGA', len(tam_uga), '| KB: mediana', int(np.median(tam_uga)) // 1024, 'máximo', max(tam_uga) // 1024)
for c in col[col >= 0]: conteo_col[int(c)] = conteo_col.get(int(c), 0) + 1
json.dump(dict(calles=CALLES, fechas=fechas, ugas=ugas, ugaAlc=uga_alc, conteoCol=conteo_col, conteoAlc=conteo_alc, sinColonia=int((col < 0).sum()), registros=total,
               porTipo=df_tipos if False else None), open(INV_META, 'w', encoding='utf-8'), ensure_ascii=False)
print('KB por alcaldía', {k: v // 1024 for k, v in tamanos.items()}, 'total MB', sum(tamanos.values()) / 1e6)
