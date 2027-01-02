"""Lo que se corrigió en v32r (13 decisiones de Liber del 29 dic 2026) y no debe volver. Las de texto y armado van en rapidas.py.
1. (F4-01) armar.py --produccion se detiene sin el servicio de conteo; produccion.py --paquete no acepta --ensayo.
2. (B1-04) Con un árbol cuidado, a 320 y 360 px «Cómo funciona» y «Mis árboles» miden 44 × 44 o más y caben completos, con el logotipo.
3. (C2-09) Un aviso de error sigue a los 15 s y no quita el foco si nadie tocó un botón; se va al elegir otro lugar; uno de orientación sí se quita.
4. (B6-03) Si nadie contesta el permiso de ubicación, a los 25 s sale el aviso con «Volver a intentar» y el foco va a él; al cerrarlo, regresa
   al botón. Si la ubicación llegó y lo que tarda son los árboles, no dice que la ubicación no llegó.
5. (B1-05) «Aviso de privacidad» y las ligas del resumen de errores miden 44 px, también con el teléfono acostado.
6. (B8-01) Sin DecompressionStream (iOS anterior a 16.4) sale el aviso para actualizar.
7. (decisión 10) La guía no lleva «Avisa si ves»; son cinco videos y la letra E va sin video.
8. (v32t) La ficha de un árbol patrimonial dice la calle del padrón y no la calculada; en la lista sigue en su cuadra.
Uso: python auditoria3.py [2,4]   (los números de las partes; sin nada, todas)"""
import base64, gzip, json, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
from pantallas import FLAGS, LISTO, RAIZ, VISTAS, servidor, revisiones
ok, fin = revisiones()
errs = []
PARTES = sys.argv[1].split(',') if len(sys.argv) > 1 else None
quiere = lambda n: not PARTES or str(n) in PARTES

if quiere(1):
    print('1. (F4-01) Sin conteo no hay versión para el SIA', flush=True)
    correr = lambda *c: subprocess.run([sys.executable, '-X', 'utf8', *c], capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=RAIZ / '03_pruebas')
    sin_conteo = 'SERVIDOR = null' in (RAIZ / '02_fuente' / 'js' / '03_registro.js').read_text(encoding='utf-8')
    if sin_conteo:
        with tempfile.TemporaryDirectory() as tmp:
            r = correr(str(RAIZ / '02_fuente' / 'armar.py'), '--produccion', '--destino', tmp + '/sia')
            ok(r.returncode != 0 and 'servicio de conteo' in r.stderr, f'armar.py --produccion se detiene y dice por qué: «{r.stderr.strip()[:90]}…»')
        r = correr('produccion.py', '--paquete')
        ok(r.returncode != 0 and 'servicio de conteo' in r.stdout + r.stderr, 'produccion.py --paquete no arma el paquete')
    else: print('  (ya hay servicio de conteo: no aplica)', flush=True)
    r = correr('produccion.py', '--paquete', '--ensayo')
    ok(r.returncode != 0 and 'no acepta --ensayo' in r.stderr, 'produccion.py --paquete no acepta --ensayo')

