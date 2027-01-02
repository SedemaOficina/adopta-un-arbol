"""«Lo que le han escrito» (v36). Hasta la v37 se llamaba llevame.py y revisaba también «Llévame a un árbol», que Liber quitó el 31 dic 2026 (v38).
1. El inicio sin «Llévame a un árbol», de 320 a 1440 px: ni botón, ni nota, ni textos, ni imagen, y sin hueco debajo del buscador; también con una colonia elegida.
2 y 3. De 320 a 430 px y 1440: la ficha con mensajes no se sale a lo ancho, el renglón «Árboles con mensaje» (v40), su botón para apagarlo de 44 px y axe.
4 y 5. Mensajes, en computadora y teléfono: hasta tres y simulados, sin sección si no tiene, renglón que deja solo esos árboles en el mapa y botón que los regresa, casilla que sale al
   escribir, empieza sin marcar y no envía ni guarda nada.
6. La versión de producción no trae mensajes simulados ni nada de esa parte.
Uso: python mensajes.py [1,2,…,6]   (sin números, todas; cada parte tarda menos de un minuto)"""
import re, subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from pantallas import FLAGS, LISTO, RAIZ, servidor, revisiones
ok, fin = revisiones()
partes = sys.argv[1].split(',') if len(sys.argv) > 1 else list('123456')
AXE = Path(__file__).parent / 'node_modules' / 'axe-core' / 'axe.min.js'
# Gancho solo de la prueba: se agrega a la copia de app.js que recibe el navegador, nunca a 10_sitio/
MARCA = 'const fraseColonia = i =>'
GANCHO = 'window.__T = {arb:() => selArb, guardianes, sePuedeCuidar, ARB_ALC, mensajesDe:a => mensajesDe(a), capas:() => ULT_L.map(l => [l.id, l.props.visible, l.props.data && l.props.data.length])};\n' + MARCA
errs = []
PC = dict(viewport={'width': 1440, 'height': 900}); CEL = dict(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
def pagina(b, base, h='', listo=True, **o):
    ctx = b.new_context(locale='es-MX', **(o or PC)); pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.pedidos = []
    pg.on('request', lambda q: pg.pedidos.append(q.url))
    def dar(r):
        t = r.fetch(); js = t.text(); assert js.count(MARCA) == 1; r.fulfill(response=t, body=js.replace(MARCA, GANCHO))
    pg.route('**/app.js*', dar); pg.goto(base + h)
    if listo: pg.wait_for_function("document.getElementById('loader').hidden", timeout=30000); pg.wait_for_timeout(600)
    return pg
def ancho(pg): return pg.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
def axe(pg):
    pg.add_script_tag(path=str(AXE))
    return [v['id'] + ' ' + v['nodes'][0]['target'][0] for v in pg.evaluate("axe.run(document, {resultTypes:['violations'], runOnly:{type:'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}})")['violations']]

with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS); base, srv = servidor()
    if '1' in partes:
        print('1. El inicio sin «Llévame a un árbol»', flush=True)
        sitio = RAIZ / '10_sitio'; todo = ''.join((sitio / f).read_text(encoding='utf-8') for f in ('index.html', 'app.js', 'app.css', 'textos.js', 'pronto.js'))
        hay = re.findall(r'[Ll]l[eé]vame|LLEVA\w+|ciudad\.webp|Ver otro árbol|Uno cerca de mí|entre_todos', todo); ok(not hay and not (sitio / 'img' / 'ciudad.webp').exists(), 'no queda nada en los archivos: ' + (', '.join(sorted(set(hay))) or 'nada'))
        for w, h in ((320, 568), (360, 800), (390, 844), (430, 932), (1440, 900)):
            pg = pagina(b, base, **(PC if w == 1440 else dict(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True)))
            # del buscador a lo primero que se ve debajo; y lo último visible de la entrada es el buscador
            d = pg.evaluate("(() => { const q = document.querySelector('.query'), v = [...q.children].filter(x => x.getBoundingClientRect().height), u = v[v.length - 1], p = document.querySelector('#answer > *'); return [u.className, Math.round(p.getBoundingClientRect().top - document.getElementById('omni').getBoundingClientRect().bottom)]; })()")
            ok(d[0] == 'combo' and 0 <= d[1] <= 40 and ancho(pg), f'{w} px: después del buscador sigue el texto del inicio, a {d[1]} px'); pg.context.close()
        for nom, o in (('computadora', PC), ('teléfono', CEL)):
            pg = pagina(b, base, '#colonia-1627', **o); pg.wait_for_function("document.querySelector('#answer h2, #answer h3')", timeout=60000); pg.wait_for_timeout(500)
            d = pg.evaluate("(() => { const r = document.querySelector('#answer > *').getBoundingClientRect(), b = document.getElementById('panel-body').getBoundingClientRect(); return Math.round(r.top - b.top); })()")
            ok(pg.locator('.query').is_hidden() and pg.inner_text('#answer .volver').strip().endswith('Buscar en otro lugar') and -8 <= d <= 110 and ancho(pg), f'{nom}, con una colonia elegida: en lugar del buscador, «Buscar en otro lugar», sin hueco ({d} px)'); pg.context.close()
    for num, tams in (('2', ((320, 568), (360, 800))), ('3', ((430, 932), (1440, 900)))):
        if num not in partes: continue
        print(num + '. Tamaños de la ficha con mensajes', flush=True)
        for w, h in tams:
            pg = pagina(b, base, '#arbol-MIH-029-01545', **(PC if w == 1440 else dict(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True)))
            pg.wait_for_selector('#card:not([hidden])', timeout=60000); pg.wait_for_timeout(1500); bien = [ancho(pg), pg.locator('#con-mensaje:visible').count() == 0]   # v40: apagado no se ve
            if w != 1440: pg.locator('.ficha-grip').click(); pg.wait_for_timeout(500); bien.append(ancho(pg))
            bien.append(pg.locator('.escrito li').count() == 2)
            if w in (320, 1440): v = axe(pg); ok(not v, 'axe sin hallazgos en la ficha: ' + (', '.join(v) or 'ninguno'))
            # (anterior a la v40: en el teléfono, el mapa solo no tiene título; pendientes.md)
            # v40: el filtro se enciende en un renglón del panel y, encendido, se apaga en el mapa
            pg.evaluate("location.hash = '#colonia-1693'"); pg.wait_for_selector('#filtro', state='attached', timeout=60000); pg.wait_for_timeout(800)
            if w != 1440 and pg.evaluate("document.body.classList.contains('ver-mapa')"): pg.click('#ver-info'); pg.wait_for_timeout(400)
            pg.get_by_role('button', name='Árboles con mensaje').first.click(); pg.wait_for_selector('#con-mensaje:visible', timeout=10000); pg.wait_for_timeout(1500)
            alto = pg.evaluate("Math.round(document.getElementById('con-mensaje').getBoundingClientRect().height)"); bien += [ancho(pg), pg.evaluate("document.body.classList.contains('ver-mapa')") or w == 1440]
            ok(all(bien) and alto >= 44, f'{w} px: nada se sale, los mensajes se leen, el renglón lleva al mapa y el botón para apagarlo mide {alto} px ({bien})')
            if w in (320, 1440): v = [x for x in axe(pg) if w == 1440 or not x.startswith('page-has-heading-one')]; ok(not v, 'axe sin hallazgos con el filtro encendido: ' + (', '.join(v) or 'ninguno'))
            pg.context.close()
    for num, nom, o in (('4', 'computadora', PC), ('5', 'teléfono', CEL)):
        if num in partes:
            print(num + '. Mensajes, ' + nom, flush=True); pg = pagina(b, base, '#arbol-MIH-029-01545', **o); pg.wait_for_function(LISTO, timeout=90000); pg.wait_for_function("window.__T.arb() && window.__T.ARB_ALC.size", timeout=60000); pg.wait_for_timeout(1000)
            r = pg.evaluate("(() => { const T = window.__T; let con = 0, max = 0, mas = 0, sin = 0, n = 0; for (const arr of T.ARB_ALC.values()) for (const a of arr){ n++; const m = T.mensajesDe(a).length, g = T.guardianes(a); if (m){ con++; max = Math.max(max, m); if (m > g) mas++; } else if (g) sin++; } return {n, con, max, mas, sin}; })()")
            ok(r['con'] > 0 and r['max'] == 3 and r['mas'] == 0 and r['sin'] > r['con'], f'simulados: {r}')
            if nom == 'teléfono': ok(pg.locator('.escrito').count() == 0, 'la ficha compacta no crece'); pg.locator('.ficha-grip').click(); pg.wait_for_timeout(500)
            ok(pg.locator('.escrito li').count() == 2 and 'Lo que le han escrito (Simulado.)' in pg.inner_text('.escrito h3').replace('\n', ' '), 'la ficha muestra dos mensajes, marcados como simulados')
            v = axe(pg); ok(not v, 'axe sin hallazgos: ' + (', '.join(v) or 'ninguno'))
            if nom == 'teléfono': pg.locator('.ficha-grip').click(); pg.wait_for_timeout(500)
            bm = pg.locator('#con-mensaje'); ok(bm.is_hidden(), 'apagado, no hay botón sobre el mapa (v40)')
            # del árbol a su colonia, al renglón y de regreso al árbol
            pg.evaluate("location.hash = '#colonia-1693'"); pg.wait_for_selector('#filtro', state='attached', timeout=60000); pg.wait_for_timeout(600)
            if pg.evaluate("document.body.classList.contains('ver-mapa')"): pg.click('#ver-info'); pg.wait_for_timeout(400)
            pg.get_by_role('button', name='Árboles con mensaje').first.focus(); pg.keyboard.press('Enter'); pg.wait_for_timeout(2500)
            cs = [c for c in pg.evaluate('window.__T.capas()') if re.match('arboles|patrimoniales|insignias', c[0]) and c[1] is not False]
            ok(bm.is_visible() and cs and all('-msj-' in c[0] for c in cs), f'«Árboles con mensaje» deja solo esos: {cs[:2]}')
            pg.evaluate("location.hash = '#arbol-MIH-029-01545'"); pg.wait_for_selector('#card:not([hidden])'); pg.wait_for_timeout(600)
            if nom == 'teléfono': pg.locator('.ficha-grip').click(); pg.wait_for_timeout(500)
            ok(pg.locator('.escrito').is_visible(), 'y al elegir uno se lee')
            if nom == 'teléfono': pg.locator('.ficha-grip').click(); pg.wait_for_timeout(500)
            bm.focus(); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
            ok(bm.is_hidden() and not any('-msj-' in c[0] for c in pg.evaluate('window.__T.capas()')), 'se apaga desde el mapa y vuelven todos')
            pg.evaluate("location.hash = '#arbol-MIH-029-01535'"); pg.wait_for_function("window.__T.arb().idc === 'MIH-029-01535'"); pg.wait_for_timeout(500); ok(pg.locator('.escrito').count() == 0, 'un árbol sin mensajes no lleva la sección')
            pg.locator('#card').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_selector('#f-nombre')
            d = pg.locator('#f-dejar'); ta = pg.locator('#mc-cuidar textarea'); ok(d.is_hidden(), 'sin mensaje escrito no sale la casilla')
            ta.fill('SECRETO de prueba'); ok(d.is_visible() and not d.is_checked(), 'al escribir sale, sin marcar'); d.check(); ta.fill('   '); ok(d.is_hidden(), 'si se borra el mensaje, se quita')
            ta.fill('SECRETO de prueba'); ok(not d.is_checked(), 'y vuelve sin marcar'); d.check(); ok(ancho(pg) and 'tu mensaje, solo si lo dejas en el árbol.' in pg.inner_text('.nota-simbolico'), 'la nota lo explica')
            v = axe(pg); ok(not v, 'axe sin hallazgos en el formulario: ' + (', '.join(v) or 'ninguno')); n = len(pg.pedidos)
            pg.fill('#f-nombre', 'Prueba'); pg.locator('.trato label').first.click(); pg.locator('.campo-acepto input').check(); pg.locator('#mc-cuidar').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_function("document.getElementById('mc-cuidar').innerText.includes('Paso 2 de 2')", timeout=20000)
            guardado = pg.evaluate("JSON.stringify({...localStorage}) + JSON.stringify({...sessionStorage}) + document.cookie"); fuera = [u for u in pg.pedidos[n:] if 'SECRETO' in u or not u.startswith((base.rsplit('/', 1)[0], 'data:', 'blob:'))]
            ok('SECRETO' not in guardado and not fuera, 'el mensaje no se guarda ni se envía: ' + (', '.join(fuera[:2]) or 'nada')); pg.context.close()
    if '6' in partes:
        print('6. Producción', flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, '-X', 'utf8', str(RAIZ / '02_fuente' / 'armar.py'), '--produccion', '--ensayo', '--destino', tmp], capture_output=True, text=True, encoding='utf-8', errors='replace'); ok(r.returncode == 0, 'se arma')
            fuente = (RAIZ / '02_fuente' / 'js' / '03_registro.js').read_text(encoding='utf-8'); frases = re.findall(r'"([^"]+)"', re.search(r'SIM_MENSAJES = \[(.*?)\];', fuente, re.S).group(1))
            todo = ''.join(f.read_text(encoding='utf-8') for f in Path(tmp).glob('*.*')); hay = [f for f in frases if f in todo]
            ok(len(frases) > 10 and not hay and 'SIM_MENSAJES' not in todo, f'ninguno de los {len(frases)} mensajes simulados está en sus archivos')
            base2, srv2 = servidor(Path(tmp))
            for nom, o in (('computadora', PC), ('teléfono', CEL)):
                pg = pagina(b, base2, '#arbol-MIH-029-01545', **o); pg.wait_for_function("window.__T.arb()", timeout=60000); pg.wait_for_timeout(800)
                ok(pg.evaluate("CONFIG.MENSAJES_AL_ARBOL === false") and pg.locator('#con-mensaje, .escrito').count() == 0, f'{nom}: sin botón ni sección de mensajes')
                pg.locator('#card > .btn').first.click(); pg.wait_for_selector('#f-nombre'); pg.locator('#mc-cuidar textarea').fill('Hola')
                ok(pg.locator('#f-dejar').count() == 0 and 'No guardamos tu nombre, tu foto ni lo que escribas.' in pg.inner_text('.nota-simbolico'), f'{nom}: sin casilla y con el aviso de siempre'); pg.context.close()
            srv2.shutdown()
    b.close()
srv.shutdown(); ok(not errs, 'sin errores de página: ' + '; '.join(errs[:2])); fin()
