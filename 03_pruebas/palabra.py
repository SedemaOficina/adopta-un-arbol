"""La pregunta de una palabra, la nube, el revisor automático de mensajes y «Reportar» (v37).
1. Revisor (sin navegador): probar-moderador.mjs dice «ninguno se publica» y la copia del navegador (17_moderador.js) contesta igual que
   moderar.mjs en todos los mensajes de control, también con mayúsculas a media frase.
2 y 3. Teléfono y computadora: palabra válida, espacio al final, dos palabras (escritas, pegadas y con Entrar), números, signos, una letra, vacío, letras de más,
   sin internet, envío, segundo envío del mismo árbol; no se guarda la palabra ni sale nada de la página.
4 y 5. De 320 a 430 px y 1440: nada se sale, botones de 44 px, teclado, foco y axe en la pregunta, el error, el gracias y la nube.
6. La nube: ciudad, alcaldía, alcaldía sin palabras, lista para lectores, regreso del foco; la tarjeta del inicio.
7 y 8. Mensajes, en teléfono y computadora: recibido, grosería, teléfono, solo emojis, sin red; se conserva para corregir y sale en el reconocimiento; listas solo al marcar; «Reportar».
9. Producción: ni la pregunta, ni la nube, ni las listas, ni palabras simuladas; el aviso de privacidad de siempre.
10. Lo que se enviará al servicio (encendida en producción, con un servicio de mentira): solo palabra y alcaldía; 400, 429 y sin respuesta; nube vacía y sin red.
Uso: python palabra.py [1,2,…,10]"""
import json, re, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from pantallas import FLAGS, RAIZ, servidor, revisiones
ok, fin = revisiones()
partes = sys.argv[1].split(',') if len(sys.argv) > 1 else [str(i) for i in range(1, 11)]
AXE = Path(__file__).parent / 'node_modules' / 'axe-core' / 'axe.min.js'; SERV = RAIZ / '04_sia' / 'servicio'; JS = RAIZ / '02_fuente' / 'js'
PC = dict(viewport={'width': 1440, 'height': 900}); CEL = dict(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
ERR = 'Escribe una sola palabra, sin números ni datos personales.'; ARBOL = '#arbol-MIH-029-01545'
errs = []
def propio(u):   # v38: la foto de la calle sale sola; lo que pide el marco de Google no es del sitio (ahí no va nada de la persona)
    return not (urlparse(u).hostname or '').endswith(('.google.com', '.googleapis.com', '.gstatic.com', '.ggpht.com', '.googleusercontent.com'))
def pagina(b, base, h='', listo=True, **o):
    ctx = b.new_context(locale='es-MX', **(o or PC)); pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.pedidos = []
    pg.on('request', lambda q: pg.pedidos.append((q.method, q.url, q.post_data)) if propio(q.url) or 'sombra' in q.url + (q.post_data or '') else None); pg.goto(base + h)
    pg.wait_for_function("document.getElementById('loader').hidden", timeout=40000)
    if h.startswith('#arbol'): pg.wait_for_selector('#card:not([hidden])', timeout=60000); pg.wait_for_timeout(500)
    return pg
def abrir(pg, msj=None, dejar=False):
    """Del árbol al formulario ya lleno (sin confirmar)."""
    pg.locator('#card > .btn').first.click(); pg.wait_for_selector('#f-nombre'); pg.fill('#f-nombre', 'Fulana de Tal'); pg.locator('.trato label').first.click()
    if pg.locator('#f-acepto').count(): pg.locator('#f-acepto').check()
    if msj is not None:
        pg.evaluate("document.querySelector('.opcionales').open = true"); pg.fill('#f-carta', msj)
        if dejar: pg.locator('#f-dejar').check()
def confirmar(pg): pg.locator('#mc-cuidar form button[type=submit]').click(); pg.wait_for_selector('#mc-cuidar canvas', timeout=30000); pg.wait_for_timeout(250)
def axe(pg):
    pg.add_script_tag(path=str(AXE))
    return [v['id'] + ' ' + str(v['nodes'][0]['target'][0]) for v in pg.evaluate("axe.run(document, {resultTypes:['violations'], runOnly:{type:'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}})")['violations']]
def ancho(pg, sel): return pg.evaluate("s => { const m = document.querySelector(s); return document.documentElement.scrollWidth <= innerWidth + 1 && m.scrollWidth <= m.clientWidth + 1; }", sel)
estado = lambda pg: pg.evaluate("(() => { const e = document.getElementById('e-palabra'), b = document.querySelector('.palabra-campo .btn'); return [!e.hidden, b.getAttribute('aria-disabled') === 'true', document.getElementById('f-palabra').value]; })()")

if '1' in partes:
    print('1. Revisor de mensajes', flush=True)
    r = subprocess.run(['node', 'probar-moderador.mjs'], cwd=SERV, capture_output=True, text=True, encoding='utf-8'); ok(r.returncode == 0 and 'ninguno se publica' in r.stdout, r.stdout.strip().split('\n')[-1])
    fuente = (JS / '17_moderador.js').read_text(encoding='utf-8'); cuerpo = fuente[fuente.index('function moderadorCon'):fuente.index('if (C.SIMULAR_GUARDIANES')]
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / 'c.mjs').write_text(cuerpo + '\nexport {moderadorCon};', encoding='utf-8')
        guion = """const {readFileSync} = await import('node:fs'); const {moderar} = await import(process.argv[1]); const {moderadorCon} = await import(process.argv[2]); const S = process.argv[3];
const n = moderadorCon(JSON.parse(readFileSync(S + '/palabras.json', 'utf8'))); let t = [];
for (const i of [1, 2, 3, 4]) t.push(...readFileSync(S + `/moderador-mensajes-de-control-${i}.txt`, 'utf8').trim().split('\\n').map(l => l.slice(2)));
const p = readFileSync(S + '/probar-moderador.mjs', 'utf8'); for (const m of p.matchAll(/= `([^`]+)`\\.split/g)) t.push(...m[1].split('\\n')); t.push(...readFileSync(S + '/lista-publica-es.txt', 'utf8').trim().split('\\n'));
const base = [...t]; for (const x of base){ const w = x.split(' '); for (let k = 0; k < w.length; k++) t.push(w.map((y, j) => j === k ? y.charAt(0).toUpperCase() + y.slice(1) : y).join(' ')); t.push('Hola, «' + x + '»', x + '.Rosa', 'árbol ("Rosa") ' + x, 'JuanPerez ' + x); }
const mal = t.filter(x => JSON.stringify(moderar(x)) !== JSON.stringify(n(x))); console.log(JSON.stringify([t.length, mal.slice(0, 5)]));"""
        r = subprocess.run(['node', '--input-type=module', '-e', guion, (SERV / 'moderar.mjs').as_uri(), (Path(tmp) / 'c.mjs').as_uri(), SERV.as_posix()], capture_output=True, text=True, encoding='utf-8')
        n, mal = json.loads(r.stdout) if r.returncode == 0 else (0, [r.stderr[-400:]]); ok(n > 1000 and not mal, f'la copia del navegador contesta igual en {n} textos: {mal or "sin diferencias"}')