base, srv = servidor()
with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)
    def pagina(ancho=390, alto=844, init=None, movil=True, **o):
        ctx = b.new_context(viewport={'width': ancho, 'height': alto}, is_mobile=movil, has_touch=movil, **o)
        if init: ctx.add_init_script(init)
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); return ctx, pg
    def abrir(pg, h='', base=base): pg.goto(base + h); pg.wait_for_function(LISTO, timeout=120000); pg.wait_for_timeout(1200)
    CAJA = "s => { const e = document.querySelector(s), r = e.getBoundingClientRect(); return [r.width, r.height, r.left, r.right].map(x => Math.round(x * 10) / 10); }"
    visible = lambda pg: pg.evaluate("!document.getElementById('aviso').hidden && document.getElementById('aviso').innerText")

    if quiere(2):
        print('2. (B1-04) La barra con un árbol cuidado', flush=True)
        for ancho in (320, 360, 390):
            ctx, pg = pagina(ancho, 740, init="localStorage.setItem('gda:v1:arboles', '[\"MIH-029-01535\"]')"); abrir(pg)
            info, mis, logo = (pg.evaluate(CAJA, s) for s in ('#abrir-info', '#mis-btn', '.barra .logo-inst'))
            ok(all(x[0] >= 44 and x[1] >= 44 and x[2] >= 0 and x[3] <= ancho for x in (info, mis)) and logo[2] >= 0 and logo[3] <= mis[2] <= info[2] and mis[3] <= info[2],
               f'{ancho} px: «Cómo funciona» {info}, «Mis árboles» {mis} y logotipo {logo} (ancho, alto, izquierda, derecha)')
            ctx.close()

    if quiere(3):
        print('3. (C2-09) Los avisos de error no se quitan solos', flush=True)
        ctx, pg = pagina(); abrir(pg, '#arbol-ZZZ-999-0001')
        pg.wait_for_function("/No encontramos ese árbol/.test(document.getElementById('aviso').innerText)", timeout=30000)
        foco = pg.evaluate("document.getElementById('aviso').contains(document.activeElement)"); pg.wait_for_timeout(15000); t = visible(pg)
        ok(t and 'No encontramos ese árbol' in t and not foco, f'con #arbol-ZZZ-999-0001 el aviso sigue a los 15 s, sin quitar el foco: {str(t).strip()[:60]!r}')
        pg.evaluate("location.hash = '#colonia-1583'"); pg.wait_for_timeout(2500)
        ok(not visible(pg), 'al elegir una colonia, el aviso de error se quita')
        ctx.close()
        ctx, pg = pagina(geolocation={'latitude': 20.5, 'longitude': -99.5}, permissions=['geolocation']); abrir(pg)
        pg.click('#usar-ubic'); pg.wait_for_function("/fuera de las colonias/.test(document.getElementById('aviso').innerText)", timeout=20000)
        pg.wait_for_timeout(7300); a = visible(pg); pg.wait_for_timeout(5000)
        ok(a and not visible(pg), 'un aviso de orientación sigue a los 7.3 s y después se quita solo')
        ctx.close()

    if quiere(4):
        print('4. (B6-03) Nadie contesta el permiso de ubicación', flush=True)
        MUDA = "navigator.geolocation.getCurrentPosition = () => {};"
        ctx, pg = pagina(init=MUDA); abrir(pg); pg.click('#usar-ubic')
        pg.wait_for_function("/No pudimos saber dónde estás/.test(document.getElementById('aviso').innerText)", timeout=40000)
        boton = pg.locator('#aviso .av-accion').inner_text(); foco = pg.evaluate("document.activeElement.id"); ocupado = pg.get_attribute('#usar-ubic', 'aria-busy')
        ok(boton == 'Volver a intentar' and foco == 'aviso' and not ocupado, f'sale el aviso con «{boton}», el foco va a él ({foco}) y el botón queda libre')
        pg.locator('#aviso .av-accion').click(); pg.wait_for_timeout(300)
        ok('Buscando tu ubicación' in str(visible(pg)), '«Volver a intentar» vuelve a pedir la ubicación')
        ctx.close()
        ctx, pg = pagina(init="navigator.geolocation.getCurrentPosition = (bien, mal) => setTimeout(() => mal({code: 1}), 200);"); abrir(pg); pg.click('#usar-ubic')
        pg.wait_for_function("document.activeElement.id === 'aviso'", timeout=10000); pg.locator('#aviso .av-x').click()
        ok(pg.evaluate("document.activeElement.id") == 'usar-ubic', 'al cerrar el aviso con la X, el foco regresa a «Usar mi ubicación»')
        ctx.close()
        base2, srv2 = servidor(demoras={'/datos/arboles_016.txt': 30})
        ctx, pg = pagina(geolocation={'latitude': 19.4316, 'longitude': -99.1925}, permissions=['geolocation']); abrir(pg, base=base2)
        pg.click('#usar-ubic'); pg.wait_for_timeout(27000); t = visible(pg)
        ok(not t or 'No pudimos saber' not in t, f'si la ubicación llegó y tardan los árboles, no dice que no pudimos saber dónde está ({t!r})')
        ctx.close(); srv2.shutdown()

    if quiere(5):
        print('5. (B1-05) Ligas de 44 px', flush=True)
        for ancho, alto in ((390, 844), (320, 740), (844, 390), (1440, 900)):
            ctx, pg = pagina(ancho, alto, movil=ancho < 1000); abrir(pg); alto_de = lambda s: pg.evaluate("s => [...document.querySelectorAll(s)].filter(e => e.offsetParent).map(e => Math.round(e.getBoundingClientRect().height * 10) / 10)", s)
            m = {'inicio': alto_de('.ligas-inicio .btn-txt')}
            pg.evaluate("location.hash = '#arbol-MIH-029-01535'"); pg.wait_for_selector('#card:not([hidden])', timeout=60000); pg.wait_for_timeout(1500)
            g = pg.get_by_role('button', name='Ver más de la ficha')
            if g.count() and g.first.is_visible(): g.first.click(); pg.wait_for_timeout(700)
            pg.locator('#card').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_selector('#m-cuidar:not([hidden])'); pg.wait_for_timeout(400)
            m['formulario'] = alto_de('.nota-simbolico .btn-txt'); pg.locator('#mc-cuidar').get_by_role('button', name='Cuidar este árbol').click(); pg.wait_for_timeout(500)
            m['resumen'] = alto_de('.resumen-errores-enlace')
            ok(all(v and min(v) >= 44 for v in m.values()) and len(m['resumen']) == 3, f'{ancho} × {alto}: alto de cada liga {m}')
            ctx.close()

    if quiere(6):
        print('6. (B8-01) Teléfono sin actualizar', flush=True)
        ctx, pg = pagina(init='delete window.DecompressionStream;'); pg.goto(base); pg.wait_for_timeout(4000); t = pg.inner_text('body')
        ok('Este teléfono o navegador no puede abrir la página' in t, 'sin DecompressionStream sale «Este teléfono o navegador no puede abrir la página…»')
        ctx.close(); errs[:] = [e for e in errs if 'no puede abrir la página' not in e]

    if quiere(7):
        print('7. La guía', flush=True)
        ctx, pg = pagina(); abrir(pg, '#arbol-MIH-029-01536')
        pg.locator('#card').get_by_role('button', name='Ver mi reconocimiento').first.click(); pg.wait_for_selector('#m-cuidar:not([hidden])'); pg.wait_for_timeout(1200)
        pg.locator('#mc-cuidar details.renglon > summary').click(); pg.locator('.guia-bt').click(); pg.wait_for_timeout(400); t = pg.inner_text('#guia-completa')
        v = pg.evaluate("[...document.querySelectorAll('#guia-completa .abc-largo > li')].map(l => l.querySelectorAll('.vid').length)")
        n = pg.locator('#guia-completa .vid').count()
        ok('avisa' not in t.lower() and '¿a quién?' not in t.lower() and v == [1, 1, 1, 1, 0] and n == 5, f'sin «Avisa si ves»; videos por letra {v}, {n} en total')
        ctx.close()
    if quiere(8):
        print('8. La calle de los árboles patrimoniales es la del padrón', flush=True)
        pat = json.loads(gzip.decompress(base64.b64decode((RAIZ / '10_sitio' / 'datos' / 'colonias.txt').read_text(encoding='ascii').strip())))['pat']
        ctx, pg = pagina(1440, 900, movil=False); abrir(pg); mal = []
        for x in pat:
            pg.evaluate(f"location.hash = '#arbol-{x['id']}'")
            try: pg.wait_for_function("n => !document.getElementById('card').hidden && document.getElementById('card').innerText.includes(n)", arg='«' + x['nombre'] + '»', timeout=60000)
            except Exception: mal.append(x['nombre'] + ' (no abre)'); continue
            sub = pg.locator('#card p.sub').first.inner_text()
            if ' · ' + x['calle'] + ' · ' not in sub: mal.append(f"{x['nombre']}: {sub}")
        ok(len(pat) > 15 and not mal, f'{len(pat)} fichas con la calle del padrón: ' + ('; '.join(mal) or 'todas'))
        x = next(x for x in pat if x['nombre'] == 'Laureano'); pg.evaluate(f"location.hash = '#arbol-{x['id']}'")
        pg.wait_for_function("document.getElementById('card').innerText.includes('«Laureano»')", timeout=60000)
        pg.wait_for_selector('.cuadra-t[aria-current]', timeout=30000); pg.locator('.ver-lista').click()   # v40: la lista, a un toque
        try: pg.wait_for_selector('.lista button[aria-pressed="true"][data-idc]', timeout=30000); marcado = True
        except Exception: marcado = False
        ok(marcado, 'y el árbol sigue marcado en la lista del panel, dentro de su cuadra')
        pg.locator('#card .ficha-link[data-k="inv"]').click(); pg.wait_for_selector('#card .desplegado a[href*="wa.me"]')
        wa = pg.evaluate("decodeURIComponent(document.querySelector('#card .desplegado a[href*=\"wa.me\"]').href)")
        ok('Fresas' not in wa, f"el mensaje para compartir no usa la calle calculada: «{wa.split('text=')[-1][:90]}»")
        ctx.close()
    b.close()
srv.shutdown()
ok(not errs, f'sin errores de página ({errs[:2]})')
fin()
