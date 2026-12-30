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
        ctx, pg = pagina(1440, 900); pg.route('**/*google*/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<p>foto</p>')); abrir(pg, '?sesion#arbol-MIH-029-01535'); pg.wait_for_selector('#card .sv-pedir')
        ctx.set_offline(True); pg.click('#card .sv-pedir'); pg.wait_for_timeout(500)
        dice = 'No pudimos mostrar la foto de la calle' in pg.inner_text('#card'); ctx.set_offline(False); pg.wait_for_timeout(300)
        otra = logra(lambda: pg.locator('#card .sv-marco').get_by_role('button', name='Volver a intentar').click(timeout=3000)); pg.wait_for_timeout(500)
        ok(dice and otra and pg.locator('#card .sv-marco iframe').count() == 1, f'lo dice ({dice}) y «Volver a intentar» carga la foto ({otra})')
        ctx.close()
    b.close()
srv.shutdown()
ok(not errs, f'sin errores de página ({errs[:2]})')
fin()
