"""Errores de la auditoría del 20 oct 2026 (bloque 1, v32) que no deben volver. Cada revisión falla en v31i y pasa desde v32.
1. (A5-01) armar.py avisa si un texto de textos.js perdió o cambió una {marca} (la revisión nunca había corrido).
2. (B2-01) Datos: cada árbol está en un archivo de alcaldía que su UGA tiene en INV.ugaAlc (los 1,639,606).
3. (B2-01) La liga de árboles cuya UGA es de otra alcaldía abre su ficha (antes, «No encontramos ese árbol» en 55,176 ligas).
4. (C4-01) Dos pestañas: cuidar en una no borra lo cuidado en la otra, y la otra se entera sin recargar.
5. (E3-01) Con el almacenamiento lleno, el paso 2 y «Mis árboles» avisan que la lista no se guarda.
6. (C4-02, C2-03) Quien llega con la liga de un árbol: «atrás» con el formulario abierto lo cierra y sigue en el sitio; lo escrito sigue ahí.
7. (C2-03) Lo escrito en el formulario se conserva al cerrarlo con Escape o con la X.
8. (B4-02) Dos ventanas encimadas: «atrás» cierra la de arriba; al cerrar las dos, el foco regresa al botón que las abrió.
9. (v38; reemplaza a B7-01) La foto de la calle sale sola y arriba, también en la ficha que abre «Usar mi ubicación», en computadora y celular.
10. (B4-01) El pie fijo del formulario no tapa el campo con el foco (zoom al 200 % y 1440 × 900 con los errores a la vista).
11. (B4-03) Al descargar, el foco se queda en el botón y Escape cierra la ventana.
12. (B5-04) La liga de un árbol sin internet deja «Volver a intentar» en el panel, y al volver la red abre el árbol.
Bloque 2 (v32b):
13. (C2-01) La calle de 640 árboles al azar (40 por alcaldía) se encuentra escrita como en la ficha, sin el tipo, con el tipo abreviado y en
    otro orden (95 % o más; en v31i, 3 %, 97 %, 0 % y 0 %).
14. (C2-01, C1-07, E3-06) En la caja: «Avenida Horacio», «Loma Alta Batalla», «Eje 8 Sur», «508» y «Gustavo A. Madero» llevan a lo buscado;
    Enter con «Narvarte» abre la colonia Narvarte Poniente.
15. (C1-07) En la caja de la colonia, «508» encuentra «Avenida 508».
16. (C1-01) Una colonia sin árboles ofrece el árbol libre más cercano y colonias cercanas con árboles; con la ubicación a más de 500 m,
    el aviso ofrece «Verlo».
17. (B5-03 del revisor 8) Si las calles no llegan, el buscador lo dice y no «No encontramos esa calle».
18. (C2-04 del revisor 3) Con el permiso de ubicación negado, el aviso ofrece «Volver a intentar» y no se va solo.
Bloque 3 (v32c):
19. (D4-04) colonias.txt ya no lleva los nombres de calle: van en nombres_calles.txt y calles_arboles.txt; hay un archivo por UGA con
    los mismos árboles que los de alcaldía.
20. (D4-01) La liga de un árbol dice «Abriendo el árbol que te compartieron…», pide el archivo de su UGA (no el de toda la alcaldía) y
    abre la ficha antes de pedir las calles; cuando llegan los árboles de la alcaldía, la lista del panel marca ese árbol.
21. (E3-03, E3-04) Si la librería del QR llega cortada, la imagen se descarga y el mensaje dice que va sin el código; al volver a
    intentarlo con la librería bien, sale completa.
22. (B5-07) Si la librería del QR no responde, «Preparando…» se termina a los 15 s y el PDF, pedido al mismo tiempo, también se descarga.
Bloque 4 (v32d, decisiones 6 a 8 de Liber del 26 nov):
23. (C1-05) Con …/?sesion: «Mis árboles» vacío y sin «Para probar», con las personas guardianas simuladas; sin ?sesion, todo sigue igual.
24. (C1-02) «Ver mi reconocimiento» en otra visita dice «Ya cuidas este árbol» y por qué hay que escribir el nombre, sin casilla ni compromisos.
25. (C1-03, C2-02) En 360, 390, 430 y 1440 px «Descargar» queda completo en la primera vista del paso 2; los formatos dicen su peso.
26. (C1-04, C2-02, A6-06) Formulario (orden de la v39): nada plegado, compromisos y casilla justo antes del aviso y el botón, sin pie fijo; «Cuidar este árbol»;
    compromisos sin explicación; liga al aviso de privacidad; el resumen dice la pregunta; la opción elegida con círculo, borde y fondo;
    ningún botón con disabled.
Bloque 5 (v32e, decisión 9 de Liber del 26 nov):
27. (A6-01) El relleno del verdor se ve igual a su token (opaco) y los nombres llegan a 4.5:1 sobre lo que de verdad se ve (en v32d, el
    blanco sobre el verdor 4 daba 4.04:1 en colonias y 4.34:1 en alcaldías).
Resto del bloque 5 (v32f):
28. (A6-02, A6-12, A6-13) Los nombres de colonia van encima de sus árboles; los nombres llevan halo de verdad; ninguna letra del mapa bajo 12 px.
29. (A6-03, A6-09, A6-10, A6-08, A6-11) Aros de los árboles y fundas de los contornos de 3:1 contra cada verde; calles sin atenuar; colores
    solo en tokens.
30. (B4-04, B1-01, B1-02, B1-03) Aro de foco en el mapa; la escala no se encima con los créditos; la ficha no tapa los botones (1440, 1366
    y teléfono acostado); el inicio ya no dice «null».
Bloque D4-02 (v32g):
31. (D4-02) Con 4G lenta, «Usar mi ubicación» responde antes de que cargue la página (antes, a los 8 s) y al terminar abre el árbol
    más cercano sin otro toque; lo que se escribe en el buscador mientras tanto dice «Cargando…» y luego da resultados.
v32i (decisiones de Liber del 27 nov y detalles del bloque 6):
32. (C1-06) En el teléfono, «Invitar a alguien» se ve bajo el botón guinda de la ficha compacta y abre las formas de compartir; en la
    computadora no se repite.
33. (C5-01, C5-02, B2-02) Árbol sin colonia: «Árbol en Iztapalapa» en la ficha, el formulario y el mensaje para compartir; las fuentes del
    inicio explican los dos totales; el encabezado de Gustavo A. Madero dice cuántos árboles están en sus colonias.
34. (A6-05) La calle elegida lleva la funda tinta y blanca; textos de riego sin frecuencia ni meses (pendiente 14).
35. (E3-09, E3-05) La fecha del reconocimiento es la de la Ciudad de México aunque el teléfono esté en otra zona; un nombre de solo
    caracteres invisibles no cuenta y uno sin espacios no se sale del reconocimiento.
36. (B6-01, B6-02) Con una ubicación imprecisa (5 km) no se dice «a unos 10 m»: se muestra la colonia y se avisa; si la ubicación tarda,
    el aviso no culpa al permiso.
37. (C4-05, B4-05) Mientras cargan los árboles, la colonia no dice que nadie los cuida (v35: en la frase bajo el nombre); con «reducir movimiento», «+» cambia el zoom sin animación.
Uso: python auditoria2.py"""
import base64, gzip, json, random, re, sys, time, unicodedata
from pathlib import Path
from playwright.sync_api import sync_playwright
from pantallas import FLAGS, LISTO, VISTAS, TAMANOS, SITIO, servidor, revisiones, boton_formato

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / '02_fuente'))
from rutas import leer_textos, marcas_cambiadas
ok, fin = revisiones()

print('1. armar.py avisa si un texto cambió sus marcas', flush=True)
T = leer_textos(); k = next(k for k, v in T.items() if '{alcaldia}' in v)
cambiado = {**T, k: T[k].replace('{alcaldia}', '')}
ok([x[0] for x in marcas_cambiadas(T, cambiado)] == [k] and not marcas_cambiadas(T, T), f'quitar {{alcaldia}} de «{k}» se avisa; sin cambios, nada')