with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS); base, srv = servidor()
    for num, nom, o in (('2', 'teléfono', CEL), ('3', 'computadora', PC)):
        if num not in partes: continue
        print(f'{num}. La pregunta, {nom}', flush=True); pg = pagina(b, base, ARBOL, **o); abrir(pg); confirmar(pg); c = pg.locator('#f-palabra')
        ok(pg.evaluate("(() => { const d = document.querySelector('.descargar').getBoundingClientRect(), q = document.querySelector('.palabra').getBoundingClientRect(), l = document.querySelector('.previa').getBoundingClientRect(); return d.bottom <= q.top && q.bottom <= l.top; })()"), 'está debajo de «Descargar» y antes del reconocimiento')
        ok(pg.get_by_label('¿Qué te da este árbol, en una palabra?').count() >= 1 and 'Versión de prueba: tu palabra no se guarda.' in pg.inner_text('.palabra') and 'La guardamos' not in pg.inner_text('.palabra'), 'con etiqueta visible y la nota de la versión de prueba')
        ok(estado(pg) == [False, True, ''], 'vacío: «Enviar» inactivo y sin aviso'); c.focus(); pg.keyboard.press('Enter')
        for t, mal in (('s', False), ('sombra', False), ('sombra ', False), ('¡Sombra!', False), ('compan\u0303i\u0301a', False), ('aire ', False), ('aire p', True), ('aire puro', True), ('casa1', True), ('5', True), ('ana@correo', True), ('sol-luz', True), ('a' * 21, True), ('🌳', True), ('   ', False)):
            c.fill(''); c.focus(); pg.keyboard.insert_text(t); e = estado(pg); inactivo = mal or len(t.strip()) < 2
            if e != [mal, inactivo, t]: ok(False, f'«{t}»: {e}')
            if inactivo: pg.keyboard.press('Enter'); pg.locator('.palabra-campo .btn').click(force=True); pg.wait_for_timeout(30)
            if inactivo and not c.is_visible(): ok(False, f'«{t}» se envió'); break
        else: ok(True, '15 casos: aviso y «Enviar» como se pidió; lo escrito no se borra; ni Entrar ni el botón envían lo que no es una palabra')
        c.fill(''); c.focus(); pg.keyboard.type('aire puro'); ok(estado(pg) == [True, True, 'aire puro'] and ERR in pg.inner_text('.palabra') and pg.evaluate("document.activeElement.id") == 'f-palabra' and c.get_attribute('aria-invalid') == 'true', 'dos palabras: aviso debajo, «Enviar» inactivo y el foco sigue en el campo')
        for _ in range(5): pg.keyboard.press('Backspace')
        ok(estado(pg) == [False, False, 'aire'], 'al corregir se quita el aviso y «Enviar» se activa')
        pg.context.set_offline(True); pg.keyboard.press('Enter'); pg.wait_for_selector('#e-palabra:not([hidden])'); g = pg.evaluate("localStorage.getItem('gda:v1:palabras')")
        ok('No pudimos guardar tu palabra.' in pg.inner_text('#e-palabra') and not g and c.input_value() == 'aire', 'sin internet: lo dice, conserva la palabra y no la marca como enviada'); pg.context.set_offline(False)
        n = len(pg.pedidos); pg.keyboard.press('Enter'); pg.wait_for_function("document.querySelector('.palabra').textContent.includes('Gracias por tu palabra.')")
        ok(pg.evaluate("document.activeElement.id") == 't-palabra' and 'Pasa por una revisión automática' in pg.inner_text('.palabra'), 'con internet: gracias, con el foco ahí')
        todo = pg.evaluate("JSON.stringify({...localStorage}) + JSON.stringify({...sessionStorage})"); ok('"[\\"MIH-029-01545\\"]"' in todo and 'aire' not in todo and not [q for q in pg.pedidos[n:] if q[0] == 'POST' or 'api/' in q[1]], 'guarda solo la clave del árbol y no envía nada')
        pg.locator('.recono-links .btn-txt').first.click(); pg.wait_for_selector('#f-nombre'); confirmar(pg); ok(pg.locator('#f-palabra').count() == 0 and 'Gracias por tu palabra.' in pg.inner_text('.palabra'), 'segundo intento con el mismo árbol: ya no se puede')
        pg.reload(); pg.wait_for_selector('#card:not([hidden])', timeout=60000); pg.wait_for_timeout(600); abrir(pg); confirmar(pg); ok(pg.locator('#f-palabra').count() == 0, 'ni en otra visita')
        pg.locator('.descargar .btn').first.click(); ok(pg.locator('#formatos').is_visible(), 'la descarga sigue igual'); pg.context.close()
    for num, tams in (('4', ((320, 568), (360, 800))), ('5', ((390, 844), (430, 932), (1440, 900)))):
        if num not in partes: continue
        print(f'{num}. Tamaños, teclado y lector', flush=True)
        for w, h in tams:
            pg = pagina(b, base, ARBOL, **(PC if w == 1440 else dict(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True))); abrir(pg); confirmar(pg); bien = [ancho(pg, '#mc-cuidar')]
            pg.locator('.descargar .btn').first.focus(); pg.keyboard.press('Tab'); bien.append(pg.evaluate("document.activeElement.id") == 'f-palabra'); pg.keyboard.type('dos palabras'); bien.append(ancho(pg, '#mc-cuidar')); v = axe(pg)
            alto = pg.evaluate("[...document.querySelectorAll('.palabra input, .palabra button')].map(x => Math.round(x.getBoundingClientRect().height))")
            pg.fill('#f-palabra', 'sombra'); pg.keyboard.press('Tab'); pg.keyboard.press('Space'); pg.wait_for_function("document.activeElement.id === 't-palabra'"); bien.append(ancho(pg, '#mc-cuidar')); v += axe(pg)
            pg.keyboard.press('Tab'); alto.append(pg.evaluate("Math.round(document.activeElement.getBoundingClientRect().height)")); pg.keyboard.press('Enter'); pg.wait_for_selector('.nube-caja .nube'); bien.append(ancho(pg, '#mc-nube')); v += axe(pg)
            bien.append(pg.evaluate("(() => { const m = document.querySelector('.nube-caja').getBoundingClientRect(); return [...document.querySelectorAll('.nube-caja .nube span')].every(s => { const r = s.getBoundingClientRect(); return r.left >= m.left - 1 && r.right <= m.right + 1; }); })()"))
            pg.locator('.nube-lista summary').focus(); pg.keyboard.press('Enter'); alto.append(round(pg.locator('.nube-lista summary').bounding_box()['height'])); bien.append(ancho(pg, '#mc-nube')); pg.keyboard.press('Tab'); bien.append(pg.evaluate("document.activeElement.closest('#m-nube') !== null"))
            pg.keyboard.press('Escape'); pg.wait_for_timeout(400); bien.append(pg.locator('#m-nube').is_hidden() and pg.locator('#m-cuidar').is_visible() and pg.evaluate("document.activeElement.textContent") == 'Ver lo que nos dan los árboles')
            ok(all(bien) and min(alto) >= 44, f'{w} px: nada se sale, todo con teclado, el foco regresa y los controles miden 44 px o más {alto} {bien if not all(bien) else ""}'); ok(not v, f'{w} px: axe sin hallazgos: ' + (', '.join(sorted(set(v))) or 'ninguno')); pg.context.close()
    if '6' in partes:
        print('6. La nube', flush=True)
        for nom, o in (('teléfono', CEL), ('computadora', PC)):
            pg = pagina(b, base, **o); pg.wait_for_selector('.nube-inicio:not([hidden])', state='attached'); t = pg.locator('.nube-inicio')
            ok(t.locator('.nube span').count() == 10 and '(Simulado.)' in t.inner_text() and pg.evaluate("document.querySelector('.dato').getBoundingClientRect().bottom <= document.querySelector('.nube-inicio').getBoundingClientRect().top"), f'{nom}: en el inicio, diez palabras después del dato, marcadas como simuladas')
            bt = t.locator('.btn-txt'); bt.scroll_into_view_if_needed(); bt.click(); pg.wait_for_selector('.nube-caja .nube'); s = pg.locator('#f-nube')
            ok(s.locator('option').count() == 17 and '(Simulado.)' in pg.inner_text('#mc-nube .sub'), f'{nom}: ciudad y 16 alcaldías'); pg.locator('.nube-lista summary').click()
            li = pg.locator('.nube-lista li').all_inner_texts(); ns = [int(x.split()[-1]) for x in li]; ok(len(li) == 25 and ns == sorted(ns, reverse=True) and pg.locator('.nube-caja .nube').get_attribute('aria-hidden') == 'true', f'{nom}: la lista en texto, de mayor a menor: {li[:3]}')
            s.select_option('016'); pg.wait_for_function("document.querySelectorAll('.nube-lista li').length === 14"); ok(pg.locator('.nube-lista[open]').count() == 1, f'{nom}: por alcaldía, con la lista abierta como estaba')
            s.select_option('009'); pg.wait_for_function("document.querySelector('.nube-estado').textContent"); ok('Todavía estamos juntando palabras.' in pg.inner_text('.nube-estado') and pg.locator('.nube-caja *').count() == 0, f'{nom}: sin palabras, lo dice'); pg.context.close()
    for num, nom, o in (('7', 'teléfono', CEL), ('8', 'computadora', PC)):
        if num not in partes: continue
        print(f'{num}. Mensajes, {nom}', flush=True); pg = pagina(b, base, ARBOL, **o); listas = lambda: [q for q in pg.pedidos if 'palabras.json' in q[1]]
        if nom == 'teléfono': pg.locator('.ficha-grip').click(); pg.wait_for_timeout(500)
        ok(pg.locator('.escrito .btn-txt').count() == 2, 'cada mensaje lleva «Reportar»'); pg.locator('.escrito .btn-txt').first.click()
        ok(pg.inner_text('.escrito .reportado') == 'Gracias. Ya no se muestra este mensaje.' and pg.locator('.escrito .btn-txt').count() == 1 and pg.evaluate("document.activeElement.className") == 'reportado', 'al reportar deja de verse y se dice'); v = axe(pg); ok(not v, 'axe sin hallazgos: ' + (', '.join(v) or 'ninguno'))
        if nom == 'teléfono': pg.locator('.ficha-grip').click(); pg.wait_for_timeout(500)
        abrir(pg, 'Llámame al 55 1234 5678'); ok(not listas(), 'las listas no se piden antes de marcar la casilla'); pg.locator('#f-dejar').check(); pg.wait_for_timeout(300); ok(len(listas()) == 1, 'y se piden al marcarla'); confirmar(pg)
        res = pg.locator('.msj-res'); ok('Quita teléfonos, correos y ligas para poder publicarlo.' in res.inner_text() and pg.locator('#mc-cuidar canvas').count() == 2, 'teléfono: lo dice y el reconocimiento sale igual'); v = axe(pg); ok(not v, 'axe sin hallazgos: ' + (', '.join(v) or 'ninguno'))
        for t, dice in (('Pinche árbol', 'Este mensaje no se puede publicar.'), ('🌳🌳', 'Gracias. Si tu mensaje pasa la revisión'), ('Gracias. Me das sombra', 'Gracias. Si tu mensaje pasa la revisión'), ('Te cuida Juan Pérez', 'Gracias. Si tu mensaje pasa la revisión'), ('Gracias por tu sombra', 'Gracias. Si tu mensaje pasa la revisión')):
            antes = pg.locator('.msj-res .btn-txt'); antes.click() if antes.count() else pg.locator('.recono-links .btn-txt').first.click(); pg.wait_for_selector('#f-carta')
            if t == 'Pinche árbol': pg.wait_for_timeout(200); ok(pg.input_value('#f-carta') == 'Llámame al 55 1234 5678' and pg.locator('#e-carta').is_visible() and pg.evaluate("document.activeElement.id") == 'f-carta', 'se conserva lo escrito, con el motivo y el foco en el mensaje')
            pg.fill('#f-carta', t); ok(pg.locator('#e-carta').is_hidden() and pg.locator('#f-dejar').is_checked(), 'al corregir se quita el aviso') if t == 'Pinche árbol' else None
            confirmar(pg); ok(dice in pg.locator('.msj-res').inner_text(), f'«{t}»: {dice}')
        dato = pg.evaluate("JSON.stringify({...localStorage})"); ok('sombra' not in dato and not [q for q in pg.pedidos if q[0] == 'POST' or 'sombra' in q[1]], 'el mensaje no se guarda ni se envía'); pg.context.close()
        pg = pagina(b, base, ARBOL, **o); pg.route('**/palabras.json*', lambda r: r.abort()); abrir(pg, 'Gracias por tu sombra', True); confirmar(pg); ok('No pudimos recibir tu mensaje.' in pg.inner_text('.msj-res'), 'si las listas no llegan, lo dice y no frena')
        pg.unroute('**/palabras.json*'); pg.locator('.msj-res .btn-txt').click(); pg.wait_for_selector('#f-carta'); confirmar(pg); ok('Gracias. Si tu mensaje' in pg.inner_text('.msj-res'), 'y al intentar de nuevo se recibe'); pg.context.close()
    if '9' in partes or '10' in partes:
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, '-X', 'utf8', str(RAIZ / '02_fuente' / 'armar.py'), '--produccion', '--ensayo', '--destino', tmp], capture_output=True, text=True, encoding='utf-8', errors='replace'); ok(r.returncode == 0, 'arma la versión de producción'); base2, srv2 = servidor(Path(tmp))
            if '9' in partes:
                print('9. Producción', flush=True); js = (Path(tmp) / 'app.js').read_text(encoding='utf-8'); ok(not re.search(r'SIM_PALABRAS|LISTAS_MOD|moderadorCon|palabras\.json|sombra vida', js) and not (Path(tmp) / 'datos' / 'palabras').exists(), 'sin palabras simuladas, sin revisor y sin sus listas')
                for nom, o in (('teléfono', CEL), ('computadora', PC)):
                    pg = pagina(b, base2, **o); ok(pg.locator('.nube-inicio').count() == 0 and pg.evaluate("CONFIG.PREGUNTA_PALABRA === false") and 'Tu palabra' not in pg.evaluate("document.getElementById('mc-priv').textContent"), f'{nom}: sin nube en el inicio y con el aviso de privacidad de siempre')
                    pg.evaluate(f"location.hash = '{ARBOL}'"); pg.wait_for_selector('#card:not([hidden])', timeout=60000); pg.wait_for_timeout(600); abrir(pg, 'Gracias'); ok(pg.locator('#f-dejar').count() == 0, f'{nom}: sin la casilla'); confirmar(pg)
                    ok(pg.locator('.palabra, .msj-res').count() == 0 and not [q for q in pg.pedidos if 'api/' in q[1] or q[0] == 'POST'], f'{nom}: sin la pregunta y sin pedir nada al servicio'); pg.context.close()
            if '10' in partes:
                print('10. Lo que se enviará al servicio', flush=True); ctx = b.new_context(locale='es-MX', **CEL); pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); envios = []; resp = {'st': 400, 'nube': []}
                def app(r): t = r.fetch(); r.fulfill(response=t, body=t.text().replace('PREGUNTA_PALABRA: false', 'PREGUNTA_PALABRA: true'))
                def api(r):
                    if r.request.method == 'POST': envios.append((r.request.url, r.request.post_data)); return r.fulfill(status=resp['st'])
                    envios.append((r.request.url, None)); return r.abort() if resp['nube'] is None else r.fulfill(json={'palabras': resp['nube']})
                pg.route('**/app.js*', app); pg.route(lambda u: '/api/' in u and propio(u), api); pg.goto(base2 + ARBOL); pg.wait_for_selector('#card:not([hidden])', timeout=60000); pg.wait_for_timeout(600)
                ok('Tu palabra' in pg.evaluate("document.getElementById('mc-priv').textContent"), 'encendida, el aviso de privacidad suma «Tu palabra»'); abrir(pg); confirmar(pg); ok('La guardamos sin tu nombre' in pg.inner_text('.palabra') and 'prueba' not in pg.inner_text('.palabra'), 'con la nota de verdad')
                for st, dice in ((400, ERR), (429, 'No pudimos guardar tu palabra.'), (500, 'No pudimos guardar tu palabra.')):
                    resp['st'] = st; pg.fill('#f-palabra', ' ¡Compan\u0303i\u0301a! '); pg.locator('.palabra-campo .btn').click(); pg.wait_for_selector('#e-palabra:not([hidden])'); ok(dice in pg.inner_text('#e-palabra') and pg.evaluate("localStorage.getItem('gda:v1:palabras')") is None, f'respuesta {st}: {dice}')
                resp['st'] = 204; pg.locator('.palabra-campo .btn').click(); pg.wait_for_function("document.querySelector('.palabra').textContent.includes('Gracias por')"); u, d = [e for e in envios if e[1]][-1]; ok(u.endswith('/api/palabras') and json.loads(d) == {'palabra': 'compañía', 'alcaldia': '016'}, f'envía solo {d}')
                pg.locator('.palabra .btn-txt').click(); pg.wait_for_function("document.querySelector('.nube-estado').textContent"); ok('Todavía estamos' in pg.inner_text('.nube-estado'), 'nube vacía: lo dice'); resp['nube'] = None; pg.locator('#f-nube').select_option('015'); pg.wait_for_function("document.querySelector('.nube-estado').textContent.includes('No pudimos')"); ok(envios[-1][0].endswith('/api/palabras?alcaldia=015'), 'pide la alcaldía y, si falla, lo dice')
                resp['nube'] = [{'palabra': 'sombra', 'veces': 128}]; pg.locator('#f-nube').select_option('016'); pg.wait_for_selector('.nube-caja .nube span'); ok(pg.locator('.nube-lista li').count() == 1, 'con una sola palabra también se dibuja'); ctx.close()
            srv2.shutdown()
    b.close()
srv.shutdown(); ok(not errs, 'sin errores de página: ' + '; '.join(errs[:2])); fin()
