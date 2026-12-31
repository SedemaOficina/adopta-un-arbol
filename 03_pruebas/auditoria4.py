"""Bloque 6 de la auditoría del 20 oct (v32u): la página aguanta fallas de carga y datos dañados. Cada parte falla en v32t y pasa en v32u.
1. (B5-01) fondo_nombres.json con otra forma: el mapa sigue y el panel carga la colonia.
2. (B5-02) app.js no llega o llega cortado: sale el mensaje de error y «Usar mi ubicación» no se queda esperando.
3. (B5-03) textos.js no llega: mensaje de error, sin nombres internos («panel.…»).
4. (B5-05) Un árbol guardado que ya no está en el inventario lo dice, sin botones; el que sí está los conserva. (B5-09) Un lugar guardado
   dañado no sale como «[object Object]».
5. (B5-10) Si el lienzo no se puede convertir en archivo, la descarga lo dice y el botón queda libre.
6. (C4-03) Al volver la red, el panel de la colonia se recupera solo, y el foco no se pierde.
7. (E3-06) Con dos fotos elegidas seguidas queda la última, aunque la primera tarde más.
8. (E3-08) Sin conexión, la foto de la calle lo dice y «Volver a intentar» la carga al volver la red.
9. (B5-08) Una liga de colonia o alcaldía cortada lo dice y no abre otro lugar.
10. (B5-11) Si deck.gl no llega o llega cortado, la página sigue sin mapa: se busca, se elige y se cuida un árbol.
11. (B5-12) La pantalla de error trae «Volver a intentar», que carga la página; sin la barra ni «Cargando el mapa».
12. (E3-07) Una foto de más de 20 MB no se abre y lo dice; mientras se abre una foto, dice «Abriendo tu foto…».
Uso: python auditoria4.py [2,4] [--sitio <carpeta>]   (los números de las partes; sin nada, todas)"""
import io, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
from pantallas import FLAGS, LISTO, SITIO, servidor, revisiones
ok, fin = revisiones()
arg = sys.argv[1:]
sitio = Path(arg[arg.index('--sitio') + 1]).resolve() if '--sitio' in arg else SITIO
PARTES = arg[0].split(',') if arg and arg[0][0].isdigit() else None
quiere = lambda n: not PARTES or str(n) in PARTES
ERROR = 'No pudimos abrir la página'
errs = []
base, srv = servidor(sitio)
def logra(f):
    try: f(); return True
    except Exception: return False