print('2. Cada árbol está en una alcaldía de su UGA (INV.ugaAlc)', flush=True)
P = json.loads(gzip.decompress(base64.b64decode((SITIO / 'datos' / 'colonias.txt').read_text().strip())))
UGAS, UA = P['inv']['ugas'], P['inv'].get('ugaAlc')
def arboles(cve):
    b = gzip.decompress(base64.b64decode((SITIO / 'datos' / f'arboles_{cve}.txt').read_text().strip())); q = 0
    def v():
        nonlocal q; r = sh = 0
        while True:
            x = b[q]; q += 1; r |= (x & 0x7f) << sh; sh += 7
            if not x & 0x80: return -((r + 1) // 2) if r % 2 else r // 2
    col = 0
    for _ in range(v()):
        col += v(); v(); v(); u, s, calle = v(), v(), v(); v(); v(); v(); v(); v()
        yield u, s, col, calle
ABR2MUN = {'AZC': '002', 'COY': '003', 'CUJ': '004', 'GAM': '005', 'IZC': '006', 'IZP': '007', 'MAC': '008', 'MLP': '009', 'AOB': '010', 'TLH': '011',
           'TLP': '012', 'XOC': '013', 'BJU': '014', 'CUH': '015', 'MIH': '016', 'VCA': '017'}   # la de las tres letras de la clave (02_datos.js)
fuera, total, muestra = 0, 0, {}   # muestra: un árbol por cada combinación (letras de la clave, alcaldía de su archivo) distinta
con_calle = {}   # por alcaldía: (colonia, calle) de los árboles que tienen las dos (parte 13)
for f in sorted((SITIO / 'datos').glob('arboles_*.txt')):
    cve = f.stem.split('_')[1]
    for u, s, col, calle in arboles(cve):
        total += 1
        if not UA or cve not in UA[u]: fuera += 1
        if ABR2MUN[UGAS[u][:3]] != cve: muestra.setdefault((UGAS[u][:3], cve), f'{UGAS[u]}-{s:05d}')
        if col >= 0 and calle >= 0: con_calle.setdefault(cve, []).append((col, calle))
ok(UA is not None and fuera == 0 and total == 1639606, f'{total:,} árboles; {fuera} en un archivo que su UGA no lista; {len(muestra)} combinaciones clave → otra alcaldía')

print('19. Nombres de calle fuera de colonias.txt y archivos por UGA', flush=True)
b64gz = lambda f: gzip.decompress(base64.b64decode((SITIO / 'datos' / f).read_text().strip()))
nombres_ok = (SITIO / 'datos' / 'nombres_calles.txt').is_file() and (SITIO / 'datos' / 'calles_arboles.txt').is_file()
ok('names' not in P and 'calles' not in P['inv'] and nombres_ok and len(json.loads(b64gz('nombres_calles.txt'))) > 20000,
   f'colonias.txt pesa {(SITIO / "datos" / "colonias.txt").stat().st_size // 1024} KB, sin los nombres de calle (antes 616 KB); los nombres van aparte')
uga_dir = SITIO / 'datos' / 'uga'; en_uga = 0
if uga_dir.is_dir():
    for f in uga_dir.glob('*.txt'):
        for linea in f.read_text().split('\n'):
            cve, t = linea.split(':', 1); b = gzip.decompress(base64.b64decode(t)); r = sh = q = 0
            while True:
                x = b[q]; q += 1; r |= (x & 0x7f) << sh; sh += 7
                if not x & 0x80: break
            en_uga += r // 2
ok(uga_dir.is_dir() and len(list(uga_dir.glob('*.txt'))) == len(UGAS) and en_uga == total, f'{len(list(uga_dir.glob("*.txt"))) if uga_dir.is_dir() else 0} archivos por UGA con {en_uga:,} árboles (los mismos {total:,} de los archivos de alcaldía)')

# Parte 13: la muestra del revisor 7 de la auditoría (c1_busqueda_calles.py): 40 árboles por alcaldía y sus formas de escribir la calle
plano = lambda t: unicodedata.normalize('NFD', t or '').encode('ascii', 'ignore').decode().lower().strip()
TIPOS = ['Eje Vial', 'Calle', 'Cerrada', 'Privada', 'Avenida', 'Andador', 'Callejón', 'Prolongación', 'Circuito', 'Peatonal', 'Calzada', 'Retorno', 'Continuación',
         'Carretera', 'Periférico', 'Autopista', 'Diagonal', 'Boulevard', 'Viaducto', 'Callejóncito', 'Corredor', 'Pasaje', 'Ampliación', 'Camino']
ABREV = {'Avenida': 'Av.', 'Calle': 'C.', 'Cerrada': 'Cda.', 'Privada': 'Priv.', 'Calzada': 'Calz.', 'Andador': 'And.', 'Callejón': 'Cjón.', 'Prolongación': 'Prol.',
         'Eje Vial': 'Eje', 'Circuito': 'Cto.', 'Retorno': 'Ret.', 'Boulevard': 'Blvd.', 'Carretera': 'Carr.'}
# v32c: los nombres de calle van en sus propios archivos (antes, en colonias.txt)
NOMBRES = P.get('names') or json.loads(b64gz('nombres_calles.txt')); CALLES_ARB = P['inv'].get('calles') or json.loads(b64gz('calles_arboles.txt'))
NOMBRES_INEGI = {plano(n) for n in NOMBRES}
rnd = random.Random(20261020); CASOS = []   # (variante, escrito, colonia, nombres que cuentan)
for cve in sorted(con_calle):
    for col, ic in rnd.sample(con_calle[cve], 40):
        calle = CALLES_ARB[ic]; tipo, nom = next(((t, calle[len(t) + 1:]) for t in TIPOS if calle.startswith(t + ' ')), ('', calle))
        objetivo = {plano(nom), plano(calle)} & NOMBRES_INEGI
        if not objetivo: continue
        vs = {'como en la ficha': calle, 'sin el tipo': nom}
        if tipo in ABREV: vs['tipo abreviado'] = ABREV[tipo] + ' ' + nom
        pal = nom.split()
        if len(pal) >= 2 and not re.search(r'\d', nom): vs['otro orden'] = ' '.join(pal[1:] + pal[:1])
        CASOS += [(k, q, col, sorted(objetivo)) for k, q in vs.items()]

base, srv = servidor()
with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS); errs = []
    def pagina(vista='escritorio', init=None, ctx=None, **extra):
        ctx = ctx or b.new_context(locale='es-MX', **(VISTAS[vista] if isinstance(vista, str) else vista), **extra); pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        if init: pg.add_init_script(init)
        return ctx, pg
    def abrir(pg, h=''):
        pg.goto(base + h); pg.wait_for_function(LISTO, timeout=120000)
        if h.startswith('#arbol-'): pg.wait_for_selector('#card:not([hidden])', timeout=60000)
    def cuidar(pg, nombre):
        pg.locator('#card').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
        pg.fill('#f-nombre', nombre); pg.locator('.trato label').first.click(); pg.locator('.acepto input').check()
        pg.locator('#mc-cuidar').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_function("/Paso 2 de 2/.test(document.getElementById('mc-cuidar').textContent)", timeout=20000)
    def logra(f):   # True si f() termina sin error (una espera que se cumple); así una falla se reporta y la prueba sigue con lo demás
        try: f(); return True
        except Exception: return False
    # De 3 puntos del control con el foco (centro y dos esquinas), cuántos tapa el pie fijo o la X de la ventana, o quedan fuera de la pantalla.
    # El campo de la foto está escondido a propósito: se mide su etiqueta («Agregar fotografía»), que es lo que se ve.
    TAPADO = """(() => { let e = document.activeElement; if (!e || e === document.body) return 3;
      if (e.type === 'file') e = document.querySelector('label[for="' + e.id + '"]') || e;
      const r = e.getBoundingClientRect(), ps = [[r.left + r.width / 2, r.top + r.height / 2], [r.left + 4, r.top + 4], [r.right - 4, r.bottom - 4]];
      const tapa = t => t && !e.contains(t) && (t.closest('.fijo-abajo') && !e.closest('.fijo-abajo') || t.closest('.modal-card > .close'));
      return ps.filter(([x, y]) => y < 0 || y > innerHeight || tapa(document.elementFromPoint(x, y))).length; })()"""

    print('3. Ligas de árboles cuya UGA es de otra alcaldía', flush=True)
    ligas = ['BJU-002-03670', 'AZC-004-00140'] + [muestra[k] for k in sorted(muestra)[::max(1, len(muestra) // 4)]][:4]
    ctx, pg = pagina()
    for idc in ligas:
        pg.goto('about:blank'); pg.goto(base + '#arbol-' + idc); pg.wait_for_function(LISTO, timeout=120000)
        try: pg.wait_for_function(f"!document.getElementById('card').hidden && document.getElementById('card').dataset.idc === {json.dumps(idc)}", timeout=30000); abre = True
        except Exception: abre = False
        ok(abre, f'la liga #arbol-{idc} abre su ficha')
    ctx.close()

    print('4. Dos pestañas del mismo navegador', flush=True)
    ctx, a = pagina(); abrir(a, '#arbol-MIH-029-01535'); _, bb = pagina(ctx=ctx); abrir(bb, '#arbol-MIH-027-01141')
    cuidar(a, 'Persona A'); cuidar(bb, 'Persona B')
    guardado = json.loads(bb.evaluate("localStorage.getItem('gda:v1:arboles')"))
    ok({'MIH-029-01535', 'MIH-027-01141'} <= set(guardado), f'quedan guardados los árboles de las dos pestañas: {guardado}')
    ok(logra(lambda: a.wait_for_function("document.getElementById('mis-n').textContent.trim() === '3'", timeout=5000)),
       f'la primera pestaña cuenta, sin recargar, el árbol que cuidó la otra (3 con el de ejemplo; dice {a.inner_text("#mis-n").strip()})')
    a.keyboard.press('Escape'); a.wait_for_selector('#m-cuidar', state='hidden'); a.click('#mis-btn'); a.wait_for_selector('#m-mis:not([hidden])')
    bb.keyboard.press('Escape'); bb.wait_for_selector('#m-cuidar', state='hidden'); bb.wait_for_timeout(300); bb.evaluate("location.hash = '#arbol-MIH-029-01619'")
    bb.wait_for_selector('#card:not([hidden])[data-idc="MIH-029-01619"]', timeout=30000); cuidar(bb, 'Persona B')
    al_dia = logra(lambda: a.wait_for_function("document.querySelectorAll('#mc-mis .mis-lista li').length === 4", timeout=5000))
    a.keyboard.press('Escape'); a.wait_for_timeout(400)
    ok(al_dia and a.locator('#m-mis').is_hidden(), '«Mis árboles» abierto en la primera pestaña se pone al día con el árbol de la otra, y Escape lo sigue cerrando')
    ctx.close()

    print('5. Almacenamiento lleno', flush=True)
    ctx, pg = pagina(init="if (window === top) Storage.prototype.setItem = function(){ throw new DOMException('lleno', 'QuotaExceededError'); };")
    abrir(pg, '#arbol-MIH-029-01535'); cuidar(pg, 'Ana')
    aviso_p2 = pg.locator('#mc-cuidar .aviso-guardar')
    ok(aviso_p2.count() and aviso_p2.is_visible(), 'el paso 2 avisa que este navegador no guarda la lista: ' + (aviso_p2.inner_text()[:60] if aviso_p2.count() else '(sin aviso)'))
    pg.keyboard.press('Escape'); pg.wait_for_selector('#m-cuidar', state='hidden'); pg.click('#mis-btn'); pg.wait_for_selector('#m-mis:not([hidden])')
    ok(pg.locator('#mc-mis .aviso-guardar').count() and 'se guarda solo en este navegador' not in pg.inner_text('#mc-mis'), '«Mis árboles» avisa que la lista no se guarda (y ya no dice que se guarda)')
    ctx.close()

    print('6. Llegar con la liga de un árbol y oprimir «atrás» con el formulario abierto', flush=True)
    for vista in ('escritorio', 'cel'):
        ctx, pg = pagina(vista); abrir(pg, '#arbol-MIH-029-01535')
        if vista == 'cel': pg.wait_for_timeout(600)
        pg.locator('#card').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
        pg.fill('#f-nombre', 'Ana Prueba'); pg.go_back(); pg.wait_for_timeout(800)
        sigue = pg.url == base + '#arbol-MIH-029-01535' and pg.locator('#m-cuidar').is_hidden() and pg.locator('#card').is_visible()
        ok(sigue, f'{vista}: «atrás» cierra el formulario y sigue en la ficha ({pg.url.split("/")[-1]})')
        if sigue:
            pg.locator('#card').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
            ok(pg.input_value('#f-nombre') == 'Ana Prueba', f'{vista}: al volver a abrirlo, el nombre escrito sigue ahí')
            pg.click('#mc-cuidar .close'); pg.wait_for_selector('#m-cuidar', state='hidden'); pg.wait_for_timeout(300)
            ok(pg.url == base + '#arbol-MIH-029-01535', f'{vista}: la X lo cierra y la dirección sigue en el árbol')
        ctx.close()

    print('7. Lo escrito no se pierde al cerrar el formulario', flush=True)
    ctx, pg = pagina(); abrir(pg, '#arbol-MIH-029-01535')
    VAL = "[document.getElementById('f-nombre').value, document.getElementById('f-arbol').value, document.getElementById('f-carta').value, document.getElementById('f-palabra').value, (document.querySelector('#f-trato input:checked') || {}).value || null]"
    for cerrar in ('Escape', 'X'):
        pg.locator('#card').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
        pg.fill('#f-nombre', 'Ana ' + cerrar); pg.fill('#f-arbol', 'La Sombrita'); pg.fill('#f-palabra', 'sombra'); pg.fill('#f-carta', 'Gracias por la sombra'); pg.locator('#f-trato label').nth(1).click()
        antes = pg.evaluate(VAL)
        if cerrar == 'Escape': pg.keyboard.press('Escape')
        else: pg.click('#mc-cuidar .close')
        pg.wait_for_selector('#m-cuidar', state='hidden')
        pg.locator('#card').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
        ok(pg.evaluate(VAL) == antes, f'cerrado con {cerrar}: nombre, nombre del árbol, palabra, mensaje y trato siguen ahí')
        pg.keyboard.press('Escape'); pg.wait_for_selector('#m-cuidar', state='hidden')
    ctx.close()

    print('8. Dos ventanas encimadas', flush=True)
    ctx, pg = pagina(); abrir(pg)
    pg.click('#abrir-info'); pg.wait_for_selector('#m-info:not([hidden])'); pg.locator('#mc-info').get_by_role('button', name='Aviso de privacidad').click(); pg.wait_for_selector('#m-priv:not([hidden])')
    pg.go_back(); pg.wait_for_timeout(600)
    ok(pg.locator('#m-priv').is_hidden() and pg.locator('#m-info').is_visible(), '«atrás» cierra el aviso de privacidad y deja «Cómo funciona»')
    for m in ('#m-priv', '#m-info'):
        if pg.locator(m).is_visible(): pg.locator(m).press('Escape'); pg.wait_for_timeout(300)
    ok(pg.evaluate("document.activeElement && document.activeElement.id") == 'abrir-info', 'al cerrar las dos, el foco regresa al botón «Cómo funciona»')
    ctx.close()

    print('9. Foto de la calle y «Usar mi ubicación»', flush=True)
    for nom, o in (('computadora', {}), ('celular', dict(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True))):
        ctx, pg = pagina(o or 'escritorio', geolocation={'latitude': 19.4316, 'longitude': -99.1925}, permissions=['geolocation'])
        lista = "(() => { const c = document.getElementById('card'), f = c.querySelector('.sv-marco iframe'), n = c.querySelector('.ficha-frase'); return !!f && f.getBoundingClientRect().height > 80 && f.getBoundingClientRect().top < n.getBoundingClientRect().top; })()"
        abrir(pg, '#arbol-MIH-029-01535'); pg.wait_for_timeout(500); src = pg.evaluate("(document.querySelector('#card .sv-marco iframe') || {}).src")
        ok(pg.evaluate(lista) and 'Foto de Google Street View.' in pg.inner_text('#card'), f'{nom}: la foto sale sola, antes de la frase y del botón guinda')
        if o: pg.close(); pg = ctx.new_page(); abrir(pg)   # en el celular, desde la portada
        # v40: con un árbol abierto, en la computadora la ubicación se pide desde el mapa
        pg.click('#usar-ubic' if o else '#zloc'); pg.wait_for_function("document.querySelector('#card .cerca')", timeout=30000); pg.wait_for_timeout(1500)
        ok(pg.evaluate(lista) and pg.evaluate("document.querySelector('#card .sv-marco iframe').src") != src, f'{nom}: con «Usar mi ubicación» también, y es la del otro árbol')
        ctx.close()

    print('10. El pie fijo no tapa el campo con el foco', flush=True)
    for nombre, vista in (('zoom al 200 % (720 × 450)', {'viewport': {'width': 720, 'height': 450}}), ('1440 × 900', VISTAS['escritorio'])):
        ctx, pg = pagina(vista); abrir(pg, '#arbol-MIH-029-01535')
        pg.locator('#card').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
        pg.locator('#mc-cuidar').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_selector('.resumen-errores:not([hidden])')
        pg.locator('.resumen-errores-enlace').first.focus(); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
        ok(pg.evaluate("document.activeElement.id") == 'f-nombre' and pg.evaluate(TAPADO) == 0, f'{nombre}: la liga del resumen lleva a «Tu nombre» y se ve completo')
        tapados = []
        for _ in range(14):
            pg.keyboard.press('Tab'); pg.wait_for_timeout(120)
            if pg.evaluate(TAPADO) == 3: tapados.append(pg.evaluate("(document.activeElement.id || document.activeElement.textContent || '').trim().slice(0, 30)"))
        ok(not tapados, f'{nombre}: con Tab, ningún control queda tapado por completo ({tapados})')
        ctx.close()

    print('11. Descargar con el teclado', flush=True)
    ctx, pg = pagina(accept_downloads=True); abrir(pg, '#arbol-MIH-029-01535'); cuidar(pg, 'Ana')
    bt = boton_formato(pg, 'Imagen'); bt.focus(); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
    ok(pg.evaluate("document.activeElement && document.activeElement.textContent.trim()").startswith('Imagen'), 'mientras prepara la imagen, el foco se queda en el botón')
    pg.wait_for_function("/Listo/.test(document.querySelector('#mc-cuidar .recono > .estado').textContent)", timeout=30000)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ok(pg.locator('#m-cuidar').is_hidden(), 'después, Escape cierra la ventana')
    ctx.close()

    print('12. La liga de un árbol sin internet', flush=True)
    ctx, pg = pagina(); corte = {'si': True}
    pg.route('**/datos/arboles_016.txt*', lambda r: r.abort() if corte['si'] else r.continue_())
    pg.route('**/datos/uga/*', lambda r: r.abort() if corte['si'] else r.continue_())   # v32c: la liga entra primero por el archivo de su UGA
    pg.goto(base + '#arbol-MIH-029-01535'); pg.wait_for_function(LISTO, timeout=120000)
    hay = logra(lambda: pg.wait_for_selector('.liga-fallida', timeout=20000))
    ok(hay and pg.locator('.liga-fallida').get_by_role('button', name='Volver a intentar').is_visible(), 'el panel dice que no pudo abrir el árbol y ofrece «Volver a intentar»')
    if hay:
        corte['si'] = False; pg.locator('.liga-fallida').get_by_role('button', name='Volver a intentar').click()
        ok(logra(lambda: pg.wait_for_function("!document.getElementById('card').hidden && document.getElementById('card').dataset.idc === 'MIH-029-01535'", timeout=30000))
           and not pg.locator('.liga-fallida').count(), 'con la red de vuelta, «Volver a intentar» abre el árbol de la liga')
    ctx.close()

    print('13. La calle de 640 árboles al azar, escrita como la escribe la gente', flush=True)
    ctx, pg = pagina(); abrir(pg)
    if pg.evaluate("typeof window.__BUSCAR !== 'function'"): ok(False, 'el sitio no tiene la búsqueda por palabras (window.__BUSCAR)')
    else:
        halladas = {}
        for i in range(0, len(CASOS), 200):
            lote = CASOS[i:i + 200]
            r = pg.evaluate("cs => cs.map(([q, col]) => (window.__BUSCAR(q) || []).filter(x => x[1] === col).map(x => x[0]))", [[q, col] for _, q, col, _ in lote])
            for (k, q, col, obj), nombres in zip(lote, r):
                h = halladas.setdefault(k, [0, 0]); h[1] += 1; h[0] += any(plano(n) in obj for n in nombres)
        for k, (h, n) in halladas.items(): ok(h / n >= .95, f'{k}: {h} de {n} ({100 * h / n:.1f} %; mínimo 95 %)')
    ctx.close()

    print('14. Búsquedas en la caja', flush=True)
    ctx, pg = pagina(); abrir(pg)
    def primeros(q):
        pg.fill('#omni', q); pg.wait_for_function("!document.getElementById('omni-list').hidden", timeout=5000)
        return pg.evaluate("[...document.querySelectorAll('#omni-list li[role=option]')].map(li => li.textContent.trim()).slice(0, 3)")
    for q, espera in (('Avenida Horacio', r'^Calle\s*Horacio'), ('Loma Alta Batalla', r'Batalla de Loma Alta'), ('Eje 8 Sur', r'^Calle\s*8 Sur'), ('508', r'^Calle\s*508'),
                      ('Gustavo A. Madero', r'^Alcaldía\s*Gustavo A\. Madero')):
        r = primeros(q); ok(r and re.search(espera, r[0]), f'«{q}» → {r[0] if r else "(nada)"}')
    pg.fill('#omni', 'Narvarte'); pg.wait_for_function("!document.getElementById('omni-list').hidden"); pg.keyboard.press('Enter')
    ok(logra(lambda: pg.wait_for_function("(document.querySelector('#answer .cab h2') || {}).textContent === 'Col. Narvarte Poniente'", timeout=10000)),
       'Enter con «Narvarte» abre la colonia Narvarte Poniente (antes, «Calle Hacienda Narvarte» de Villa Cuemanco)')
    ctx.close()

    print('15. Un número en la caja de la colonia', flush=True)
    col508 = next((col for l in con_calle.values() for col, ic in l if CALLES_ARB[ic] == 'Avenida 508'), None)
    if col508 is None: ok(False, 'ningún árbol del inventario está en «Avenida 508» (cambió el inventario: elegir otra calle de puro número)')
    else:
        ctx, pg = pagina(); abrir(pg, f'#colonia-{col508}'); pg.wait_for_selector('#filtro', timeout=60000); pg.fill('#filtro', '508')
        ok(logra(lambda: pg.wait_for_function("[...document.querySelectorAll('.calle-btn')].some(b => /Avenida 508/.test(b.textContent))", timeout=5000)),
           f'«508» en la caja de {P["colonias"][col508]["n"]} encuentra «Avenida 508» (antes buscaba números de árbol)')
        ctx.close()

    print('16. Una colonia sin árboles', flush=True)
    for vista in ('escritorio', 'cel'):
        ctx, pg = pagina(vista); abrir(pg, '#colonia-1219')
        hay = logra(lambda: pg.wait_for_selector('#answer .btn-cerca', timeout=30000))
        ok(hay and 'Esta colonia no tiene árboles en el inventario.' in pg.inner_text('#answer') and 'registrando' not in pg.inner_text('#answer') and '¿Buscas uno de tu calle?' not in pg.inner_text('#answer') and pg.locator('#answer .vecinas button').count() >= 1,
           f'{vista}: Col. Del Bosque (Tlalpan) dice que no tiene árboles en el inventario, ofrece el árbol libre más cercano y {pg.locator("#answer .vecinas button").count()} colonias cercanas, sin «¿Buscas uno de tu calle?»')
        if hay:
            pg.click('#answer .btn-cerca')
            ok(logra(lambda: pg.wait_for_function("!document.getElementById('card').hidden && /Nadie lo cuida todavía/.test(document.getElementById('card').textContent)", timeout=20000)),
               f'{vista}: el botón abre la ficha de un árbol que espera quien lo cuide')
        ctx.close()
    ctx, pg = pagina(geolocation={'latitude': 19.293115, 'longitude': -98.974122}, permissions=['geolocation']); abrir(pg)
    pg.click('#usar-ubic'); hay = logra(lambda: pg.wait_for_selector('#aviso .av-accion', timeout=30000))
    ok(hay and 'Verlo' in pg.inner_text('#aviso'), 'con la ubicación a más de 500 m, el aviso ofrece «Verlo»: ' + (pg.inner_text('#aviso')[:70].replace('\n', ' ') if hay else '(sin acción)'))
    if hay:
        pg.click('#aviso .av-accion')
        ok(logra(lambda: pg.wait_for_function("!document.getElementById('card').hidden && document.querySelector('#card .cerca')", timeout=20000)), '«Verlo» abre la ficha con la distancia')
    ctx.close()

    print('17. Las calles no llegan', flush=True)
    ctx, pg = pagina(); pg.route('**/datos/calles.txt*', lambda r: r.abort())
    pg.goto(base); pg.wait_for_function("document.getElementById('loader').hidden", timeout=120000); pg.wait_for_timeout(500)
    pg.fill('#omni', 'Horacio'); pg.wait_for_function("!document.getElementById('omni-list').hidden"); t = pg.inner_text('#omni-list')
    ok('No pudimos cargar las calles' in t and 'No encontramos esa calle' not in t, 'el buscador dice que no llegaron las calles: ' + t[:60].replace('\n', ' '))
    ctx.close()

    print('18. Permiso de ubicación negado', flush=True)
    ctx, pg = pagina(); abrir(pg); pg.click('#usar-ubic')
    hay = logra(lambda: pg.wait_for_selector('#aviso .av-accion', timeout=20000))
    ok(hay and 'Volver a intentar' in pg.inner_text('#aviso'), 'el aviso ofrece «Volver a intentar»')
    pg.wait_for_timeout(11000)
    ok(pg.locator('#aviso').is_visible(), 'y sigue a la vista después de 11 s (antes se iba solo a los 10 s)')
    ctx.close()

    print('20. La liga de un árbol: aviso de espera, archivo de su UGA y calles después', flush=True)
    # El archivo de la UGA tarda 3 s (da tiempo de leer el aviso) y el de toda la alcaldía, 8 s: la ficha debe salir sin esperar este, y las
    # calles deben pedirse después de que llega.
    base3, srv3 = servidor(demoras={'/datos/uga/IZP-096.txt': 3, '/datos/arboles_007.txt': 8})
    ctx, pg = pagina(); pedidos, llegadas = {}, {}
    nom = lambda u: u.split('?')[0].split('/datos/')[-1]
    pg.on('request', lambda q: pedidos.setdefault(nom(q.url), time.time())); pg.on('response', lambda r: llegadas.setdefault(nom(r.url), time.time()))
    pg.goto(base3 + '#arbol-IZP-096-00921'); pg.wait_for_function("document.getElementById('loader').hidden", timeout=120000)
    vio = logra(lambda: pg.wait_for_function("(() => { const a = document.getElementById('aviso'); return !a.hidden && /Abriendo el árbol que te compartieron/.test(a.textContent); })()", timeout=5000))
    ok(vio, 'mientras llega, la página dice «Abriendo el árbol que te compartieron…»')
    pg.wait_for_selector('#card:not([hidden])', timeout=60000); t_ficha = time.time()
    ok('uga/IZP-096.txt' in pedidos and 'arboles_007.txt' not in llegadas, 'la ficha se abre con el archivo de su UGA, sin esperar los árboles de toda la alcaldía')
    pg.wait_for_function("document.documentElement.dataset.calles === 'listas'", timeout=60000)
    ok(pedidos.get('calles.txt', 0) >= llegadas.get('arboles_007.txt', 9e9) - .2, 'las calles se piden cuando ya llegaron los árboles de la alcaldía (antes, al mismo tiempo)')
    marcado = logra(lambda: pg.wait_for_function("document.querySelectorAll('.cuadra-t[aria-current], .ver-lista').length > 0", timeout=60000))
    cerrada = pg.locator('.lista').count() == 0; pg.locator('.ver-lista').click()   # v40: la lista llega cerrada
    marcado = marcado and cerrada and logra(lambda: pg.wait_for_function("!!document.querySelector('.lista button[aria-pressed=\"true\"][data-idc=\"IZP-096-00921\"]')", timeout=10000))
    ok(marcado and pg.evaluate("document.getElementById('card').dataset.idc") == 'IZP-096-00921', 'al llegar los árboles de Iztapalapa, el panel llega a su cuadra con la lista cerrada y, al abrirla, está marcado el árbol de la liga')
    ctx.close(); srv3.shutdown()

    print('21. La librería del QR llega cortada', flush=True)
    ctx, pg = pagina(accept_downloads=True); corta = {'si': True}
    pg.route('**/vendor/qrcode-generator-*.js*', lambda r: r.fulfill(status=200, content_type='text/javascript', body='/* cortado */') if corta['si'] else r.continue_())
    abrir(pg, '#arbol-MIH-029-01535'); cuidar(pg, 'Ana')
    estado = lambda: pg.inner_text('#mc-cuidar .recono > .estado')
    boton_formato(pg, 'Imagen').click()
    ok(logra(lambda: pg.wait_for_function("/^Listo/.test(document.querySelector('#mc-cuidar .recono > .estado').textContent)", timeout=30000)) and 'sin el código' in estado(),
       'la imagen se descarga y el mensaje dice que va sin el código: ' + estado()[:70])
    corta['si'] = False; pg.wait_for_timeout(300); boton_formato(pg, 'Imagen').click()
    ok(logra(lambda: pg.wait_for_function("/^Listo: dos imágenes/.test(document.querySelector('#mc-cuidar .recono > .estado').textContent)", timeout=30000))
       and pg.evaluate("typeof qrcode === 'function'"), 'con la librería bien, la siguiente descarga lleva el código (antes recordaba el archivo cortado): ' + estado()[:50])
    ctx.close()

    print('22. La librería del QR no responde', flush=True)
    ctx, pg = pagina(accept_downloads=True)
    pg.route('**/vendor/qrcode-generator-*.js*', lambda r: None)   # nunca contesta
    abrir(pg, '#arbol-MIH-029-01535'); cuidar(pg, 'Ana')
    boton_formato(pg, 'Imagen').click(); pg.wait_for_timeout(300); t0 = time.time(); pg.locator('#formatos').get_by_role('button', name='PDF').click()
    termino = logra(lambda: pg.wait_for_function("/^Listo/.test(document.querySelector('#mc-cuidar .recono > .estado').textContent)", timeout=25000))
    ok(termino and time.time() - t0 < 20, f'«Preparando…» termina (en {time.time() - t0:.0f} s; antes, nunca) y el PDF pedido al mismo tiempo también se descarga: ' + estado()[:60])
    pg.unroute_all(behavior='ignoreErrors'); ctx.close()   # la petición que nunca contestó se suelta sin error

    print('23. (C1-05) La dirección de la sesión de prueba con personas', flush=True)
    for vista in ('escritorio', 'cel'):
        ctx, pg = pagina(vista); abrir(pg, '?sesion#arbol-MIH-029-01545'); pg.wait_for_selector('#card:not([hidden])', timeout=60000); pg.wait_for_timeout(800)
        mis = pg.evaluate("[document.getElementById('mis-btn').hidden, document.getElementById('mis-n').textContent.trim()]")
        probar = pg.evaluate("(() => { const p = document.getElementById('probar'); return !!p && !p.hidden && !!p.offsetParent; })()")
        cifra = re.search('Lo cuidan ([0-9]+) personas', pg.inner_text('#card .ficha-frase')).group(1)
        pg.evaluate("location.hash = '#arbol-MIH-029-01536'"); pg.wait_for_selector('#card:not([hidden])[data-idc="MIH-029-01536"]', timeout=60000); pg.wait_for_timeout(600)
        ejemplo = pg.locator('#card').get_by_role('button', name='Ver mi reconocimiento').count()
        ok(mis == [True, '0'] and not probar and cifra == '5' and not ejemplo and '?sesion' in pg.url,
           f'{vista}: con ?sesion, «Mis árboles» oculto y en 0 ({mis}), sin «Para probar» ({not probar}), el árbol de ejemplo no es suyo ({not ejemplo}); '
           f'las personas simuladas siguen ({cifra} en MIH-029-01545) y la dirección conserva ?sesion')
        ctx.close()
    ctx, pg = pagina(); abrir(pg)
    ok(pg.evaluate("document.getElementById('mis-n').textContent.trim()") == '1' and pg.locator('#probar').is_visible(), 'sin ?sesion, el sitio de pruebas sigue con el árbol de ejemplo y «Para probar»')
    ctx.close()

    print('24. (C1-02) «Ver mi reconocimiento» en otra visita', flush=True)
    for vista in ('escritorio', 'cel'):
        ctx, pg = pagina(vista); abrir(pg, '#arbol-MIH-029-01535'); cuidar(pg, 'Ana'); pg.close()   # otra página del mismo navegador: el nombre ya no está
        _, pg = pagina(vista, ctx=ctx); abrir(pg, '#arbol-MIH-029-01535'); pg.wait_for_timeout(600)
        pg.locator('#card').get_by_role('button', name='Ver mi reconocimiento').first.click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
        t, tit = pg.inner_text('#mc-cuidar'), pg.inner_text('#t-cuidar').strip()
        sin = 'Vas a cuidar' not in t and 'Paso 1 de 2' not in t and not pg.locator('#mc-cuidar .acepto').count() and not pg.locator('#mc-cuidar .compromiso').count()
        explica = 'por privacidad no lo guardamos' in t
        pg.fill('#f-nombre', 'Ana'); pg.locator('.trato label').first.click(); pg.locator('#mc-cuidar').get_by_role('button', name='Ver mi reconocimiento').click()
        llega = logra(lambda: pg.wait_for_function("/Paso 2 de 2/.test(document.getElementById('mc-cuidar').textContent)", timeout=20000))
        ok(tit == 'Ya cuidas este árbol' and sin and explica and llega,
           f'{vista}: título «{tit}», sin «Vas a cuidar», casilla ni compromisos ({sin}), dice por qué hay que escribir el nombre ({explica}) y «Ver mi reconocimiento» lleva al paso 2 ({llega})')
        pg.locator('#mc-cuidar').get_by_role('button', name='Cambiar mis datos').click(); pg.wait_for_timeout(300)
        ok(pg.inner_text('#t-cuidar').strip() == 'Ya cuidas este árbol' and not pg.locator('#mc-cuidar .ya-cuidas').count() and pg.input_value('#f-nombre') == 'Ana',
           f'{vista}: «Cambiar mis datos» en la misma visita: «Ya cuidas este árbol», con el nombre y sin la explicación')
        ctx.close()

    print('25. (C1-03, C2-02) «Descargar» en la primera vista del paso 2, con formato y peso', flush=True)
    for nombre in ('cel_360', 'cel_390', 'cel_430', 'escritorio_1440'):
        ctx, pg = pagina(TAMANOS[nombre]); abrir(pg, '#arbol-MIH-029-01535'); pg.wait_for_timeout(600); cuidar(pg, 'Mariana Hernández'); pg.wait_for_timeout(500)
        r = pg.evaluate("""(() => { const b = document.querySelector('#mc-cuidar .descargar > .btn').getBoundingClientRect(), p = document.querySelector('#mc-cuidar .previa').getBoundingClientRect();
            return [b.top >= 0 && b.bottom <= innerHeight, b.top >= p.bottom && p.top >= 0, Math.round(b.bottom), innerHeight]; })()""")
        pg.locator('#mc-cuidar .descargar > .btn').click(); pg.wait_for_timeout(200)
        pesos = [t.replace('\n', ' ') for t in pg.locator('#formatos .btn').all_inner_texts()]
        ok(r[0] and r[1] and len(pesos) == 2 and all('KB' in t for t in pesos),
           f'{nombre}: «Descargar» completo en la primera vista, debajo del reconocimiento entero (v40; termina en {r[2]} de {r[3]}); formatos con peso {pesos}')
        ctx.close()

    print('26. (C1-04, C2-02, A6-06) Formulario: orden, botón, aviso, foto, mensajes y opción elegida', flush=True)
    def contraste(a, b):
        def lum(c):
            v = [int(x) / 255 for x in re.findall(r'\d+', c)[:3]]; v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
            return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
        l1, l2 = sorted((lum(a), lum(b)), reverse=True); return (l1 + .05) / (l2 + .05)
    for vista in ('escritorio', 'cel'):
        ctx, pg = pagina(vista); abrir(pg, '#arbol-MIH-029-01535'); pg.wait_for_timeout(600)
        pg.locator('#card').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
        f = pg.evaluate("""(() => { const q = s => document.querySelector('#mc-cuidar ' + s), y = e => e.getBoundingClientRect().top;
          const es = [q('#f-nombre'), q('#f-trato'), q('#f-arbol'), q('#f-palabra'), q('#f-carta'), q('.foto-caja'), q('.compromiso'), q('.acepto'), q('.nota-simbolico'), q('.enviar .btn')];
          const fijo = [...document.querySelectorAll('#mc-cuidar *')].some(e => getComputedStyle(e).position === 'sticky' && !e.classList.contains('close'));
          return {orden: es.every(Boolean) && es.every((e, i) => !i || y(es[i - 1]) < y(e)),
            plegados: document.querySelectorAll('#mc-cuidar details').length, compromisos: [...document.querySelectorAll('.comp-lista li')].map(x => x.textContent).join('|'),
            renglones: new Set([...document.querySelectorAll('.trato label')].map(x => Math.round(y(x)))).size,
            fijo, boton: q('.enviar .btn').textContent.trim(), aviso: !!q('.nota-simbolico button'),
            foto: q('.campo-foto').innerText.trim(),
            circulo: [...document.querySelectorAll('#f-trato input')].every(i => i.offsetWidth >= 16 && getComputedStyle(i).opacity === '1')}; })()""")
        ok(f['orden'] and not f['plegados'] and not f['fijo'],
           f'{vista}: nombre › trato › árbol › palabra › mensaje › foto › compromisos › casilla › aviso › botón ({f["orden"]}), plegados {f["plegados"]}, pie fijo {f["fijo"]}')
        ok(f['boton'] == 'Cuidar este árbol' and f['aviso'] and f['foto'] == 'Agregar fotografía (opcional)' and f['renglones'] == (1 if vista == 'escritorio' else 2)
           and f['compromisos'] == 'ALe doy agua en secas.|BCuido que su cajete respire.|CLe dejo su hojarasca.|DNo lo podo ni lo lastimo.|ELo miro en cada temporada.',
           f'{vista}: botón «{f["boton"]}», liga al aviso de privacidad ({f["aviso"]}), la foto es solo «{f["foto"]}», trato en {f["renglones"]} renglones, compromisos solo con su título')
        pg.locator('#mc-cuidar').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_selector('.resumen-errores:not([hidden])')
        res = pg.inner_text('#mc-cuidar .resumen-errores')
        pg.locator('#mc-cuidar .nota-simbolico button').click(); priv = logra(lambda: pg.wait_for_selector('#m-priv:not([hidden])', timeout=5000))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
        sigue = pg.locator('#m-cuidar').is_visible() and pg.locator('#m-priv').is_hidden()
        ok('cómo quieres que te nombremos' in res and priv and sigue,
           f'{vista}: el resumen dice de qué pregunta se trata; el aviso de privacidad se abre encima del formulario y Escape regresa a él ({priv}, {sigue})')
        pg.locator('.trato label').nth(2).click(); pg.wait_for_timeout(200)
        el_ = pg.evaluate("""(() => { const ls = document.querySelectorAll('#f-trato label'), c = e => getComputedStyle(e);
            return [document.querySelectorAll('#f-trato input')[2].checked, c(ls[2]).borderTopColor !== c(ls[0]).borderTopColor, c(ls[2]).backgroundColor !== c(ls[0]).backgroundColor,
                    c(ls[0]).borderTopColor, c(ls[0]).backgroundColor]; })()""")
        k = contraste(el_[3], el_[4])
        ok(f['circulo'] and all(el_[:3]) and k >= 3, f'{vista}: cada opción de «¿Cómo te nombramos?» muestra su círculo; la elegida cambia de borde y fondo; borde {k:.1f}:1 (mínimo 3)')
        ctx.close()
    fuente = '\n'.join(x.read_text(encoding='utf-8') for x in (RAIZ / '02_fuente' / 'js').glob('*.js'))
    ok(not re.search(r'\.disabled\s*=\s*true|[{,]\s*disabled\s*:\s*true', fuente), 'ningún botón se deshabilita con disabled (FRM-37): se usa aria-disabled')

    print('27. (A6-01) El verdor como se ve en pantalla: relleno opaco y contraste de los nombres', flush=True)
    from collections import Counter
    from io import BytesIO
    from PIL import Image
    hx = lambda c: '#%02X%02X%02X' % tuple(c[:3])
    rgb = lambda h: tuple(int(h.strip()[i:i + 2], 16) for i in (1, 3, 5))
    ctx, pg = pagina(init='window.__ETQ = {};'); abrir(pg); pg.wait_for_timeout(1500)
    tok = pg.evaluate("Object.fromEntries(['--verdor-1', '--verdor-2', '--verdor-3', '--verdor-4', '--verdor-5', '--mapa-sin-dato', '--mapa-tinta'].map(t => [t, getComputedStyle(document.documentElement).getPropertyValue(t).trim().toUpperCase()]))")
    blanco, tinta = (255, 255, 255), rgb(tok['--mapa-tinta'])
    # Con el relleno opaco, lo que se ve es el token: los nombres en tinta van sobre el verdor 1 a 3 y «sin dato», y en blanco sobre el 4 y el 5
    cl = [(t, letra, contraste(str(letra), str(rgb(tok[t])))) for t, letra in [('--mapa-sin-dato', tinta), ('--verdor-1', tinta), ('--verdor-2', tinta), ('--verdor-3', tinta), ('--verdor-4', blanco), ('--verdor-5', blanco)]]
    ok(all(k >= 4.5 for _, _, k in cl), 'nombres sobre cada clase (tinta en sin dato y 1 a 3; blanco en 4 y 5): ' + ', '.join(f'{t[2:]} {k:.2f}' for t, _, k in cl))
    m = pg.locator('#map').bounding_box(); cx, cy = int(m['x'] + m['width'] / 2), int(m['y'] + m['height'] / 2)
    def leer(lon, lat, z, caja):
        pg.evaluate("([a, b, z]) => window.__ETQ.ir(a, b, z)", [lon, lat, z]); pg.wait_for_timeout(2500)
        im = Image.open(BytesIO(pg.screenshot())).convert('RGB')
        return Counter(im.crop(caja).getdata()).most_common(1)[0][0]   # el color que más se repite: el relleno, sin las letras
    centro, abajo = (cx - 120, cy - 120, cx + 120, cy + 120), (cx - 160, cy + 30, cx + 160, cy + 140)
    for nombre, lon, lat, z, t, letra, caja in [('Tlalpan, alcaldía del verdor 4 (z 10.6)', -99.17, 19.20, 10.6, '--verdor-4', blanco, centro),
                                                ('CTM Culhuacán, colonia del verdor 4 (z 13)', -99.114626, 19.324778, 13, '--verdor-4', blanco, abajo),
                                                ('Polanco, colonia del verdor 5 (z 13)', -99.194874, 19.432195, 13, '--verdor-5', blanco, abajo),
                                                ('Obrera, colonia del verdor 3 (z 13)', -99.13914, 19.416338, 13, '--verdor-3', tinta, abajo)]:
        c = leer(lon, lat, z, caja); k = contraste(str(letra), str(c)); igual = max(abs(a - b) for a, b in zip(c, rgb(tok[t]))) <= 2
        ok(igual and k >= 4.5, f'{nombre}: se ve {hx(c)} (el token {t[2:]} es {tok[t]}); {"blanco" if letra == blanco else "tinta"} {k:.2f}:1 (mínimo 4.5; en v32d, 4.04 en colonias y 4.34 en alcaldías)')
    ctx.close()

    print('28. (A6-02, A6-12, A6-13) Nombres del mapa: encima de los árboles, con halo de verdad y de 12 px o más', flush=True)
    ctx, pg = pagina(init='window.__ETQ = {};'); abrir(pg, '#colonia-1693'); pg.wait_for_timeout(3000)
    def ir(lon, lat, z): pg.evaluate("([a, b, z]) => window.__ETQ.ir(a, b, z)", [lon, lat, z]); pg.wait_for_timeout(2500)
    ir(-99.194874, 19.432195, 13.3)
    capas = pg.evaluate("window.__ETQ.capas || []")
    arb = max((i for i, c in enumerate(capas) if c.startswith('arboles-col-')), default=-1); nom = min((i for i, c in enumerate(capas) if c.startswith('lbl-col')), default=-1)
    ok(arb >= 0 and nom > arb, f'Polanco a zoom 13.3: los nombres de colonia se dibujan después de sus árboles (capa {nom}; árboles en la {arb}). Antes, los puntos tapaban el nombre')
    sin_halo, chicos, medidas = set(), set(), 0
    for lon, lat, z in [(-99.14, 19.41, 10.2), (-99.17, 19.20, 10.6), (-99.194874, 19.432195, 12.4), (-99.194874, 19.432195, 13.3), (-99.114626, 19.324778, 13.95),
                        (-99.1905, 19.4325, 15.2), (-99.1905, 19.4325, 15.7), (-99.1905, 19.4325, 17)]:
        ir(lon, lat, z)
        letras = pg.evaluate("window.__ETQ.letras || []"); medidas += len(letras)
        for l in letras:
            if re.match(r'lbl-(alc|col-|anp)', l['capa']) and l['halo'] < 7: sin_halo.add(f"{l['capa']} {l['halo']}")
            if l['s'] < 12: chicos.add(f"{l['capa']} {l['s']}")
    ok(medidas > 0 and not sin_halo, f'{medidas} capas de letras medidas; nombres de alcaldía, colonia y área protegida con halo de verdad (7 o más en el atlas de 64 px; antes 2.4, ~0.5 px en pantalla): {sorted(sin_halo) or "todos"}')
    ok(not chicos, f'ninguna letra del mapa bajo 12 px en 8 vistas, de la ciudad a zoom 17, con insignias y calles: {sorted(chicos) or "ninguna"}')
    ctx.close()

    print('29. (A6-03, A6-09, A6-10, A6-08, A6-11) Símbolos y líneas que se distinguen de lo de atrás y colores solo en tokens', flush=True)
    css = (RAIZ / '02_fuente' / 'css' / 'estilos.css').read_text(encoding='utf-8'); TK = {}
    for k, v in re.findall(r'(--[\w-]+)\s*:\s*(#[0-9A-Fa-f]{6})', css): TK.setdefault(k, v.upper())
    c3 = lambda a, b2: contraste(str(rgb(a)), str(rgb(b2)))
    clases = ['--mapa-sin-dato'] + [f'--verdor-{i}' for i in range(1, 6)]
    claro = lambda t: t == '--mapa-sin-dato' or int(t[-1]) <= 3
    rellenos = {'espera': TK['--arbol'], 'ya lo cuidan': TK['--guinda'], 'patrimonial espera': TK['--pat'], 'patrimonial cuidan': TK['--guinda']}
    peor = min((max(c3(TK['--mapa-tinta'] if claro(c) else '#FFFFFF', TK[c]), c3(f, TK[c])), n, c) for n, f in rellenos.items() for c in clases)
    ok(peor[0] >= 3, f'árboles de la colonia elegida sobre su verde (aro tinta en sin dato y 1 a 3, blanco en 4 y 5): el par más bajo da {peor[0]:.2f}:1 ({peor[1]} sobre {peor[2][2:]}; antes 1.2 en el 5)')
    funda = min((max(c3(TK['--mapa-tinta'], TK[c]), c3('#FFFFFF', TK[c])), c) for c in clases)
    ok(funda[0] >= 3, f'contorno de la colonia elegida y alcaldía resaltada con funda tinta y blanca: al menos {funda[0]:.2f}:1 contra cada verde (antes 1.5 a 2.4 en el verdor 4)')
    calles = min(c3(TK['--mapa-calle-nombre'], TK[f]) for f in ['--fondo-suelo', '--fondo-manzana', '--fondo-verde', '--fondo-agua'])
    ok(calles >= 4.5 and '--mapa-calle-atenuada' not in css, f'nombres de calle sin atenuar: al menos {calles:.2f}:1 sobre suelo, manzana, parque y agua (el atenuado daba 3.3)')
    sin_com = re.sub(r'/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), css, flags=re.S)
    raices = [(m.start(), m.end()) for m in re.finditer(r':root[^{]*\{[^}]*\}', sin_com)]
    fuera = sorted({m.group(0) for m in re.finditer(r'rgba?\([^)]*\)|#[0-9a-fA-F]{3,8}\b', sin_com) if not any(a <= m.start() < b2 for a, b2 in raices)
                    and not re.match(r'(#fff(fff)?$|rgba?\(\s*255\s*,\s*255\s*,\s*255)', m.group(0), re.I)})
    ok(not fuera, f'estilos.css sin colores escritos a mano fuera de :root, salvo el blanco (antes 23): {fuera or "ninguno"}')

    print('30. (B4-04, B1-01, B1-02, B1-03) Foco del mapa, escala y ficha que no tapa los botones', flush=True)
    caja = lambda pg, s: pg.evaluate(f"(() => {{ const e = document.querySelector({json.dumps(s)}); if (!e || !e.getClientRects().length) return null; const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }})()")
    ctx, pg = pagina(); abrir(pg); pg.wait_for_timeout(800)
    esc, cre = caja(pg, '#escala'), caja(pg, '.attrib')
    ok(esc and cre and esc[3] <= cre[1], f'la escala termina arriba de los créditos del mapa ({esc and round(esc[3])} contra {cre and round(cre[1])}; antes se encimaba 7 px)')
    ok('null' not in [x.strip() for x in pg.inner_text('#answer').split('\n')], 'el inicio no dice «null» debajo del buscador (pasaba desde v32)')
    pg.evaluate("document.querySelector('#map canvas').focus()")
    aro = pg.evaluate("(() => { const c = document.querySelector('#map canvas'), s = getComputedStyle(c); return [document.activeElement === c, s.outlineStyle, parseFloat(s.outlineWidth)]; })()")
    ok(aro[0] and aro[1] == 'solid' and aro[2] >= 3, f'el mapa con el foco muestra el aro de 3 px ({aro}; deck.gl lo quitaba con outline:none)')
    ctx.close()
    for nombre, vista in (('1440 × 900', VISTAS['escritorio']), ('1366 × 768', {'viewport': {'width': 1366, 'height': 768}})):
        ctx, pg = pagina(vista); abrir(pg, '#arbol-MIH-029-01535'); pg.wait_for_timeout(1500)
        fi, bar = caja(pg, '#card'), caja(pg, '.toolbar')
        ok(fi and bar and fi[1] >= bar[3], f'{nombre}: la ficha empieza debajo de los botones del mapa (ficha en y = {fi and round(fi[1])}, botones hasta {bar and round(bar[3])})')
        ctx.close()
    ctx, pg = pagina({'viewport': {'width': 844, 'height': 390}, 'is_mobile': True, 'has_touch': True}); abrir(pg, '#arbol-MIH-029-01535'); pg.wait_for_timeout(2500)
    fi, bar = caja(pg, '#card'), caja(pg, '.toolbar')
    bt = pg.locator('#card').get_by_role('button', name='Cuidar este árbol').first.bounding_box()
    ok(fi and bar and bt and fi[0] >= bar[2] and bt['y'] >= fi[1] and bt['y'] + bt['height'] <= 390 and fi[2] - fi[0] <= 844 * .55,
       f'teléfono acostado (844 × 390): la ficha va a la derecha ({fi and [round(v) for v in fi]}), sin tapar los botones del mapa, y su botón guinda se ve completo (antes, 14 px)')
    ctx.close()
    print('31. (D4-02) El panel responde antes de que llegue lo demás', flush=True)
    RED = {'offline': False, 'latency': 562.5, 'downloadThroughput': 1.44e6 / 8, 'uploadThroughput': 675e3 / 8}   # 4G lenta (perfil de Chrome)
    def lenta(pg):
        cdp = pg.context.new_cdp_session(pg); cdp.send('Network.enable'); cdp.send('Network.setCacheDisabled', {'cacheDisabled': True}); cdp.send('Network.emulateNetworkConditions', RED)
    ctx, pg = pagina('cel', geolocation={'latitude': 19.4316, 'longitude': -99.1925}, permissions=['geolocation']); lenta(pg)
    t0 = time.time(); pg.goto(base, wait_until='commit', timeout=120000); pg.wait_for_selector('#usar-ubic', state='visible', timeout=60000)
    responde = None
    while time.time() - t0 < 60:
        pg.locator('#usar-ubic').dispatch_event('click')
        if pg.evaluate("document.getElementById('usar-ubic').getAttribute('aria-busy') === 'true'"): responde = time.time() - t0; break
        pg.wait_for_timeout(200)
    antes = not pg.evaluate("!!window.APP_LISTA")
    abre = logra(lambda: pg.wait_for_selector('#card:not([hidden])', timeout=120000))
    ok(responde is not None and responde < 4 and antes and abre,
       f'con 4G lenta, «Usar mi ubicación» responde a los {responde if responde is None else round(responde, 1)} s, antes de que cargue la página ({antes}; antes, a los 8 s), y al terminar abre el árbol más cercano sin otro toque ({abre})')
    ctx.close()
    ctx, pg = pagina('cel'); lenta(pg)
    pg.goto(base, wait_until='commit', timeout=120000); pg.wait_for_selector('#omni', state='visible', timeout=60000); pg.wait_for_timeout(1500)
    pg.locator('#omni').fill('Narvarte'); pg.wait_for_timeout(300)
    espera = pg.evaluate("[!window.APP_LISTA, !document.getElementById('omni-list').hidden, document.getElementById('omni-list').textContent]")
    salen = logra(lambda: pg.wait_for_function("window.APP_LISTA && /Narvarte/.test(document.getElementById('omni-list').textContent) && !/Cargando/.test(document.getElementById('omni-list').textContent)", timeout=120000))
    ok(espera[0] and espera[1] and 'Cargando' in espera[2] and salen, f'lo que se escribe antes de que cargue dice «{espera[2][:30]}» y, al cargar, salen los resultados ({salen})')
    ctx.close()

    print('32. (C1-06) «Invitar a alguien» en la ficha compacta del teléfono', flush=True)
    for nombre in ('cel_360', 'cel_390', 'cel_430'):
        ctx, pg = pagina(TAMANOS[nombre]); abrir(pg, '#arbol-MIH-029-01535'); pg.wait_for_timeout(1500)
        alto = TAMANOS[nombre]['viewport']['height']
        inv, bt = pg.locator('#card .invitar-rapido'), pg.locator('#card').get_by_role('button', name='Cuidar este árbol').first
        ci, cb = (inv.bounding_box() if inv.count() else None), bt.bounding_box()
        compacta = not pg.evaluate("document.getElementById('card').classList.contains('amplia')")
        visible = bool(ci and cb and compacta and ci['y'] >= cb['y'] + cb['height'] - 1 and ci['y'] + ci['height'] <= alto and ci['height'] >= 44)
        if inv.count(): inv.click(); pg.wait_for_timeout(1500)
        iconos = pg.locator('#card .desplegado .ic-btn').count()
        foco = pg.evaluate("document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.k || null : null")
        ok(visible and iconos >= 4 and foco == 'inv',
           f'{nombre}: «Invitar a alguien» se ve en la ficha compacta, bajo el botón guinda y dentro de la pantalla ({ci and round(ci["y"])} de {alto}); '
           f'al tocarlo, {iconos} formas de compartir y el foco en «Invitar a alguien a cuidarlo» ({foco})')
        ctx.close()
    ctx, pg = pagina(); abrir(pg, '#arbol-MIH-029-01535'); pg.wait_for_timeout(800)
    ok(not pg.locator('#card .invitar-rapido').count() and pg.locator('#card .ficha-link[data-k="inv"]').is_visible(), 'en la computadora no se repite: sigue «Invitar a alguien a cuidarlo» en la ficha')
    ctx.close()

    print('33. (C5-01, C5-02, B2-02) Árbol sin colonia, totales del inicio y encabezado de la alcaldía', flush=True)
    ctx, pg = pagina('cel'); abrir(pg, '#arbol-TLP-038-00001'); pg.wait_for_timeout(1000)
    tit, sub, todo = pg.inner_text('#card h2.calle-t').strip(), pg.locator('#card p.sub').first.inner_text().strip(), pg.inner_text('#card')
    ok(tit == 'Árbol en Tlalpan' and sub == 'Tlalpan' and 'Fuera del catálogo' not in todo, f'ficha: «{tit}» y «{sub}» (antes «Árbol de Fuera del catálogo de colonias»)')
    ctx.close()
    ctx, pg = pagina(); abrir(pg, '#arbol-TLP-038-00001'); pg.wait_for_timeout(1000)
    pg.locator('#card .ficha-link[data-k="inv"]').click(); pg.wait_for_timeout(1200)
    wa = pg.evaluate("(() => { const a = document.querySelector('#card .desplegado a[href*=\"wa.me\"]'); return a ? decodeURIComponent(a.href) : ''; })()")
    ok('Este árbol de Tlalpan' in wa and 'Fuera' not in wa, f'mensaje para compartir: «{wa.split("text=")[-1][:70]}»')
    pg.locator('#card').get_by_role('button', name='Cuidar este árbol').first.click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
    t = pg.inner_text('#mc-cuidar')
    ok('Tlalpan' in t and 'Fuera del catálogo' not in t, 'el formulario dice «Tlalpan» como lugar del árbol')
    ctx.close()
    ctx, pg = pagina(); abrir(pg)
    pg.click('#abrir-info'); pg.wait_for_selector('#m-info:not([hidden])'); fu = pg.inner_text('#mc-info p.fuentes')
    ok('(SEDEMA y CIGA-UNAM, © CIGA-UNAM 2026), con corte al 11 de diciembre de 2026: 1,639,606 árboles vivos. Colonias:' in fu and 'completando' not in fu and 'registros' not in fu and pg.evaluate("!/registros de árbol|\\{registros\\}/.test(JSON.stringify(TEXTOS))"),
       f'«Cómo funciona» (v40; antes, el inicio): las fuentes dicen los árboles vivos y el corte, sin otros totales («{fu[90:230]}…»)')
    pg.keyboard.press('Escape'); pg.wait_for_selector('#m-info', state='hidden'); pg.evaluate("location.hash = '#alcaldia-005'")
    enc = logra(lambda: pg.wait_for_function("/221,624 árboles; 221,605 en sus 238 colonias/.test(document.getElementById('mapsum').textContent)", timeout=30000))
    ok(enc, f'encabezado de Gustavo A. Madero: «{pg.inner_text("#mapsum").strip()}» (antes «124,141 árboles en 238 colonias»)')
    ctx.close()

    print('34. (A6-05) La calle elegida con funda; riego sin frecuencia ni meses', flush=True)
    ctx, pg = pagina(init='window.__ETQ = {};'); abrir(pg, '#arbol-MIH-029-01535')
    logra(lambda: pg.wait_for_function("window.__ETQ.capas && window.__ETQ.capas.includes('calle-sel')", timeout=30000))
    ids = pg.evaluate("window.__ETQ.capas || []")
    orden = [ids.index(x) if x in ids else -1 for x in ('calle-sel-funda', 'calle-sel-blanco', 'calle-sel')]
    ok(-1 not in orden and orden == sorted(orden), f'la calle elegida se dibuja con franja tinta, franja blanca y el dorado encima (lugares {orden} entre las capas)')
    ctx.close()
    T2 = leer_textos(); riego = [k for k, v in T2.items() if 'una vez por semana' in v or 'noviembre a mayo' in v.lower()]
    ok(not riego, f'ningún texto dice «una vez por semana» ni «de noviembre a mayo» hasta validar el ABC ({riego})')

    print('35. (E3-09, E3-05) Fecha de la Ciudad de México; nombres invisibles o sin espacios', flush=True)
    REG = ("window.__TXT = []; (() => { const f = CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText = function(t, x, y, ...r){"
           " window.__TXT.push([String(t), x, this.measureText(String(t)).width, this.textAlign, this.canvas.width]); return f.call(this, t, x, y, ...r); }; })();")
    ctx, pg = pagina(init=REG, timezone_id='Pacific/Kiritimati')
    pg.clock.set_fixed_time('2026-11-28T02:00:00Z')   # 27 nov a las 20:00 en la Ciudad de México; 28 nov a las 16:00 en Kiritimati (UTC+14)
    abrir(pg, '#arbol-MIH-029-01535'); cuidar(pg, 'Ana'); pg.wait_for_timeout(2000)
    txt = [x[0] for x in pg.evaluate('window.__TXT')]
    ok('27 de noviembre de 2026' in txt and '28 de noviembre de 2026' not in txt, f'con el teléfono en otra zona (28 nov allá), el reconocimiento dice la fecha de la Ciudad de México ({[x for x in txt if "noviembre" in x][:1]})')
    ctx.close()
    ctx, pg = pagina(init=REG); abrir(pg, '#arbol-MIH-029-01535')
    pg.locator('#card').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
    pg.fill('#f-nombre', '​​'); pg.locator('.trato label').first.click(); pg.locator('.acepto input').check()
    pg.locator('#mc-cuidar').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_timeout(1200)
    invisible = 'Paso 2 de 2' not in pg.inner_text('#mc-cuidar') and pg.get_attribute('#f-nombre', 'aria-invalid') == 'true'
    ok(invisible, 'un nombre de solo caracteres invisibles (U+200B) no cuenta como escrito: se pide el nombre (antes pasaba y el reconocimiento salía sin nombre)')
    ctx.close()
    largo = 'Maximilianoalejandrogutierrezdelavegaysantamariadelosangeles' * 2
    ctx, pg = pagina(init=REG); abrir(pg, '#arbol-MIH-029-01535')
    pg.locator('#card').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_selector('#m-cuidar:not([hidden])')
    pg.fill('#f-nombre', largo); pg.locator('.trato label').first.click(); pg.locator('.acepto input').check(); pg.evaluate('window.__TXT = []')
    pg.locator('#mc-cuidar').get_by_role('button', name='Cuidar este árbol').click()
    llega = logra(lambda: pg.wait_for_function("/Paso 2 de 2/.test(document.getElementById('mc-cuidar').textContent)", timeout=20000)); pg.wait_for_timeout(1500)
    trozos = [x for x in pg.evaluate('window.__TXT') if len(x[0]) > 3 and x[0].rstrip('…') in largo]
    fuera = [round(x[1] - x[2] / 2) for x in trozos if x[3] == 'center' and (x[1] - x[2] / 2 < 62 or x[1] + x[2] / 2 > x[4] - 62)]
    ok(llega and len(trozos) >= 2 and not fuera, f'un nombre de {len(largo)} letras sin espacios se parte en renglones dentro del marco ({len(trozos)} trozos dibujados, {len(fuera)} fuera; antes se salía)')
    ctx.close()

    print('36. (B6-01, B6-02) Ubicación imprecisa y ubicación que tarda', flush=True)
    ctx, pg = pagina('cel', geolocation={'latitude': 19.4316, 'longitude': -99.1925, 'accuracy': 5000}, permissions=['geolocation']); abrir(pg); pg.wait_for_timeout(500)
    pg.click('#usar-ubic')
    av = logra(lambda: pg.wait_for_function("/aproximada/.test(document.getElementById('aviso').textContent)", timeout=60000)); pg.wait_for_timeout(800)
    sin_ficha, col, t = pg.evaluate("document.getElementById('card').hidden"), pg.inner_text('#mapsum'), pg.inner_text('#aviso')
    ok(av and sin_ficha and 'Col.' in col and '5.0 km' in t, f'con 5 km de margen: «{t.strip()[:70]}…», sin ficha de un árbol «a unos 10 m» ({sin_ficha}) y con la colonia ({col.splitlines()[0] if col else ""})')
    ctx.close()
    FALLA = "navigator.geolocation.getCurrentPosition = (bien, mal) => setTimeout(() => mal({code: 3, message: 'Timeout expired'}), 300);"
    ctx, pg = pagina('cel', init=FALLA); abrir(pg); pg.wait_for_timeout(500)
    pg.click('#usar-ubic')
    av = logra(lambda: pg.wait_for_function("/tardó demasiado/.test(document.getElementById('aviso').textContent)", timeout=30000))
    t = pg.inner_text('#aviso')
    ok(av and 'permiso' not in t and 'Volver a intentar' in t, f'si la ubicación tarda: «{t.strip()[:70]}…», sin culpar al permiso y con «Volver a intentar»')
    ctx.close()

    print('37. (C4-05, B4-05) Mientras cargan los árboles; «reducir movimiento»', flush=True)
    base2, srv2 = servidor(demoras={'/datos/arboles_016.txt': 10})
    ctx, pg = pagina(); pg.goto(base2 + '#colonia-1693')
    cargando = logra(lambda: pg.wait_for_function("/Cargando/.test(document.getElementById('answer').textContent) && /Polanco/.test(document.getElementById('answer').textContent)", timeout=60000))
    t = pg.inner_text('#answer')
    llegan = logra(lambda: pg.wait_for_function("!/Cargando/.test(document.getElementById('answer').textContent)", timeout=60000))
    t2 = pg.inner_text('#answer')
    ok(cargando and 'árboles dan vida a sus calles.' in t and 'quien los cuide' not in t2 and 'ya tienen quien los cuide' not in t and 'primera persona' not in t and llegan,
       f'mientras cargan los árboles de Miguel Hidalgo, Polanco dice solo el total, no cuántos ni que nadie los cuida ({cargando}); al llegar, tampoco (v40; {llegan})')
    ctx.close(); srv2.shutdown()
    ctx, pg = pagina(reduced_motion='reduce'); abrir(pg); pg.wait_for_timeout(800)
    # Cada vez que cambia la escala se anota su ancho y su rótulo: sin animación, solo se ve el estado final (con un zoom entero el ancho puede repetirse)
    antes = pg.evaluate("(() => { const e = document.querySelector('#escala'); return e.firstChild.style.width + ' ' + e.lastChild.textContent; })()")
    pg.evaluate("window.__ESC = []; const e = document.querySelector('#escala'); new MutationObserver(() => window.__ESC.push(e.firstChild.style.width + ' ' + e.lastChild.textContent)).observe(e, {attributes: true, childList: true, characterData: true, subtree: true})")
    pg.click('#zin'); pg.wait_for_timeout(1200)
    pasos = list(dict.fromkeys(x for x in pg.evaluate('window.__ESC') if x != antes))
    ok(len(pasos) == 1, f'con «reducir movimiento», «+» cambia el zoom de una vez (escala: {antes} → {pasos}; antes, una animación de 250 ms con pasos intermedios)')
    ctx.close()
    b.close()
srv.shutdown()
ok(not errs, f'sin errores de página ({errs[:2]})')
fin()
