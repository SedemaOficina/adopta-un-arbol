"""Errores que encontró la auditoría de v30 (12 oct 2026) y que no deben volver:
1. «Ciudad» después de mover el mapa a mano vuelve a la ciudad (deck.gl ignoraba un vuelo igual al anterior).
2. Abrir desde «Mis árboles» un árbol de otra colonia deja la ficha abierta (el «atrás» interno la cerraba).
3. «Atrás» con una ventana abierta la cierra y deja la ficha y la dirección como estaban.
4. En el celular, con la información a la vista, el aviso se puede tocar (antes estaba dentro del mapa, que es inert).
5. Cada árbol tiene su borrador del reconocimiento: el nombre del árbol no pasa al siguiente; el de la persona sí.
6. Un dato dañado en el navegador («{}» donde va la lista de árboles) no impide abrir la página.
7. armar.py --produccion no escribe en 10_sitio/ (lo que publica GitHub Pages).
8. (v30d) La caja de calle con un teclado que arma la palabra (Gboard en Android): «Hora» queda «Hora» (antes «HHoHorHoraHora»).
9. (v30d) En Avenida Horacio ninguna cuadra se llama igual que otra y al tocar una se abre solo esa.
10. (v30e) Fotografía del reconocimiento: sin foto no se ve «Quitar fotografía» (antes se veía siempre); con foto, su miniatura y
    «Cambiar fotografía»; «Quitar fotografía» la quita y regresa a «Agregar fotografía».
11. (v30g) «Para probar» es un control del mapa (no está en el panel): abre sus 6 casos, Escape lo cierra y elegir un caso abre su árbol.
12. (v30j) Foto de la calle: la primera ficha pide la foto con el aviso de Google; al pedirla, la ficha de otro árbol ya la trae sola.
    El aviso de privacidad se abre desde ese aviso y desde el panel de inicio, y menciona a Google.
13. (v31, v31c) Formulario de adopción (Estándar de formularios del SIA): sin trato por omisión; tres obligatorias con asterisco y sin «(opcional)»; al confirmar
    vacío no se envía, cada una muestra su mensaje con aria-invalid y el foco va al resumen de errores con sus ligas; el mensaje crece sin barra.
    v32d: orden nombre › trato › compromisos › casilla › opcionales plegados › aviso › botón, sin pie fijo.
14. (v31b) Página del árbol adoptado: vista previa con reconocimiento y guía (v32d: la guía en miniatura); un solo «Descargar» que pregunta el formato; sin los textos
    quitados; aviso de secas destacado; la tarjeta de la guía abre la guía completa; videos como miniaturas, «Próximamente» sin liga.
Uso: python auditoria.py"""
import subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from pantallas import FLAGS, LISTO, CARGADO, VISTAS, servidor, revisiones