with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)
    def pagina(ancho=390, alto=844, init=None, vigilar=True, **o):
        ctx = b.new_context(viewport={'width': ancho, 'height': alto}, is_mobile=ancho < 861, has_touch=ancho < 861, **o)
        if init: ctx.add_init_script(init)
        pg = ctx.new_page()
        if vigilar: pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        return ctx, pg
    def abrir(pg, h=''): pg.goto(base + h); pg.wait_for_function(LISTO, timeout=90000)
    msg = lambda pg: pg.inner_text('#load-msg')

    if quiere(1):
        print('1. (B5-01) fondo_nombres.json con otra forma', flush=True)
        for nombre, cuerpo in (('un objeto', '{"a":1}'), ('renglones sin forma', '[{"n":"Bosque"}]')):
            ctx, pg = pagina(1440, 900); fallas = []; pg.on('pageerror', lambda e: fallas.append(str(e)[:80]))
            pg.route('**/datos/fondo_nombres.json*', lambda r: r.fulfill(status=200, content_type='application/json', body=cuerpo))
            pg.goto(base + '#colonia-1693')
            carga = logra(lambda: pg.wait_for_selector('#filtro', timeout=40000)); pg.wait_for_timeout(1500)
            ok(carga and not fallas, f'con {nombre}, el panel muestra los árboles de la colonia ({carga}) sin errores ({fallas[:1]})')
            ctx.close()

    if quiere(2):
        print('2. (B5-02) app.js no llega o llega cortado', flush=True)
        for nombre, hacer in (('no llega', lambda r: r.abort()), ('llega cortado', lambda r: r.fulfill(status=200, content_type='text/javascript', body='window.CONFIG = {'))):
            ctx, pg = pagina(1440, 900, vigilar=False, geolocation={'latitude': 19.43, 'longitude': -99.19}, permissions=['geolocation']); pg.route('**/app.js*', hacer); pg.goto(base)
            sale = logra(lambda: pg.wait_for_function(f"document.getElementById('load-msg').textContent.includes('{ERROR}')", timeout=8000))
            pg.click('#usar-ubic'); pg.wait_for_timeout(300)
            ok(sale and not pg.get_attribute('#usar-ubic', 'aria-busy'), f'{nombre}: «{msg(pg)}», y «Usar mi ubicación» no se queda esperando')
            ctx.close()

    if quiere(3):
        print('3. (B5-03) textos.js no llega', flush=True)
        ctx, pg = pagina(vigilar=False); pg.route('**/textos.js*', lambda r: r.abort()); pg.goto(base); pg.wait_for_timeout(3000); t = pg.inner_text('body')
        ok(ERROR in t and 'panel.' not in t and 'general.' not in t, f'sale «{msg(pg)}» y ningún nombre interno')
        ctx.close()

    if quiere(4):
        print('4. (B5-05 y B5-09) Lo guardado que ya no existe o se dañó', flush=True)
        ini = """localStorage.setItem('gda:v1:arboles', JSON.stringify(['MIH-029-1491', 'XXX-999-0001', 'MIH-029-01535', 'MIH-029-01619']));
          localStorage.setItem('gda:v1:lugares', JSON.stringify({'MIH-029-1491':{calle:'Avenida Horacio', col:1693, mun:'016', pat:null}, 'MIH-029-01535':{calle:'Avenida Horacio', col:1693, mun:'016', pat:null},
            'MIH-029-01619':{calle:{}, col:'x', mun:{}, pat:[1]}}));"""
        ctx, pg = pagina(init=ini); abrir(pg, '?sesion'); pg.click('#mis-btn'); pg.wait_for_selector('#m-mis:not([hidden])'); pg.wait_for_timeout(3000)
        filas = pg.evaluate("[...document.querySelectorAll('.mis-lista li')].map(l => [l.innerText, l.querySelectorAll('button').length])")
        ya = [('Ya no encontramos' in t, n) for t, n in filas]
        ok(ya[:2] == [(True, 0), (True, 0)] and 'Avenida Horacio' in filas[0][0], f'los dos que ya no están lo dicen y no llevan botones: {filas[0][0]!r}, {filas[1][0]!r}')
        ok(ya[2:] == [(False, 2), (False, 2)], f'los dos que sí están conservan sus botones ({ya[2:]})')
        ok('[object' not in str(filas) and 'sin nombre' not in filas[3][0] and 'Buscando' not in str(filas), f'el lugar dañado se corrige con el del inventario: {filas[3][0].splitlines()[0]!r}')
        ctx.close()

    if quiere(5):
        print('5. (B5-10) El lienzo no se puede guardar', flush=True)
        ctx, pg = pagina(init="HTMLCanvasElement.prototype.toBlob = function(f){ setTimeout(() => f(null), 50); };", vigilar=False); abrir(pg, '#arbol-MIH-029-01536')
        pg.locator('#card').get_by_role('button', name='Ver mi reconocimiento').first.click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
        pg.get_by_role('button', name='Descargar', exact=True).click(); bt = pg.locator('#formatos button').first; bt.click()
        dice = logra(lambda: pg.wait_for_function("/No pudimos preparar la imagen/.test(document.getElementById('mc-cuidar').innerText)", timeout=12000))
        ok(dice and not bt.get_attribute('aria-busy') and 'Preparando' not in pg.inner_text('#mc-cuidar'), f'dice que no pudo preparar la imagen ({dice}) y el botón queda libre')
        ctx.close()

    if quiere(6):
        print('6. (C4-03) Al volver la red, el panel se recupera', flush=True)
        for ancho, alto in ((390, 844), (1440, 900)):
            ctx, pg = pagina(ancho, alto); corte = {'si': True}
            for u in ('**/datos/arboles_016.txt*', '**/datos/uga/*'): pg.route(u, lambda r: r.abort() if corte['si'] else r.continue_())
            abrir(pg, '#colonia-1693'); bt = pg.locator('#answer').get_by_role('button', name='Volver a intentar'); bt.wait_for(timeout=20000); bt.focus()
            corte['si'] = False; pg.evaluate("dispatchEvent(new Event('online'))")
            vuelve = logra(lambda: pg.wait_for_selector('#filtro', timeout=20000)); foco = pg.evaluate("document.activeElement.tagName")
            ok(vuelve and foco == 'H2', f'{ancho} px: salen los árboles sin tocar nada ({vuelve}) y el foco queda en el título ({foco})')
            ctx.close()

    if quiere(7):
        print('7. (E3-06) Dos fotos elegidas seguidas', flush=True)
        def foto(color, lado): s = io.BytesIO(); Image.new('RGB', (lado, lado), color).save(s, 'PNG'); return s.getvalue()
        ctx, pg = pagina(init="const l = FileReader.prototype.readAsDataURL; FileReader.prototype.readAsDataURL = function(f){ setTimeout(() => l.call(this, f), f.name === 'lenta.png' ? 1500 : 0); };")
        abrir(pg, '?sesion#arbol-MIH-029-01535'); pg.locator('#card').get_by_role('button', name='Sé la primera persona en cuidarlo').click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
        pg.locator('details.opcionales > summary').click()
        pg.set_input_files('#f-foto', {'name': 'lenta.png', 'mimeType': 'image/png', 'buffer': foto('red', 31)}); pg.set_input_files('#f-foto', {'name': 'ultima.png', 'mimeType': 'image/png', 'buffer': foto('blue', 47)})
        pg.wait_for_timeout(2500); lado = pg.evaluate("document.querySelector('.foto-mini').naturalWidth")
        ok(lado == 47, f'queda la última (mide {lado} px de lado; la última, 47)')
        ctx.close()

    if quiere(8):
        print('8. (E3-08) La foto de la calle sin conexión', flush=True)
        ctx, pg = pagina(1440, 900); pg.route('**/*google*/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<p>foto</p>')); abrir(pg, '?sesion#arbol-MIH-029-01535'); pg.wait_for_selector('#card .sv-marco iframe')
        ctx.set_offline(True); pg.evaluate("location.hash = '#arbol-MIH-029-01545'"); pg.wait_for_timeout(1500)
        dice = 'No pudimos mostrar la foto de la calle' in pg.inner_text('#card'); ctx.set_offline(False); pg.wait_for_timeout(300)
        otra = logra(lambda: pg.locator('#card .sv-marco').get_by_role('button', name='Volver a intentar').click(timeout=3000)); pg.wait_for_timeout(500)
        ok(dice and otra and pg.locator('#card .sv-marco iframe').count() == 1, f'lo dice ({dice}) y «Volver a intentar» carga la foto ({otra})')
        ctx.close()

    if quiere(9):
        print('9. (B5-08) Ligas de colonia o alcaldía cortadas', flush=True)
        for h in ('#colonia-', '#colonia-99999', '#colonia-12x', '#alcaldia-', '#alcaldia-01'):
            ctx, pg = pagina(); abrir(pg, h); pg.wait_for_timeout(400); av = pg.inner_text('#aviso') if pg.is_visible('#aviso') else ''
            ok('la liga puede estar incompleta' in av and not pg.evaluate("location.hash"), f'{h}: «{av[:62]}…» y se queda en el inicio')
            ctx.close()
        ctx, pg = pagina(); abrir(pg, '#colonia-1693'); pg.wait_for_selector('#filtro', timeout=60000)
        ok('Polanco' in pg.inner_text('#answer') and not pg.is_visible('#aviso'), 'una liga completa abre su colonia, sin aviso'); ctx.close()

    if quiere(10):
        print('10. (B5-11) El mapa no llega', flush=True)
        for nombre, ancho, alto, hacer in (('no llega', 390, 844, lambda r: r.abort()), ('llega cortado', 1440, 900, lambda r: r.fulfill(status=200, content_type='text/javascript', body='var deck = (() => {'))):
            ctx, pg = pagina(ancho, alto); pg.route('**/vendor/deck.gl*', hacer)
            pg.goto(base); abre = logra(lambda: pg.wait_for_function(LISTO, timeout=30000)); ve = ' '.join(pg.locator('.sin-mapa-aviso').all_text_contents())
            ok(abre and 'No pudimos cargar el mapa' in ve, f'{nombre}, {ancho} px: la página abre y dice «{ve[:60]}»')
            if abre:
                pg.fill('#omni', 'Horacio Polanco'); logra(lambda: pg.wait_for_function("/Polanco/.test(document.getElementById('omni-list').innerText)", timeout=60000)); pg.keyboard.press('Enter')
                lista = logra(lambda: pg.wait_for_selector('.lista button[data-idc]', timeout=60000))
                if not lista: pg.locator('.lista button, .calles-lista .lista button, .cuadras button').first.click(timeout=5000); lista = logra(lambda: pg.wait_for_selector('button[data-idc]', timeout=10000))
                pg.locator('button[data-idc]').first.click(); ficha = logra(lambda: pg.wait_for_selector('#card:not([hidden])', timeout=10000))
                ok(lista and ficha and pg.locator('#card .btn').count() > 0, f'{nombre}: se busca la calle, se elige un árbol y se abre su ficha')
            errs[:] = [e for e in errs if 'Unexpected end of input' not in e]   # el del archivo cortado a propósito
            ctx.close()

    if quiere(11):
        print('11. (B5-12) «Volver a intentar» en la pantalla de error', flush=True)
        for nombre, u in (('app.js', '**/app.js*'), ('textos.js', '**/textos.js*'), ('colonias.txt', '**/datos/colonias.txt*')):
            ctx, pg = pagina(vigilar=False); corte = {'si': True}; pg.route(u, lambda r: r.abort() if corte['si'] else r.continue_()); pg.goto(base)
            hay = logra(lambda: pg.wait_for_selector('#load-otra:visible', timeout=15000)); solo = not pg.is_visible('.carga-t') and not pg.is_visible('.loader .bar')
            corte['si'] = False; carga = hay and logra(lambda: (pg.click('#load-otra'), pg.wait_for_function(LISTO, timeout=60000)))
            ok(hay and solo and carga, f'sin {nombre}: botón ({hay}), sin barra ni «Cargando» ({solo}) y al tocarlo la página carga ({carga})')
            ctx.close()
        ctx, pg = pagina(init='delete window.DecompressionStream;', vigilar=False); pg.goto(base); pg.wait_for_function("document.getElementById('load-msg').textContent.includes('Actualízalo')", timeout=20000)
        ok(pg.locator('#load-otra:visible').count() == 0, 'en un teléfono sin actualizar no hay botón (no serviría)'); ctx.close()

    if quiere(12):
        print('12. (E3-07) Fotos muy pesadas', flush=True)
        ctx, pg = pagina(init="const l = FileReader.prototype.readAsDataURL; FileReader.prototype.readAsDataURL = function(f){ setTimeout(() => l.call(this, f), 1200); };")
        abrir(pg, '?sesion#arbol-MIH-029-01535'); pg.locator('#card').get_by_role('button', name='Sé la primera persona en cuidarlo').click(); pg.wait_for_selector('#m-cuidar:not([hidden])'); pg.locator('details.opcionales > summary').click()
        s = io.BytesIO(); Image.new('RGB', (40, 40), 'blue').save(s, 'PNG'); chica = s.getvalue(); pone = lambda buf: pg.set_input_files('#f-foto', {'name': 'f.png', 'mimeType': 'image/png', 'buffer': buf})
        pone(chica); pg.wait_for_timeout(200); ok(pg.inner_text('#foto-nota') == 'Abriendo tu foto…', f'mientras se abre: «{pg.inner_text("#foto-nota")}»')
        pg.wait_for_timeout(1800); ok('JPG o PNG' in pg.inner_text('#foto-nota') and pg.is_visible('.foto-mini'), 'al abrirse, vuelve la nota y sale la miniatura')
        pone(chica + b'0' * (21 * 1024 * 1024)); pg.wait_for_timeout(500)
        ok('más de 20 MB' in pg.inner_text('#foto-nota') and pg.is_visible('.foto-mini'), f'21 MB: «{pg.inner_text("#foto-nota")}» y se queda la foto anterior')
        ctx.close()
    b.close()
srv.shutdown()
ok(not errs, f'sin errores de página ({errs[:2]})')
fin()
