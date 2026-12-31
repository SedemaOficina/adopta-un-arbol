"""Sin barra de árboles adoptados: el total del inicio y la frase de la colonia (v35).
1. En prueba: varios cuidados, uno, ninguno, un solo árbol, sin árboles, cargando y sin red; la cifra simulada termina con «(Simulado.)».
2. En producción sin conteo del SIA: nunca dice que nadie los cuida, ni cargando, ni ya cargada, ni con un árbol propio cuidado.
3. En producción con conteo (se simula el servicio en app.js): varios, uno y ninguno, sin «(Simulado.)».
4. Inicio, colonia y alcaldía sin barra ni porcentaje, de 320 a 1440 px; nada se sale a lo ancho; una calle se abre con el teclado; lo que oye el lector.
5. Sin competencia entre lugares (v38; Liber, 31 dic): ningún texto compara colonias o alcaldías, y cada dato dice su valor y el promedio de la ciudad.
Uso: python frases.py [1,2,3,4,5]   (sin números, todas)"""
import re, subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from pantallas import FLAGS, LISTO, RAIZ, SITIO, servidor, revisiones
ok, fin = revisiones()
partes = sys.argv[1].split(',') if len(sys.argv) > 1 else list('12345')
# Gancho solo de la prueba: se agrega a la copia de app.js que recibe el navegador, nunca a 10_sitio/
MARCA = 'function fraseColonia(i){'
GANCHO = 'window.__T = {COLONIAS, nCol, conGuardianCol, ARB_ALC};\n' + MARCA
NUNCA = re.compile(r'Ninguno cuidado|Árboles ya cuidados|esperan quien los cuide ·|· [\d,]+ esperan? quien')
FRASE = "(document.querySelector('.cab-frase') || {}).textContent || null"
errs = []

def pagina(b, base, cambios=(), **o):
    ctx = b.new_context(**(o or dict(viewport={'width': 1280, 'height': 800}))); pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    def dar(r):
        t = r.fetch(); js = t.text()
        for a, c in ((MARCA, GANCHO), *cambios):
            assert js.count(a) == 1, a
            js = js.replace(a, c)
        r.fulfill(response=t, body=js)
    pg.route('**/app.js*', dar); return pg
def colonia(pg, i):
    pg.evaluate(f"location.hash = '#colonia-{i}'")
    pg.wait_for_function("i => { const T = window.__T, h = document.querySelector('#answer h2'); return T.ARB_ALC.has(T.COLONIAS[i].m) && h && h.textContent.includes(T.COLONIAS[i].n) && !/Cargando/.test(document.getElementById('answer').textContent) }", arg=i, timeout=90000)
    return pg.evaluate(FRASE)