RAIZ = Path(__file__).resolve().parents[1]
base, srv = servidor()
ok, fin = revisiones()
with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS); errs = []
    def pagina(vista='escritorio', init=None, **extra):
        ctx = b.new_context(locale='es-MX', **VISTAS[vista], **extra); pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.add_init_script('window.__ETQ = {};' + (init or ''))
        return ctx, pg
    def abrir(pg, h=''):
        pg.goto(base + h); pg.wait_for_function(LISTO, timeout=120000); pg.wait_for_function(CARGADO, timeout=120000); pg.wait_for_timeout(1500)

    print('1. «Ciudad» después de mover el mapa', flush=True)
    ctx, pg = pagina(); abrir(pg); pg.wait_for_timeout(1500)
    z0 = pg.evaluate("window.__ETQ.vista ? window.__ETQ.vista.z : 0")
    m = pg.locator('#map').bounding_box(); pg.mouse.move(m['x'] + m['width'] / 2, m['y'] + m['height'] / 2)
    for _ in range(8): pg.mouse.wheel(0, -120); pg.wait_for_timeout(80)
    pg.wait_for_timeout(1500); z1 = pg.evaluate("window.__ETQ.vista.z")
    pg.click('#zcity')   # v32t: hasta 15 s (con el equipo ocupado, el vuelo del mapa tarda más de los 2.5 s de antes)
    for _ in range(60):
        pg.wait_for_timeout(250)
        if abs(pg.evaluate("window.__ETQ.vista.z") - z0) < .05: break
    z2 = pg.evaluate("window.__ETQ.vista.z")
    ok(z1 > z0 + .8 and abs(z2 - z0) < .3, f'«Ciudad» regresa a la ciudad después de acercar a mano (zoom {z0:.2f} → {z1:.2f} → {z2:.2f})')
    ctx.close()

    print('2. Un árbol de otra colonia desde «Mis árboles»', flush=True)
    ctx, pg = pagina(); abrir(pg, '#colonia-1693')
    pg.fill('#omni', '04330'); pg.wait_for_timeout(500); pg.locator('#omni-list li[role=option]').first.dispatch_event('mousedown'); pg.wait_for_timeout(2000)
    pg.click('#mis-btn'); pg.wait_for_selector('#m-mis:not([hidden])')
    pg.locator('#m-mis').get_by_role('button', name='Ver en el mapa').first.click(); pg.wait_for_timeout(3500)
    ok(pg.is_visible('#card') and pg.evaluate("location.hash").startswith('#arbol-'), f'la ficha se queda abierta ({pg.evaluate("location.hash")})')

    print('3. «Atrás» con una ventana abierta', flush=True)
    pg.locator('#card').get_by_role('button', name='Ver mi reconocimiento').first.click(); pg.wait_for_selector('#m-cuidar:not([hidden])'); h0 = pg.evaluate("location.hash")
    pg.go_back(); pg.wait_for_timeout(1200)
    ok(pg.is_hidden('#m-cuidar') and pg.is_visible('#card') and pg.evaluate("location.hash") == h0, '«atrás» cierra la ventana y deja la ficha y la dirección')
    ctx.close()

    print('4. Aviso en el celular con la información a la vista', flush=True)
    ctx, pg = pagina('cel'); abrir(pg)
    pg.click('#usar-ubic'); pg.wait_for_selector('#aviso:not([hidden])', timeout=20000); pg.wait_for_timeout(800)
    toca = pg.evaluate("""(() => { const x = document.querySelector('#aviso .av-x, #aviso'); const r = x.getBoundingClientRect();
        const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!e && !!e.closest('#aviso'); })()""")
    ok(toca and pg.evaluate("document.body.classList.contains('ver-info')"), 'el aviso queda encima de la información y recibe el toque')
    ctx.close()

    print('5. Un borrador por árbol', flush=True)
    ctx, pg = pagina(); abrir(pg, '#arbol-MIH-029-01535'); pg.wait_for_selector('#card:not([hidden])')
    pg.locator('#card').get_by_role('button', name='Sé la primera persona en cuidarlo').click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
    pg.fill('#f-nombre', 'Ana Prueba'); pg.locator('#mc-cuidar .opcionales > summary').click(); pg.fill('#f-arbol', 'Primero'); pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
    pg.evaluate("location.hash = '#arbol-MIH-029-01619'"); pg.wait_for_timeout(2500)
    bt = pg.locator('#card').get_by_role('button', name='Sé la primera persona en cuidarlo')
    if bt.count():
        bt.click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
        v = pg.evaluate("[document.getElementById('f-nombre').value, document.getElementById('f-arbol').value]")
        ok(v == ['', ''] or v[1] == '', f'el nombre del árbol no pasa al siguiente árbol ({v})')
    else: ok(True, '(el segundo árbol de prueba ya tiene quien lo cuide: sin revisión de borrador)')
    ctx.close()

    print('6. Dato dañado en el navegador', flush=True)
    ctx, pg = pagina(init="try { localStorage.setItem('gda:v1:arboles', '{}'); } catch (e) {}")
    try: abrir(pg); ok(True, 'con «{}» en la lista de árboles la página abre')
    except Exception as e: ok(False, 'con «{}» en la lista de árboles la página no abre: ' + str(e)[:80])
    ctx.close()
    print('8 y 9. Caja de calle y cuadras de Avenida Horacio', flush=True)
    ctx, pg = pagina(); abrir(pg, '#arbol-MIH-029-01545'); pg.wait_for_selector('#card:not([hidden])'); pg.wait_for_timeout(1500)
    ets = pg.locator('.cuadra-t b').all_inner_texts(); dobles = sorted({e for e in ets if ets.count(e) > 1})
    ok(len(ets) > 10 and not dobles, f'{len(ets)} cuadras en Avenida Horacio, ninguna con el mismo nombre' + (f': {dobles}' if dobles else ''))
    pg.locator('.cuadra-t').nth(3).click(); pg.wait_for_timeout(800)
    ok(pg.locator('.cuadra-t[aria-expanded=true]').count() == 1, 'al tocar una cuadra se abre solo esa')
    pg.locator('#filtro').fill(''); pg.wait_for_timeout(400); pg.locator('#filtro').focus(); cdp = ctx.new_cdp_session(pg)
    for t in ('H', 'Ho', 'Hor', 'Hora'):
        cdp.send('Input.imeSetComposition', {'text': t, 'selectionStart': len(t), 'selectionEnd': len(t)}); pg.wait_for_timeout(250)
    cdp.send('Input.insertText', {'text': 'Hora'}); pg.wait_for_timeout(600)
    v = pg.input_value('#filtro'); quedan = pg.locator('.calle-btn').all_inner_texts()
    ok(v == 'Hora' and quedan and all('hora' in q.lower() for q in quedan), f'con un teclado que arma la palabra, la caja dice «{v}» y la lista se filtra ({len(quedan)} calles)')
    ctx.close()

    print('10. Fotografía del reconocimiento', flush=True)
    ctx, pg = pagina('cel'); abrir(pg, '#arbol-MIH-029-01535'); pg.wait_for_selector('#card:not([hidden])')
    pg.locator('#card').get_by_role('button', name='Sé la primera persona en cuidarlo').first.click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
    pg.locator('#mc-cuidar .opcionales > summary').click(); pg.wait_for_timeout(200)   # v32d: la foto va con los opcionales, plegados
    q0 = pg.locator('.foto-quitar').is_visible(); t0 = pg.inner_text('.foto-caja')
    pg.set_input_files('#f-foto', str(RAIZ / '02_fuente' / 'img' / 'tarjeta.jpg')); pg.wait_for_timeout(1200)
    con = pg.evaluate("[document.querySelector('.foto-caja').innerText, !document.querySelector('.foto-mini').hidden, !document.querySelector('.foto-quitar').hidden]")
    pg.locator('.foto-quitar').click(); pg.wait_for_timeout(400)
    sin = pg.evaluate("[document.querySelector('.foto-caja').innerText, document.querySelector('.foto-quitar').hidden, document.querySelector('.foto-mini').hidden]")
    ok(not q0 and t0.strip() == 'Agregar fotografía' and con == ['Cambiar fotografía', True, True] and sin == ['Agregar fotografía', True, True],
       f'fotografía: sin foto «{t0.strip()}» y sin «Quitar» ({not q0}); con foto {con}; al quitarla {sin}')
    ctx.close()

    print('14. Página del árbol adoptado', flush=True)
    for vista in ('escritorio', 'cel'):
        ctx, pg = pagina(vista); abrir(pg, '#arbol-MIH-029-01536'); pg.wait_for_selector('#card:not([hidden])'); pg.wait_for_timeout(800)
        pg.locator('#card').get_by_role('button', name='Ver mi reconocimiento').first.click(); pg.wait_for_selector('#m-cuidar:not([hidden])'); pg.wait_for_timeout(1500)
        txt = pg.inner_text('#mc-cuidar')
        r = pg.evaluate("""(() => { const m = document.getElementById('mc-cuidar');
            return [m.querySelectorAll('.recono canvas').length, m.querySelectorAll('.descargar > .btn').length, document.getElementById('formatos').hidden,
                    !!m.querySelector('.aviso-secas'), document.getElementById('guia-completa').hidden]; })()""")
        sin_textos = 'Imagen horizontal' not in txt and 'Guarda esta página' not in txt and 'Descargar imagen' not in txt
        pg.locator('#mc-cuidar .descargar > .btn').click(); pg.wait_for_timeout(300); formatos = pg.locator('#formatos .btn').all_inner_texts()
        pg.locator('.guia-tarjeta ol').click(); pg.wait_for_timeout(300)
        g = pg.evaluate("""(() => { const c = document.getElementById('guia-completa');
            return [!c.hidden, document.querySelector('.guia-bt').getAttribute('aria-expanded'), c.querySelectorAll('.abc-largo .vid-incr').length,
                    c.querySelectorAll('.vid.pronto a, a.vid.pronto').length, c.querySelectorAll('.vid.pronto').length]; })()""")
        formatos = [f.split('\n')[0].strip() for f in formatos]   # v32d: debajo de cada formato va su peso
        ok(r == [2, 1, True, True, True] and sin_textos and formatos == ['Imagen', 'PDF'] and g[:2] == [True, 'true'] and g[2] == 4 and g[3] == 0 and g[4] == 5,
           f'{vista}: previas, un «Descargar», formato oculto, aviso de secas, guía cerrada {r}; sin textos quitados ({sin_textos}); formatos {formatos}; guía abierta y videos {g}')
        ctx.close()

    print('13. Formulario de adopción', flush=True)
    for vista in ('escritorio', 'cel'):
        ctx, pg = pagina(vista); abrir(pg, '#arbol-MIH-029-01535'); pg.wait_for_selector('#card:not([hidden])'); pg.wait_for_timeout(800)
        pg.locator('#card').get_by_role('button', name='Sé la primera persona en cuidarlo').click(); pg.wait_for_selector('#m-cuidar:not([hidden])'); pg.wait_for_timeout(500)
        sin = pg.evaluate("!document.querySelector('.trato input:checked')"); ast = pg.locator('#mc-cuidar .oblig').count()
        pg.get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_timeout(400)
        # v31c: el foco va al resumen de errores (FRM-33), con una liga por pregunta; sin «(opcional)» (FRM-30)
        f = pg.evaluate("[document.activeElement.classList.contains('resumen-errores'), document.querySelectorAll('#mc-cuidar .campo-error:not([hidden])').length, document.querySelectorAll('#mc-cuidar [aria-invalid=true]').length, !document.querySelector('#mc-cuidar .lienzo')]")
        # v32d: «(opcional)» solo en el título de los opcionales plegados (texto aprobado por Liber); ninguna etiqueta de campo lo dice (FRM-10)
        ligas = pg.locator('#mc-cuidar .resumen-errores-enlace').count(); opc = pg.evaluate("[...document.querySelectorAll('#mc-cuidar label, #mc-cuidar .etq-campo')].some(e => e.textContent.includes('(opcional)'))")
        pg.locator('#mc-cuidar .resumen-errores-enlace').nth(1).click(); pg.wait_for_timeout(200); va = pg.evaluate("document.activeElement.name")
        pg.fill('#f-nombre', 'Ana'); pg.locator('.trato label').first.click(); pg.wait_for_timeout(200); quedan = pg.locator('#mc-cuidar .campo-error:not([hidden])').count()
        resumen_queda = pg.locator('#mc-cuidar .resumen-errores-enlace').count()
        f = f + [ligas == 3, not opc, va == 'trato', resumen_queda == 1]
        pg.locator('#mc-cuidar .opcionales > summary').click(); pg.wait_for_timeout(200)
        h0 = pg.evaluate("document.getElementById('f-carta').offsetHeight"); pg.fill('#f-carta', 'Gracias por la sombra de las tres de la tarde y por el fresco de la banqueta de mi calle, todos los días del año.')
        carta = pg.evaluate("(t => t.offsetHeight >= " + str(h0) + " && t.scrollHeight <= t.clientHeight + 1)(document.getElementById('f-carta'))")
        # v32d (C1-04): nombre › trato › compromisos › casilla › opcionales › aviso «simbólico» › botón, sin pie fijo que tape nada
        nota = pg.evaluate("""(() => { const q = s => document.querySelector('#mc-cuidar ' + s), y = e => e.getBoundingClientRect().top;
            const es = [q('#f-nombre'), q('#f-trato'), q('.compromiso'), q('.acepto'), q('.opcionales'), q('.nota-simbolico'), q('.enviar .btn')];
            return es.every(Boolean) && es.every((e, i) => !i || y(es[i - 1]) < y(e)) && !q('.fijo-abajo'); })()""")
        ok(sin and ast == 3 and f == [True, 3, 3, True, True, True, True, True] and quedan == 1 and carta and nota,
           f'{vista}: sin trato elegido ({sin}), {ast} asteriscos; vacío: foco, mensajes, aria-invalid, sin enviar {f}; al contestar queda {quedan}; mensaje sin barra ({carta}); orden sin pie fijo ({nota})')
        ctx.close()

    print('12. Foto de la calle una vez por visita y aviso de privacidad', flush=True)
    ctx, pg = pagina(); abrir(pg, '#arbol-MIH-029-01535'); pg.wait_for_selector('#card:not([hidden])'); pg.wait_for_timeout(1000)
    antes = pg.evaluate("[!!document.querySelector('#card .sv-pedir'), !!document.querySelector('#card iframe'), (document.querySelector('#card .sv-aviso') || {}).innerText || '']")
    pg.locator('#card .sv-aviso .btn-txt').click(); pg.wait_for_selector('#m-priv:not([hidden])', timeout=10000)
    priv = pg.inner_text('#m-priv'); pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
    pg.locator('#card .sv-pedir').click(); pg.wait_for_timeout(800)
    pedida = pg.evaluate("!!document.querySelector('#card iframe')")
    pg.evaluate("location.hash = '#arbol-MIH-029-01545'"); pg.wait_for_timeout(2500)
    otra = pg.evaluate("[!!document.querySelector('#card iframe'), !!document.querySelector('#card .sv-pedir'), (document.querySelector('#card h2') || {}).innerText]")
    ok(antes[0] and not antes[1] and 'Google' in antes[2] and pedida and otra[0] and not otra[1],
       f'la primera ficha pide la foto con el aviso de Google; pedida, otra ficha la trae sola ({antes[:2]} → {pedida} → {otra})')
    ok('Aviso de privacidad' in priv and 'Google' in priv and pg.is_hidden('#m-priv'), 'el aviso de privacidad se abre desde la foto, menciona a Google y Escape lo cierra')
    ctx.close()
    ctx, pg = pagina('cel'); abrir(pg)
    pg.locator('#answer .fuente-priv .btn-txt').click(); pg.wait_for_selector('#m-priv:not([hidden])', timeout=10000)
    ok(pg.is_visible('#t-priv'), 'en el celular, el aviso de privacidad se abre desde el final del panel de inicio')
    ctx.close()

    print('11. «Para probar» en el mapa', flush=True)
    for vista in ('escritorio', 'cel'):
        ctx, pg = pagina(vista); abrir(pg)
        en_panel = pg.locator('#answer', has_text='Para probar').count()
        if vista == 'cel': pg.click('#ver-mapa'); pg.wait_for_timeout(600)
        pg.click('#probar-btn'); pg.wait_for_timeout(400); n = pg.locator('#probar-menu .fila-btn').count()
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300); cierra = pg.is_hidden('#probar-menu') and pg.evaluate("document.activeElement.id") == 'probar-btn'
        pg.click('#probar-btn'); pg.wait_for_timeout(300); pg.locator('#probar-menu .fila-btn').first.click()
        pg.wait_for_selector('#card:not([hidden])', timeout=60000); pg.wait_for_timeout(1500)
        ok(en_panel == 0 and n == 6 and cierra and pg.is_hidden('#probar-menu') and 'Avenida Horacio' in pg.inner_text('#card'),
           f'{vista}: «Para probar» fuera del panel ({en_panel == 0}), {n} casos, Escape lo cierra ({cierra}) y el primer caso abre su árbol')
        ctx.close()
    ok(not errs, 'sin errores de página: ' + '; '.join(errs[:2]))
    b.close()
srv.shutdown()

print('7. Producción fuera de 10_sitio', flush=True)
r = subprocess.run([sys.executable, '-X', 'utf8', str(RAIZ / '02_fuente' / 'armar.py'), '--produccion'], capture_output=True, text=True, encoding='utf-8', cwd=RAIZ / '02_fuente')
ok(r.returncode != 0 and 'otra carpeta' in (r.stdout + r.stderr), 'armar.py --produccion sin --destino se niega a escribir en 10_sitio/')
fin()
