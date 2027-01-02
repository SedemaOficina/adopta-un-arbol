"""Menos información en pantalla (v40; Liber, 1 ene 2027): una sola acción principal por pantalla y lo demás a un toque.
1. «Usar mi ubicación» y la liga de un árbol (computadora y teléfono): la calle con la cuadra del árbol marcada y la lista cerrada; «atrás» va a la calle, la colonia y el inicio.
2. La colonia no enseña ninguna calle hasta que se escribe; tampoco cuántos se cuidan. Una calle sin cuadras va directo al mapa en el teléfono.
3. Cada pantalla tiene un solo botón guinda a la vista: inicio, alcaldía, colonia, calle, mapa, ficha (nadie, otras personas, mía) y después de cuidar.
4. Un árbol se elige y se abre su formulario solo con el teclado, en computadora y teléfono.
5. De 320 a 1440 px y con la letra al 200 % (página y solo texto): nada se sale a lo ancho, los botones nuevos miden 44 px y axe sin hallazgos.
Uso: python menos.py [1,2,3,4,5]   (sin números, todas; cada parte tarda alrededor de un minuto)"""
import re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from pantallas import FLAGS, LISTO, CARGADO, servidor, revisiones
ok, fin = revisiones(); partes = sys.argv[1].split(',') if len(sys.argv) > 1 else list('12345'); errs = []
AXE = Path(__file__).parent / 'node_modules' / 'axe-core' / 'axe.min.js'
PC = dict(viewport={'width': 1440, 'height': 900}); CEL = dict(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
AQUI = dict(geolocation={'latitude': 19.39115, 'longitude': -99.15345}, permissions=['geolocation'])
VISTAS = (('computadora', PC), ('teléfono', CEL))
def pagina(b, h='', **o):
    ctx = b.new_context(locale='es-MX', **AQUI, **o); pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto(base + h, timeout=90000); pg.wait_for_function(LISTO, timeout=90000); pg.wait_for_function(CARGADO, timeout=90000); pg.wait_for_timeout(500); return pg
def ir(pg, h):
    pg.evaluate("h => { location.hash = h; }", h); pg.wait_for_timeout(300); pg.wait_for_function(CARGADO, timeout=60000)
    if h.startswith('#arbol'): pg.wait_for_selector(f'#card:not([hidden])[data-idc="{h[7:]}"]', timeout=60000)
    pg.wait_for_timeout(500)
def info(pg):
    if pg.evaluate("document.body.classList.contains('ver-mapa')") and pg.locator('#ver-info').is_visible(): pg.click('#ver-info'); pg.wait_for_timeout(400)
ESTADO = "(() => [document.querySelector('#answer .cab h2').textContent, document.querySelectorAll('.cuadra-t').length, document.querySelectorAll('.cuadra-t[aria-current=\"true\"]').length, document.querySelectorAll('#answer .lista').length, (document.querySelector('.ver-lista') || {getAttribute(){}}).getAttribute('aria-expanded'), document.querySelectorAll('.calle-btn').length])()"
# botones guinda a la vista (con una ventana abierta, solo los de la ventana de encima)
GUINDAS = """(() => { const g = 'rgb(157, 33, 72)', ms = [...document.querySelectorAll('.modal:not([hidden])')], raiz = ms.length ? ms[ms.length - 1] : document.body;
  return [...raiz.querySelectorAll('button, a')].filter(e => e.checkVisibility({visibilityProperty:true}) && !e.closest('[inert]') && getComputedStyle(e).backgroundColor === g && e.getBoundingClientRect().height >= 30).map(e => e.textContent.trim()); })()"""
SALE = "(() => { const v = [...document.querySelectorAll('#answer *, #card *, .modal:not([hidden]) *')].filter(e => !e.closest('.solo-lector, .sv-marco') && e.checkVisibility() && e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0 && getComputedStyle(e).display !== 'inline'); return [document.documentElement.scrollWidth <= innerWidth + 1, v.map(e => e.className || e.tagName).slice(0, 4)]; })()"
def axe(pg):
    pg.add_script_tag(path=str(AXE))
    return [v['id'] + ' ' + str(v['nodes'][0]['target'][0]) for v in pg.evaluate("axe.run(document, {resultTypes:['violations'], runOnly:{type:'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}})")['violations']]
def cuidar(pg):
    pg.locator('#card .btn-primero').click(); pg.wait_for_selector('#f-nombre'); pg.fill('#f-nombre', 'Mariana'); pg.locator('.trato label').first.click(); pg.locator('#f-acepto').check()
    pg.locator('#mc-cuidar form button[type=submit]').click(); pg.wait_for_selector('#mc-cuidar .previa', timeout=30000); pg.wait_for_timeout(500)

with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS); base, srv = servidor()
    if '1' in partes:
        print('1. Por ubicación o por liga, la lista llega cerrada', flush=True)
        for nom, o in VISTAS:
            for como in ('ubicación', 'liga'):
                pg = pagina(b, '#arbol-MIH-029-01545' if como == 'liga' else '', **o)
                if como == 'ubicación': pg.click('#usar-ubic')
                pg.wait_for_selector('#card:not([hidden])', timeout=60000); pg.wait_for_selector('.cuadra-t[aria-current]', state='attached', timeout=30000); pg.wait_for_timeout(500); e = pg.evaluate(ESTADO)
                ok(e[1] > 1 and e[2:] == [1, 0, 'false', 0], f'{nom}, {como}: {e[0]}, {e[1]} cuadras, una marcada, lista cerrada')
                pg.locator('#card .close').first.click(); pg.wait_for_timeout(700); hs = [pg.evaluate('location.hash')]; marcada = pg.locator('.cuadra-t[aria-current]').count()
                for _ in range(2): pg.go_back(); pg.wait_for_timeout(900); hs.append(pg.evaluate('location.hash'))
                ok(hs[0].startswith('#calle-') and marcada == 1 and hs[1].startswith('#colonia-') and hs[2] == '' and pg.url.startswith(base) == (como == 'ubicación'), f'{nom}, {como}: al cerrar la ficha queda su calle; «atrás», la colonia, y otra vez, ' + ('el inicio' if como == 'ubicación' else 'la página de donde venía la liga') + f' ({hs})'); pg.context.close()
        pg = pagina(b, '#arbol-MIH-029-01545'); pg.locator('#card .close').first.click(); pg.wait_for_timeout(500); h = pg.evaluate('location.hash'); pg.context.close()
        pg = pagina(b, h); ok('Horacio' in pg.inner_text('#answer .cab h2') and pg.evaluate('location.hash') == h, f'la dirección de una calle la abre ({h})'); pg.context.close()
        pg = pagina(b, '#calle-1693-no-existe'); ok('Polanco' in pg.inner_text('#answer .cab h2') and pg.evaluate('location.hash') == '#colonia-1693', 'una calle que no existe deja su colonia'); pg.context.close()
    if '2' in partes:
        print('2. La colonia no enseña calles hasta que se escribe', flush=True)
        for nom, o in VISTAS:
            pg = pagina(b, '#colonia-1583', **o); t = pg.inner_text('#answer'); n = pg.locator('.calle-btn').count()
            ok(n == 0 and pg.locator('.cuadra-t, .lista').count() == 0 and not re.search(r'cuidados?\b|Ver las \d+ calles|quien los cuide', t), f'{nom}: sin calles ni «ya cuidados» ({len(t.split())} palabras)')
            pg.fill('#filtro', 'yacat'); pg.wait_for_timeout(300); n = pg.locator('.calle-btn').count(); tt = pg.inner_text('#tp'); pg.fill('#filtro', ''); pg.wait_for_timeout(300)
            ok(n >= 1 and 'Yácatas' in tt and 'cuidado' not in tt and pg.locator('.calle-btn').count() == 0 and pg.evaluate("document.activeElement.id") == 'filtro', f'{nom}: al escribir salen ({n}) y al borrar se van, sin perder el foco')
            ok(pg.locator('details.condicion[open]').count() == 0 and pg.locator('.renglones > *').count() == 3, f'{nom}: tres renglones, «Así está tu colonia» cerrado'); pg.locator('.condicion > summary').click(); ok(pg.locator('.comp-fila:visible').count() == 3, f'{nom}: al tocarlo salen los tres datos')
            # una calle sin cuadras: en el teléfono pasa al mapa
            sin = None
            for letra in 'aeiou':
                pg.fill('#filtro', letra); pg.wait_for_timeout(200)
                ks = pg.evaluate("[...document.querySelectorAll('.calle-btn')].map(x => [x.querySelector('.n').textContent, parseInt(x.querySelector('.k').textContent.replace(',', ''))]).filter(x => x[1] < 15).map(x => x[0])")
                for k in ks[:6]:
                    info(pg); pg.fill('#filtro', k); pg.wait_for_timeout(200); pg.locator('.calle-btn').first.click(); pg.wait_for_timeout(700)
                    if pg.locator('.cuadra-t').count() == 0: sin = k; break
                    info(pg); pg.locator('#answer .volver').click(); pg.wait_for_timeout(400)
                if sin: break
            if not sin: ok(False, 'no se encontró una calle sin cuadras para probar')
            else:
                en_mapa = pg.evaluate("document.body.classList.contains('ver-mapa')"); rot = pg.inner_text('#ver-info').strip() if nom == 'teléfono' else ''
                ok((en_mapa and rot and 'cuadras' not in rot if nom == 'teléfono' else True) and pg.locator('.ver-lista').count() == 1 and pg.locator('.lista').count() == 0, f'{nom}: «{sin}», sin cuadras, ' + (f'va directo al mapa (botón «{rot}») y ' if rot else '') + 'ofrece la lista cerrada')
            pg.context.close()
    if '3' in partes:
        print('3. Un solo botón guinda por pantalla', flush=True)
        for nom, o in VISTAS:
            tel = nom == 'teléfono'; pg = pagina(b, '?sesion', **o); r = {'inicio': pg.evaluate(GUINDAS)}
            ir(pg, '#alcaldia-014'); info(pg); r['alcaldía'] = pg.evaluate(GUINDAS); ir(pg, '#colonia-1583'); info(pg); r['colonia'] = pg.evaluate(GUINDAS)
            pg.fill('#filtro', 'yacatas'); pg.locator('.calle-btn').first.click(); pg.wait_for_timeout(700); r['calle'] = pg.evaluate(GUINDAS); pg.locator('.cuadra-t').first.click(); pg.wait_for_timeout(1500); r['mapa'] = pg.evaluate(GUINDAS)
            ir(pg, '#arbol-MIH-029-01545'); r['ficha con otras'] = pg.evaluate(GUINDAS); f1 = pg.inner_text('.ficha-frase'); ir(pg, '#arbol-MIH-029-01535'); r['ficha de nadie'] = pg.evaluate(GUINDAS); f2 = pg.inner_text('.ficha-frase')
            cuidar(pg); r['después de cuidar'] = pg.evaluate(GUINDAS); pg.keyboard.press('Escape'); pg.wait_for_selector('#m-cuidar', state='hidden'); pg.wait_for_timeout(400); r['ficha mía'] = pg.evaluate(GUINDAS); f3 = pg.inner_text('.ficha-frase')
            quiere = {'inicio': 'Usar mi ubicación', 'colonia': 'Elige un árbol que espera quien lo cuide', 'ficha con otras': 'Súmate: yo también lo cuido', 'ficha de nadie': 'Cuidar este árbol', 'después de cuidar': 'Descargar'}
            ok(all(len(v) <= 1 for v in r.values()) and all(r[k] == [v] for k, v in quiere.items()), f'{nom}: {r}')
            ok(re.match(r'Lo cuidan \d+ personas\. ', f1) and f2.startswith('Nadie lo cuida todavía') and 'lo cuidas' in f3 and pg.locator('.contador, .caras').count() == 0, f'{nom}: una sola frase en la ficha: «{f1}» · «{f2}» · «{f3}»')
            ok(pg.locator('#card .ficha-num').is_visible() != tel, f'{nom}: el número del árbol ' + ('solo en la ficha amplia' if tel else 'al final')); pg.context.close()
    if '4' in partes:
        print('4. Elegir un árbol solo con el teclado', flush=True)
        for nom, o in VISTAS:
            pg = pagina(b, **o); k = pg.keyboard; donde = lambda: pg.evaluate("[document.activeElement.tagName, document.activeElement.className, document.activeElement.textContent.trim().slice(0, 40)]")
            def hasta(sel, tope=40, tecla='Tab'):
                for _ in range(tope):
                    if pg.evaluate("s => document.activeElement.matches(s)", sel): return True
                    k.press(tecla)
                return False
            bien = [hasta('#omni')]; k.type('narvarte poniente'); pg.wait_for_timeout(500); k.press('Enter'); pg.wait_for_selector('#filtro', timeout=60000); pg.wait_for_timeout(500); bien.append(donde()[0] == 'H2')
            bien.append(hasta('#filtro')); k.type('yacatas'); pg.wait_for_timeout(300); bien.append(hasta('.calle-btn')); k.press('Enter'); pg.wait_for_timeout(800); bien.append(donde()[0] == 'H2' and 'Yácatas' in donde()[2])
            bien.append(hasta('.cuadra-t')); k.press('Enter'); pg.wait_for_timeout(1500)
            if nom == 'teléfono': bien.append(pg.evaluate("document.activeElement.id") == 'ver-info'); k.press('Enter'); pg.wait_for_timeout(600)   # al mapa, con el foco en «Ver las cuadras»
            bien.append(hasta('.ver-lista')); k.press('Enter'); pg.wait_for_timeout(300); bien.append(hasta('.lista button[data-idc]')); k.press('Enter'); pg.wait_for_selector('#card:not([hidden])', timeout=20000); pg.wait_for_timeout(700)
            abierta = pg.locator('.lista').count() == 1; bien.append(hasta('#card .btn-primero')); k.press('Enter'); pg.wait_for_selector('#m-cuidar:not([hidden])', timeout=20000)
            ok(all(bien) and abierta, f'{nom}: buscar, calle, cuadra, lista, árbol y «Cuidar este árbol» sin ratón ({bien}); elegido en la lista, la lista sigue abierta ({abierta})'); pg.context.close()
    if '5' in partes:
        print('5. Tamaños, letra al 200 % y axe', flush=True)
        for nom, o, doble in (('320 px', dict(viewport={'width': 320, 'height': 640}, is_mobile=True, has_touch=True), 0), ('360 px', dict(viewport={'width': 360, 'height': 800}, is_mobile=True, has_touch=True), 0), ('390 px', CEL, 0), ('1440 px', PC, 0),
                               ('1440 px al 200 %', dict(viewport={'width': 720, 'height': 450}, device_scale_factor=2), 0), ('390 px, solo texto al 200 %', CEL, 1)):
            pg = pagina(b, '?sesion', **o); mal = []; v = []; altos = []
            def mira(n):
                if doble: pg.evaluate("(() => { const es = [...document.querySelectorAll('#panel-body *, #card *, .modal:not([hidden]) *')].filter(e => !e.dataset.doble).map(e => [e, parseFloat(getComputedStyle(e).fontSize)]); for (const [e, t] of es){ e.dataset.doble = 1; e.style.fontSize = t * 2 + 'px'; e.style.lineHeight = 1.3; } })()")
                x = pg.evaluate(SALE)
                if not x[0] or x[1]: mal.append((n, x))
                altos.extend(pg.evaluate("[...document.querySelectorAll('.volver, .renglon, .renglon > summary, .cuadra-t, .ver-lista, .ligas-inicio button, #con-mensaje, .calle-btn')].filter(e => e.checkVisibility()).map(e => Math.round(e.getBoundingClientRect().height))"))
                if nom in ('320 px', '1440 px'): v.extend(f'{n}: {a}' for a in axe(pg) if not (n == 'mapa' and a.startswith('page-has-heading-one')))   # anterior a la v40: en el teléfono, el mapa solo no tiene título (pendientes.md)
            mira('inicio'); ir(pg, '#alcaldia-014'); info(pg); pg.locator('.condicion > summary').click(); mira('alcaldía'); ir(pg, '#colonia-1583'); info(pg); pg.fill('#filtro', 'a'); pg.locator('.condicion > summary').click(); mira('colonia')
            pg.fill('#filtro', 'yacatas'); pg.locator('.calle-btn').first.click(); pg.wait_for_timeout(700); pg.locator('.cuadra-t').first.click(); pg.wait_for_timeout(1000); mira('mapa'); info(pg); pg.locator('.ver-lista').click(); mira('calle')
            ir(pg, '#arbol-MIH-029-01535'); mira('ficha'); cuidar(pg); pg.locator('#mc-cuidar details.renglon > summary').click(); mira('después de cuidar')
            ok(not mal and min(altos) >= 44, f'{nom}: nada se sale en siete pantallas y los botones nuevos miden {min(altos)} px o más {mal or ""}')
            if nom in ('320 px', '1440 px'): ok(not v, f'{nom}: axe sin hallazgos: ' + ('; '.join(v[:5]) or 'ninguno'))
            pg.context.close()
    b.close()
srv.shutdown(); ok(not errs, 'sin errores de página: ' + '; '.join(errs[:2])); fin()