def n(pg, i): return f"{pg.evaluate('i => window.__T.nCol(i)', i):,}"
ELEGIR = """(g) => { const T = window.__T; return T.COLONIAS.findIndex((c, i) => c && T.ARB_ALC.has(c.m) && T.nCol(i) > 1 && T.conGuardianCol(i) === g) }"""

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS); base, srv = servidor()
    if '1' in partes:
        print('1. Versión de prueba', flush=True)
        pg = pagina(b, base); pg.goto(base + '#colonia-1627'); pg.wait_for_function(LISTO, timeout=90000)
        t = colonia(pg, 1627); g = pg.evaluate('window.__T.conGuardianCol(1627)')
        ok(g > 1 and t == f'En tu colonia hay {n(pg, 1627)} árboles y {g:,} ya tienen quien los cuide. (Simulado.)', f'varios: «{t}»')
        ok(pg.locator('.cab-n').count() == 0, 'el número suelto de la cabecera ya no está')
        # colonias con uno o ningún árbol cuidado en la simulación: se busca en más alcaldías hasta encontrarlas
        for cuantos, frase in ((1, 'En tu colonia hay {n} árboles y 1 ya tiene quien lo cuide. (Simulado.)'), (0, 'En tu colonia hay {n} árboles. Sé la primera persona en cuidar uno.')):
            i = pg.evaluate(ELEGIR, cuantos)
            for m in pg.evaluate("[...new Set(window.__T.COLONIAS.map((c, i) => c && window.__T.nCol(i) > 1 && window.__T.nCol(i) < 12 ? i : null).filter(i => i !== null))]")[:40]:
                if i >= 0: break
                colonia(pg, m); i = pg.evaluate(ELEGIR, cuantos)
            t = colonia(pg, i) if i >= 0 else None
            ok(i >= 0 and t == frase.format(n=n(pg, i)), f'{"uno" if cuantos else "ninguno"}: «{t}»')
        uno, cero = pg.evaluate("[1, 0].map(k => window.__T.COLONIAS.findIndex((c, i) => c && window.__T.nCol(i) === k))")
        if uno >= 0: t = colonia(pg, uno); ok(t == 'En tu colonia hay 1 árbol en el inventario.', f'un solo árbol: «{t}»')
        else: ok(False, 'no hay ninguna colonia con un solo árbol para probar')
        t = colonia(pg, cero); ok(t is None and 'no tiene árboles en el inventario' in pg.inner_text('#answer'), 'sin árboles: sin frase, y el recuadro de siempre'); pg.context.close()
        lento, s2 = servidor(demoras={'/datos/arboles_015.txt': 6}); pg = pagina(b, lento); pg.goto(lento + '#colonia-1627'); pg.wait_for_selector('.cab-frase', timeout=90000)
        t = pg.evaluate(FRASE); carga = 'Cargando' in pg.inner_text('#answer')
        ok(carga and t == f'En tu colonia hay {n(pg, 1627)} árboles. Uno puede ser el tuyo.', f'cargando: «{t}»')
        pg.wait_for_function("/ya tienen/.test(document.querySelector('.cab-frase').textContent)", timeout=60000); ok(True, 'y al llegar los árboles dice cuántos se cuidan'); pg.context.close(); s2.shutdown()
        pg = pagina(b, base); pg.route('**/datos/arboles_*', lambda r: r.abort()); pg.goto(base + '#colonia-1627'); pg.get_by_role('button', name='Volver a intentar').first.wait_for(timeout=90000)
        t = pg.evaluate(FRASE); ok(t and t.endswith('árboles. Uno puede ser el tuyo.'), f'sin red: «{t}»'); pg.context.close()
    if '2' in partes or '3' in partes:
        prod = Path(tmp) / 'prod'
        r = subprocess.run([sys.executable, '-X', 'utf8', str(RAIZ / '02_fuente' / 'armar.py'), '--produccion', '--ensayo', '--destino', str(prod)], capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode: sys.exit(r.stderr[-1000:])
        demoras = {}; bp, s3 = servidor(prod, demoras=demoras)
    if '2' in partes:
        print('2. Producción sin conteo', flush=True)
        demoras['/datos/arboles_015.txt'] = 5; pg = pagina(b, bp); pg.goto(bp + '#colonia-1627'); pg.wait_for_selector('.cab-frase', timeout=90000)
        t = pg.evaluate(FRASE); ok('Cargando' in pg.inner_text('#answer') and t.endswith('Uno puede ser el tuyo.'), f'cargando: «{t}»'); demoras.clear()
        t = colonia(pg, 1627); ok(t == f'En tu colonia hay {n(pg, 1627)} árboles. Uno puede ser el tuyo.', f'cargada: «{t}»')
        x = pg.inner_text('#answer'); ok(not re.search(r'[Nn]adie|primera persona|Simulado|[Nn]inguno', x), 'en la colonia no dice que nadie los cuida')
        uno = pg.evaluate("window.__T.COLONIAS.findIndex((c, i) => c && window.__T.nCol(i) === 1)"); t = colonia(pg, uno); ok(t == 'En tu colonia hay 1 árbol en el inventario.', f'un solo árbol: «{t}»')
        idc = colonia(pg, 1627) and pg.evaluate("window.__T.ARB_ALC.get(window.__T.COLONIAS[1627].m).find(a => a.col === 1627).idc")
        pg.evaluate("i => localStorage.setItem('gda:v1:arboles', JSON.stringify([i]))", idc); pg.reload(wait_until='commit', timeout=90000); pg.wait_for_function(LISTO, timeout=90000)
        t = colonia(pg, 1627); ok(t.endswith('Uno puede ser el tuyo.'), f'con un árbol propio cuidado, igual: «{t}»'); pg.context.close()
    if '3' in partes:
        print('3. Producción con conteo', flush=True)
        for k, frase in ((3, ' y 3 ya tienen quien los cuide.'), (1, ' y 1 ya tiene quien lo cuide.'), (0, '. Sé la primera persona en cuidar uno.')):
            cambios = (('SERVIDOR = null', 'SERVIDOR = true'), ('REG_COL = new Map()', f'REG_COL = new Map([[1627, new Set({list(range(k))})]])'))
            pg = pagina(b, bp, cambios); pg.goto(bp + '#colonia-1627'); pg.wait_for_function(LISTO, timeout=90000)
            t = colonia(pg, 1627); ok(t == f'En tu colonia hay {n(pg, 1627)} árboles{frase}', f'{k}: «{t}»'); pg.context.close()
    if '2' in partes or '3' in partes: s3.shutdown()
    if '4' in partes:
        print('4. Sin barra ni porcentaje, en todos los anchos', flush=True)
        for ancho, alto in ((320, 640), (360, 800), (390, 844), (430, 932), (1440, 900)):
            tel = dict(is_mobile=True, has_touch=True) if ancho < 768 else {}
            pg = pagina(b, base, viewport={'width': ancho, 'height': alto}, **tel); pg.goto(base); pg.wait_for_function(LISTO, timeout=90000)
            h = pg.evaluate("document.querySelector('.heroe-n').textContent")
            bien = [h == '1,639,606 árboles dan vida a las calles de la Ciudad de México. Uno puede ser el tuyo.' and pg.inner_text('.heroe-n b') == '1,639,606']
            for ruta in ('', '#alcaldia-015', '#colonia-1627'):
                if ruta == '#colonia-1627': colonia(pg, 1627)
                elif ruta: pg.evaluate(f"location.hash = '{ruta}'"); pg.wait_for_selector('.lista-col', timeout=60000)
                x = pg.inner_text('#answer')
                bien.append(not NUNCA.search(x) and pg.locator('.barra-g, .barrita, .heroe-t').count() == 0)
                bien.append(pg.evaluate("document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('#answer .heroe-n, #answer .cab, #answer .calle-btn')].every(e => e.scrollWidth <= e.clientWidth + 1)"))
                if ruta: bien.append(pg.locator('.comp-fila').count() == 3)
            ok(all(bien), f'{ancho} px: inicio, alcaldía y colonia con tres datos, sin barra ni porcentaje, nada se sale ({bien})')
            if ancho in (320, 1440):
                calle = pg.locator('.calle-btn').first; nombre = calle.inner_text().replace('\n', ' '); calle.focus(); pg.keyboard.press('Enter')
                pg.wait_for_function("document.activeElement.matches('.calle-btn[aria-expanded=\"true\"]')", timeout=15000)
                ok(re.search(r'\d+ árboles.*ya cuidados?$', nombre), f'{ancho} px: la calle se abre con Enter y conserva el foco; el lector oye «{nombre}»')
                if ancho == 1440:
                    a = pg.locator('#answer .cab').aria_snapshot(); ok(a.index('heading') < a.index('C.P.') < a.index('En tu colonia hay'), 'el lector oye el nombre, la alcaldía y después la frase')
            pg.context.close()
    if '5' in partes:
        print('5. Sin competencia entre lugares', flush=True)
        COMPITE = re.compile(r'frente a(l resto| la ciudad)|(más|menos) (verdes?|calientes?|frescos?|fresca)( que|\b)|entre las (más|menos)|de cada 10 colonias|que el promedio|[Cc]asi igual que', re.I)
        textos = (SITIO / 'textos.js').read_text(encoding='utf-8'); sin_notas = re.sub(r'^\s*//.*$', '', textos, flags=re.M)
        hay = [l.strip()[:90] for l in sin_notas.split('\n') if COMPITE.search(l)]; ok(not hay, 'ningún texto compara lugares: ' + (' / '.join(hay) or 'ninguno'))
        datos = [r'En \d+ de cada 100 metros de la orilla de sus manzanas se ve vegetación\. Promedio de la ciudad: \d+ %\.', r'En los días más calurosos\. Promedio de la ciudad: \d+\.\d\s°C\.', r'En \d+ de cada 100 metros de banqueta hay árboles\. Promedio de la ciudad: \d+ %\.']
        for nom, o in (('computadora', dict(viewport={'width': 1440, 'height': 900})), ('teléfono de 320 px', dict(viewport={'width': 320, 'height': 640}, is_mobile=True, has_touch=True))):
            pg = pagina(b, base, **o); pg.goto(base); pg.wait_for_function(LISTO, timeout=90000)
            for ruta, titulo in (('#alcaldia-015', 'Así está la alcaldía'), ('#colonia-1627', 'Así está tu colonia')):
                if ruta == '#colonia-1627': colonia(pg, 1627)
                else: pg.evaluate(f"location.hash = '{ruta}'"); pg.wait_for_selector('.lista-col', timeout=60000)
                f = pg.evaluate("[...document.querySelectorAll('.comp-fila')].map(x => [x.querySelector('.t strong').textContent, x.querySelector(':scope > p').textContent, x.querySelector('.comp-barra').getAttribute('aria-label'), !!x.querySelector('.comp-barra i') && !!x.querySelector('.comp-barra s'), x.scrollWidth <= x.clientWidth + 1])")
                bien = len(f) == 3 and all(re.fullmatch(d, x[1]) and x[1] in x[2] and x[3] and x[4] for d, x in zip(datos, f)) and f[0][0].split()[0] == re.search(r'\d+', f[0][1]).group(0)
                ok(bien and pg.inner_text('.condicion h3') == titulo and not COMPITE.search(pg.inner_text('#answer')), f'{nom}, «{titulo}»: ' + ' | '.join(x[1] for x in f))
            pg.context.close()
    b.close(); srv.shutdown()
ok(not errs, f'sin errores de página ({errs[:2]})'); fin()
