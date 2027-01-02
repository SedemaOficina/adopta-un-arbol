"""Retrato de la colonia (v34).
1. El inicio ya no lleva el dato de Paseo de la Reforma (v40).
2. El botón abre la ventana con la imagen; se descarga de 1080 × 1350 y dice qué hacer; las ligas llevan a esa colonia.
3. Escape cierra y el foco regresa al botón. Una colonia con pocos árboles no ofrece retrato. Sin la librería del código, se descarga y lo dice.
Uso: python retrato.py [--sitio <carpeta>]"""
import struct, sys
from pathlib import Path
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
from pantallas import FLAGS, LISTO, SITIO, servidor, revisiones
ok, fin = revisiones(); arg = sys.argv[1:]
base, srv = servidor(Path(arg[arg.index('--sitio') + 1]).resolve() if '--sitio' in arg else SITIO)
BOTON = 'Comparte el retrato de tu colonia'
with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS); errs = []
    for ancho, alto in ((1280, 800), (390, 844), (320, 640)):
        pg = b.new_page(viewport={'width': ancho, 'height': alto}); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); print(f'{ancho} px')
        pg.goto(base); pg.wait_for_function(LISTO, timeout=90000)
        ok(pg.locator('.dato').count() == 0 and 'Reforma' not in pg.inner_text('#answer'), 'v40: el inicio ya no lleva el dato de Paseo de la Reforma')
        pg.evaluate("location.hash = '#colonia-1627'"); bt = pg.get_by_role('button', name=BOTON); bt.wait_for(timeout=60000); bt.click(); pg.wait_for_selector('#m-retrato:not([hidden])')
        with pg.expect_download(timeout=60000) as d: pg.click('#mc-retrato .btn.grande')
        dato = Path(d.value.path()).read_bytes(); ok(d.value.suggested_filename == 'retrato-roma-norte.png' and struct.unpack('>II', dato[16:24]) == (1080, 1350), f'descarga {d.value.suggested_filename}, {len(dato) // 1024} KB')
        pg.wait_for_timeout(300); ok('Listo. Envíala' in pg.inner_text('#mc-retrato'), 'dice qué hacer con la imagen')
        ligas = [unquote(x) for x in pg.evaluate("[...document.querySelectorAll('#mc-retrato a[href]')].map(a => a.href)")]
        ok(len(ligas) == 3 and all('#colonia-1627' in x for x in ligas), 'WhatsApp, X y Facebook llevan a la colonia')
        ok(pg.evaluate("(() => { const m = document.getElementById('mc-retrato'); return m.scrollWidth <= m.clientWidth && document.documentElement.scrollWidth <= innerWidth })()"), 'nada se sale a lo ancho')
        pg.keyboard.press('Escape'); pg.wait_for_selector('#m-retrato', state='hidden'); ok(BOTON in pg.evaluate("document.activeElement.textContent"), 'Escape cierra y el foco regresa al botón')
        pg.close()
    pg = b.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.goto(base + '#colonia-27'); pg.wait_for_selector('#filtro', timeout=90000)
    ok(pg.get_by_role('button', name=BOTON).count() == 0, 'con 62 árboles no se ofrece el retrato'); pg.close()
    pg = b.new_page(); pg.route('**/qrcode-generator*', lambda r: r.abort()); pg.goto(base + '#colonia-1627'); bt = pg.get_by_role('button', name=BOTON); bt.wait_for(timeout=90000); bt.click()
    with pg.expect_download(timeout=60000): pg.click('#mc-retrato .btn.grande')
    pg.wait_for_timeout(300); ok('sin el código' in pg.inner_text('#mc-retrato'), 'sin la librería del código, se descarga y lo dice')
    b.close()
srv.shutdown(); ok(not errs, f'sin errores de página ({errs[:2]})'); fin()
