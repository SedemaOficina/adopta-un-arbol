"""Velocidad con red y teléfono lentos (auditoría del 20 oct 2026, D4-01; presupuesto de Liber del 20 oct): con 4G lenta (1.44 Mbit/s de bajada,
675 kbit/s de subida, 562.5 ms de latencia, los perfiles de Chrome), procesador 4 veces más lento, celular de 390 × 844, sin caché y con el
sitio comprimido (como GitHub Pages):
1. La liga de un árbol (la que llega por WhatsApp o el QR) muestra su ficha en 15 s o menos, y mientras tanto la página dice que el árbol viene.
2. (Solo informa, hasta resolver D4-02) Cuánto tarda el panel en responder; el presupuesto es de 6 s. En v32c tarda de 9 a 13 s: la página
   no empieza hasta que llega deck.gl (563 KB) y luego tiene unos 5 s de trabajo del procesador.
Se mide un árbol de Iztapalapa (el archivo de alcaldía más pesado) y uno de Miguel Hidalgo. Los tiempos dependen del equipo: sirven para
comparar versiones en la misma computadora (v32b: ficha a 33-43 s; v32c: 14 s). No va en probar.py: tarda unos 3 minutos y con la
computadora ocupada se alarga; correrlo antes de cada versión que toque la carga.
Uso: python velocidad.py [--vueltas N]   (por omisión, 2 vueltas; se reporta la peor)"""
import sys, time
from playwright.sync_api import sync_playwright
from pantallas import FLAGS, servidor, revisiones

PANEL_MAX, FICHA_MAX = 6.0, 15.0
VUELTAS = int(sys.argv[sys.argv.index('--vueltas') + 1]) if '--vueltas' in sys.argv else 2
RED = {'offline': False, 'latency': 562.5, 'downloadThroughput': 1.44e6 / 8, 'uploadThroughput': 675e3 / 8}
ok, fin = revisiones()
base, srv = servidor(comprimir=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS)
    def medir(h):
        ctx = b.new_context(locale='es-MX', viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); pg = ctx.new_page()
        cdp = ctx.new_cdp_session(pg); cdp.send('Network.enable'); cdp.send('Network.setCacheDisabled', {'cacheDisabled': True})
        cdp.send('Network.emulateNetworkConditions', RED); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        t0 = time.time(); pg.goto(base + h, timeout=300000)
        pg.wait_for_function("document.getElementById('loader') && document.getElementById('loader').hidden", timeout=300000, polling=100); panel = time.time() - t0
        r = {'panel': panel}
        if h:
            espera = pg.evaluate("(() => { const a = document.getElementById('aviso'); return !!a && !a.hidden && /árbol/i.test(a.textContent) || !document.getElementById('card').hidden; })()")
            pg.wait_for_selector('#card:not([hidden])', timeout=300000); r.update(ficha=time.time() - t0, espera=espera)
        ctx.close(); return r
    casos = [('inicio', ''), ('liga de un árbol de Iztapalapa', '#arbol-IZP-096-1001'), ('liga de un árbol de Miguel Hidalgo', '#arbol-MIH-029-1491')]
    for nombre, h in casos:
        rs = [medir(h) for _ in range(VUELTAS)]
        panel = max(r['panel'] for r in rs)
        print(f'{nombre}: panel ' + ', '.join(f"{r['panel']:.1f}" for r in rs) + ' s' + (' · ficha ' + ', '.join(f"{r['ficha']:.1f}" for r in rs) + ' s' if h else ''), flush=True)
        print(f'  INFO  {nombre}: el panel responde en {panel:.1f} s (presupuesto {PANEL_MAX:.0f} s, pendiente D4-02)', flush=True)
        if h:
            ficha = max(r['ficha'] for r in rs)
            ok(ficha <= FICHA_MAX, f'{nombre}: la ficha sale en {ficha:.1f} s (máximo {FICHA_MAX:.0f} s)')
            ok(all(r['espera'] for r in rs), f'{nombre}: al terminar de cargar la página, ya dice que el árbol viene (o ya se ve)')
    b.close()
srv.shutdown()
fin()
