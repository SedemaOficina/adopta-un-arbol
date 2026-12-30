"""«Llévame a un árbol» y «Lo que le han escrito» (v36).
1 y 2. Computadora y teléfono: el botón debajo del buscador; con él solo se descarga una alcaldía, la escena dice el total y el lugar, y se abre la
   ficha de un árbol libre; «Ver otro árbol» no repite; «Uno cerca de mí» pide la ubicación solo al picarlo.
3 y 4. Con menos movimiento, sin mapa, sin internet (y volver a intentar), conexión lenta (botón picado antes de cargar) y elegir otra cosa mientras llega.
5 y 6. De 320 a 430 px y 1440: nada se sale a lo ancho, con teclado, lo que oye el lector de pantalla y axe en la ficha y la escena.
7 y 8. Mensajes, en computadora y teléfono: hasta tres y simulados, sin sección si no tiene, botón del mapa que deja solo esos árboles, casilla que sale al escribir, empieza sin
   marcar y no envía ni guarda nada.
9. La versión de producción no trae mensajes simulados ni nada de esa parte; «Llévame a un árbol» sí.
Uso: python llevame.py [1,2,…,9]   (sin números, todas; cada parte tarda menos de un minuto)"""
import re, subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from pantallas import FLAGS, LISTO, RAIZ, servidor, revisiones
ok, fin = revisiones()
partes = sys.argv[1].split(',') if len(sys.argv) > 1 else list('123456789')
AXE = Path(__file__).parent / 'node_modules' / 'axe-core' / 'axe.min.js'
# Gancho solo de la prueba: se agrega a la copia de app.js que recibe el navegador, nunca a 10_sitio/
MARCA = 'function fraseColonia(i){'
GANCHO = 'window.__T = {arb:() => selArb, guardianes, sePuedeCuidar, ARB_ALC, mensajesDe:a => mensajesDe(a), capas:() => ULT_L.map(l => [l.id, l.props.visible, l.props.data && l.props.data.length]), calleConArticulo, ir:irA, vista:() => vista};\n' + MARCA
errs = []
PC = dict(viewport={'width': 1440, 'height': 900}); CEL = dict(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
AQUI = dict(geolocation={'latitude': 19.4316, 'longitude': -99.1925}, permissions=['geolocation'])
def pagina(b, base, h='', listo=True, **o):
    ctx = b.new_context(locale='es-MX', **(o or PC)); pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.pedidos = []
    pg.on('request', lambda q: pg.pedidos.append(q.url))
    ctx.add_init_script("window.__ubic = 0; { const g = Geolocation.prototype.getCurrentPosition; Geolocation.prototype.getCurrentPosition = function(...a){ window.__ubic++; return g.apply(this, a); }; }"
                        "window.__oido = []; addEventListener('DOMContentLoaded', () => new MutationObserver(() => { const t = document.getElementById('anuncio').textContent; if (t) window.__oido.push(t); }).observe(document.getElementById('anuncio'), {childList:true, characterData:true, subtree:true}));")
    def dar(r):
        t = r.fetch(); js = t.text(); assert js.count(MARCA) == 1; r.fulfill(response=t, body=js.replace(MARCA, GANCHO))
    pg.route('**/app.js*', dar); pg.goto(base + h)
    if listo: pg.wait_for_function("document.getElementById('loader').hidden", timeout=30000); pg.wait_for_timeout(600)
    return pg
def llega(pg, no=None):
    pg.wait_for_function("no => window.__T && window.__T.arb() && window.__T.arb().idc !== no && !document.getElementById('card').hidden && !document.querySelector('.llevame-escena')", arg=no, timeout=60000, polling=100)
    return pg.evaluate("(() => { const T = window.__T, a = T.arb(); return {idc:a.idc, g:T.guardianes(a), ok:T.sePuedeCuidar(a), alc:[...T.ARB_ALC.keys()]}; })()")
def ancho(pg): return pg.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
def axe(pg):
    pg.add_script_tag(path=str(AXE))
    return [v['id'] + ' ' + v['nodes'][0]['target'][0] for v in pg.evaluate("axe.run(document, {resultTypes:['violations'], runOnly:{type:'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}})")['violations']]
def arboles(pg): return {re.search(r'arboles_(\w+)\.txt', u).group(1) for u in pg.pedidos if 'datos/arboles_' in u}

with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS); demoras = {}; base, srv = servidor(demoras=demoras)
    for num, nom, o in (('1', 'computadora', PC), ('2', 'teléfono', CEL)):
        if num in partes:
            print(num + '. «Llévame», ' + nom, flush=True); pg = pagina(b, base, **o, **AQUI)
            ok(pg.evaluate("document.getElementById('llevame').getBoundingClientRect().top > document.getElementById('omni').getBoundingClientRect().bottom"), 'el botón está debajo del buscador')
            pg.locator('#llevame').click(); pg.wait_for_selector('.le-punto:not([hidden])', state='attached', timeout=60000)
            bajo = sorted(arboles(pg)); t = pg.inner_text('.le-texto'); ok('Entre 1,639,606 árboles, este espera a alguien' in t, 'la escena dice: ' + ' / '.join(t.split('\n\n')))
            img = pg.evaluate("(() => { const i = document.querySelector('.le-ciudad'); return [i.naturalWidth, i.hidden]; })()"); ok(img[0] == 900 and not img[1], 'con la imagen de la ciudad')
            a = llega(pg); ok(a['g'] == 0 and a['ok'], f"abre la ficha de un árbol que espera quien lo cuide ({a['idc']})")
            ok(len(bajo) == 1, f'el botón solo descargó una alcaldía: {bajo} (si el árbol está en el límite, el mapa pide después la vecina que se ve, como siempre)')
            vistos = [a['idc']]
            for _ in range(2):
                pg.locator('.llevame-ac .btn').first.click(); a = llega(pg, vistos[-1]); vistos.append(a['idc'])
            ok(len(set(vistos)) == 3 and a['g'] == 0, '«Ver otro árbol» trae otro, sin repetir')
            ok(pg.evaluate('window.__ubic') == 0, 'hasta aquí no se ha pedido la ubicación')
            pg.wait_for_timeout(1200); pg.locator('.llevame-ac .btn').last.click()
            pg.wait_for_function("no => window.__T.arb().idc !== no && document.querySelector('#card .cerca')", arg=vistos[-1], timeout=60000)
            ok(pg.evaluate('window.__ubic') == 1 and pg.locator('.llevame-ac').count() == 0, '«Uno cerca de mí» pide la ubicación y abre el más cercano')
            pg.context.close()
    if '1' in partes:
        ctx = pagina(b, base); r = ctx.evaluate("['Calle Nochebuena','Eje 5 Sur','Andador 3','Avenida Horacio','Paseo de la Reforma','Periférico Sur'].map(window.__T.calleConArticulo)")
        ok(r == ['la calle Nochebuena', 'el Eje 5 Sur', 'el andador 3', 'la avenida Horacio', 'Paseo de la Reforma', 'el Periférico Sur'], 'la calle con su artículo: ' + ', '.join(r)); ctx.context.close()
    if '3' in partes:
        print('3. Menos movimiento, sin mapa y sin internet', flush=True)
        pg = pagina(b, base, reduced_motion='reduce', **CEL); pg.evaluate("window.__esc = 0; new MutationObserver(() => { if (document.querySelector('.llevame-escena')) window.__esc++; }).observe(document.body, {childList:true, subtree:true})")
        pg.locator('#llevame').click(); a = llega(pg); ok(a['g'] == 0 and pg.evaluate('window.__esc') == 0, 'con menos movimiento se abre la ficha directo, sin escena')
        pg.go_back(); pg.wait_for_function("document.body.classList.contains('ver-info')", timeout=10000); ok(True, '«atrás» regresa a la información'); pg.context.close()
        b2 = p.chromium.launch(args=['--disable-gpu', '--disable-3d-apis']); pg = pagina(b2, base, **CEL); ok(pg.evaluate("document.body.classList.contains('sin-mapa')"), 'navegador sin mapa')
        pg.locator('#llevame').click(); a = llega(pg); ok(a['g'] == 0, 'sin mapa también abre la ficha'); b2.close()
        for nom, o in (('computadora', PC), ('teléfono', CEL)):
            pg = pagina(b, base, **o); pg.route('**/datos/arboles_*', lambda r: r.abort()); pg.locator('#llevame').click()
            pg.wait_for_selector('#aviso.t-error:not([hidden])', timeout=20000); bt = pg.get_by_role('button', name='Volver a intentar')
            ok(bt.count() == 1 and pg.locator('.llevame-escena').count() == 0 and pg.locator('#llevame').get_attribute('aria-busy') is None and pg.locator('#llevame').is_visible(), f'{nom}, sin internet: aviso con «Volver a intentar» y la página como estaba')
            pg.unroute('**/datos/arboles_*'); bt.click(); a = llega(pg); ok(a['g'] == 0 and pg.locator('#aviso.t-error:not([hidden])').count() == 0, f'{nom}: «Volver a intentar» lleva al árbol'); pg.context.close()
    if '4' in partes:
        print('4. Conexión lenta y elegir otra cosa mientras llega', flush=True)
        demoras['/app.js'] = 3; pg = pagina(b, base, listo=False, **CEL); pg.locator('#llevame').click(); ok(pg.locator('#llevame').get_attribute('aria-busy') == 'true', 'picado antes de que cargue la página: queda ocupado')
        demoras.clear(); a = llega(pg); ok(a['g'] == 0, 'y al cargar lleva al árbol'); pg.context.close()
        for c in range(2, 18): demoras[f'/datos/arboles_{c:03d}.txt'] = 3
        pg = pagina(b, base, **CEL); pg.locator('#llevame').click(); pg.wait_for_selector('.llevame-escena'); 
        ok(pg.locator('.le-lugar').inner_text() == '' and pg.locator('.le-t').is_visible(), 'mientras tarda se ven la ciudad y el texto'); pg.locator('#ver-info').click(); pg.wait_for_timeout(8000)
        ok(pg.locator('.llevame-escena').count() == 0 and pg.locator('#card').is_hidden() and pg.evaluate("document.body.classList.contains('ver-info') && !document.body.classList.contains('llevando')"), 'regresar a la información lo cancela y el árbol ya no interrumpe'); pg.context.close()
        pg = pagina(b, base); pg.locator('#llevame').click(); pg.wait_for_selector('.llevame-escena'); pg.locator('#answer button').last.scroll_into_view_if_needed(); pg.evaluate("location.hash = '#colonia-1627'"); pg.wait_for_timeout(9000)
        ok(pg.locator('.llevame-escena').count() == 0 and pg.locator('#card').is_hidden() and pg.evaluate('location.hash') == '#colonia-1627', 'elegir una colonia mientras llega: se queda en la colonia'); demoras.clear(); pg.context.close()
    for num, tams in (('5', ((320, 568), (360, 800))), ('6', ((430, 932), (1440, 900)))):
        if num not in partes: continue
        print(num + '. Tamaños, teclado y lector de pantalla', flush=True)
        for w, h in tams:
            pg = pagina(b, base, **(PC if w == 1440 else dict(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True))); bien = [ancho(pg)]
            pg.locator('#llevame').focus(); pg.keyboard.press('Enter'); pg.wait_for_selector('.le-punto:not([hidden])', state='attached', timeout=60000); bien.append(ancho(pg))
            bien.append(pg.evaluate("(() => { const t = document.querySelector('.le-texto').getBoundingClientRect(), c = document.querySelector('.le-campo').getBoundingClientRect(), i = document.getElementById('ver-info').getBoundingClientRect(); return t.bottom <= c.top + 1 && (!i.height || c.bottom <= i.top) && c.height > 150; })()"))
            llega(pg); pg.wait_for_timeout(400); bien.append(ancho(pg)); f = pg.evaluate("[document.getElementById('card').contains(document.activeElement), document.activeElement.tagName]")
            alto = pg.evaluate("[...document.querySelectorAll('.llevame-ac .btn, #con-mensaje')].map(x => Math.round(x.getBoundingClientRect().height))")
            ok(all(bien) and f[0] and min(alto) >= 44, f'{w} px: nada se sale ni se encima, el foco queda en la ficha ({f[1]}) y los botones miden 44 px o más {alto}')
            if w in (360, 1440):
                oido = pg.evaluate('window.__oido'); ok(any('Entre 1,639,606' in t for t in oido), f'el lector oye: {oido[:3]}')
                antes = pg.evaluate('window.__T.arb().idc'); pg.locator('.llevame-ac .btn').first.focus(); pg.keyboard.press('Enter'); a = llega(pg, antes); v = axe(pg); ok(not v, 'axe sin hallazgos en la ficha: ' + (', '.join(v) or 'ninguno'))
            pg.context.close()
    for num, nom, o in (('7', 'computadora', PC), ('8', 'teléfono', CEL)):
        if num in partes:
            print(num + '. Mensajes, ' + nom, flush=True); pg = pagina(b, base, '#arbol-MIH-029-01545', **o); pg.wait_for_function(LISTO, timeout=90000); pg.wait_for_function("window.__T.arb() && window.__T.ARB_ALC.size", timeout=60000); pg.wait_for_timeout(1000)
            r = pg.evaluate("(() => { const T = window.__T; let con = 0, max = 0, mas = 0, sin = 0, n = 0; for (const arr of T.ARB_ALC.values()) for (const a of arr){ n++; const m = T.mensajesDe(a).length, g = T.guardianes(a); if (m){ con++; max = Math.max(max, m); if (m > g) mas++; } else if (g) sin++; } return {n, con, max, mas, sin}; })()")
            ok(r['con'] > 0 and r['max'] == 3 and r['mas'] == 0 and r['sin'] > r['con'], f'simulados: {r}')
            if nom == 'teléfono': ok(pg.locator('.escrito').count() == 0, 'la ficha compacta no crece'); pg.locator('.ficha-grip').click(); pg.wait_for_timeout(500)
            ok(pg.locator('.escrito li').count() == 2 and 'Lo que le han escrito (Simulado.)' in pg.inner_text('.escrito h3').replace('\n', ' '), 'la ficha muestra dos mensajes, marcados como simulados')
            v = axe(pg); ok(not v, 'axe sin hallazgos: ' + (', '.join(v) or 'ninguno'))
            if nom == 'teléfono': pg.locator('.ficha-grip').click(); pg.wait_for_timeout(500)
            bm = pg.locator('#con-mensaje'); bm.focus(); pg.keyboard.press('Enter'); pg.wait_for_timeout(800)
            cs = [c for c in pg.evaluate('window.__T.capas()') if re.match('arboles|patrimoniales|insignias', c[0]) and c[1] is not False]
            ok(bm.get_attribute('aria-pressed') == 'true' and cs and all('-msj-' in c[0] for c in cs), f'«Árboles con mensaje» deja solo esos: {cs[:2]}')
            ok(pg.locator('.escrito').is_visible(), 'y al elegir uno se lee'); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
            ok(bm.get_attribute('aria-pressed') == 'false' and not any('-msj-' in c[0] for c in pg.evaluate('window.__T.capas()')), 'otra vez, y vuelven todos')
            pg.evaluate("location.hash = '#arbol-MIH-029-01535'"); pg.wait_for_function("window.__T.arb().idc === 'MIH-029-01535'"); pg.wait_for_timeout(500); ok(pg.locator('.escrito').count() == 0, 'un árbol sin mensajes no lleva la sección')
            pg.locator('#card').get_by_role('button', name='Sé la primera persona en cuidarlo').click(); pg.wait_for_selector('#f-nombre'); pg.evaluate("document.querySelector('.opcionales').open = true")
            d = pg.locator('#f-dejar'); ta = pg.locator('#mc-cuidar textarea'); ok(d.is_hidden(), 'sin mensaje escrito no sale la casilla')
            ta.fill('SECRETO de prueba'); ok(d.is_visible() and not d.is_checked(), 'al escribir sale, sin marcar'); d.check(); ta.fill('   '); ok(d.is_hidden(), 'si se borra el mensaje, se quita')
            ta.fill('SECRETO de prueba'); ok(not d.is_checked(), 'y vuelve sin marcar'); d.check(); ok(ancho(pg) and 'Tu mensaje solo se guarda si marcas la casilla.' in pg.inner_text('.nota-simbolico'), 'la nota lo explica')
            v = axe(pg); ok(not v, 'axe sin hallazgos en el formulario: ' + (', '.join(v) or 'ninguno')); n = len(pg.pedidos)
            pg.fill('#f-nombre', 'Prueba'); pg.locator('.trato label').first.click(); pg.locator('.campo-acepto input').check(); pg.get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_function("document.getElementById('mc-cuidar').innerText.includes('Paso 2 de 2')", timeout=20000)
            guardado = pg.evaluate("JSON.stringify({...localStorage}) + JSON.stringify({...sessionStorage}) + document.cookie"); fuera = [u for u in pg.pedidos[n:] if 'SECRETO' in u or not u.startswith((base.rsplit('/', 1)[0], 'data:', 'blob:'))]
            ok('SECRETO' not in guardado and not fuera, 'el mensaje no se guarda ni se envía: ' + (', '.join(fuera[:2]) or 'nada')); pg.context.close()
    if '9' in partes:
        print('9. Producción', flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, '-X', 'utf8', str(RAIZ / '02_fuente' / 'armar.py'), '--produccion', '--ensayo', '--destino', tmp], capture_output=True, text=True, encoding='utf-8', errors='replace'); ok(r.returncode == 0, 'se arma')
            fuente = (RAIZ / '02_fuente' / 'js' / '03_registro.js').read_text(encoding='utf-8'); frases = re.findall(r'"([^"]+)"', re.search(r'SIM_MENSAJES = \[(.*?)\];', fuente, re.S).group(1))
            todo = ''.join(f.read_text(encoding='utf-8') for f in Path(tmp).glob('*.*')); hay = [f for f in frases if f in todo]
            ok(len(frases) > 10 and not hay and 'SIM_MENSAJES' not in todo, f'ninguno de los {len(frases)} mensajes simulados está en sus archivos')
            base2, srv2 = servidor(Path(tmp))
            for nom, o in (('computadora', PC), ('teléfono', CEL)):
                pg = pagina(b, base2, '#arbol-MIH-029-01545', **o); pg.wait_for_function("window.__T.arb()", timeout=60000); pg.wait_for_timeout(800)
                ok(pg.evaluate("CONFIG.MENSAJES_AL_ARBOL === false") and pg.locator('#con-mensaje, .escrito').count() == 0, f'{nom}: sin botón ni sección de mensajes')
                pg.locator('#card > .btn').first.click(); pg.wait_for_selector('#f-nombre'); pg.evaluate("document.querySelector('.opcionales').open = true"); pg.locator('#mc-cuidar textarea').fill('Hola')
                ok(pg.locator('#f-dejar').count() == 0 and 'No guardamos tu nombre, tu foto ni lo que escribas.' in pg.inner_text('.nota-simbolico'), f'{nom}: sin casilla y con el aviso de siempre'); pg.context.close()
            pg = pagina(b, base2, **CEL); pg.locator('#llevame').click(); llega(pg); ok(pg.locator('.llevame-ac').count() == 1, '«Llévame a un árbol» funciona en producción'); pg.context.close(); srv2.shutdown()
    b.close()
srv.shutdown(); ok(not errs, 'sin errores de página: ' + '; '.join(errs[:2])); fin()
