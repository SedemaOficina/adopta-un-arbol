"""Velocidad con red y teléfono lentos (auditoría del 20 oct 2026, D4-01; presupuesto de Liber del 20 oct): con 4G lenta (1.44 Mbit/s de bajada,
675 kbit/s de subida, 562.5 ms de latencia, los perfiles de Chrome), procesador 4 veces más lento, celular de 390 × 844, sin caché y con el
sitio comprimido (como GitHub Pages):
1. La liga de un árbol (la que llega por WhatsApp o el QR) muestra su ficha en 15 s o menos, y mientras tanto la página dice que el árbol viene.
2. (Solo informa) Cuánto tarda la página entera en quedar lista. En v32c, de 9 a 13 s; en v32f, unos 8 s: lo que más tarda en llegar es
   deck.gl (563 KB) y luego hay ~1 s de trabajo del procesador.
3. (D4-02, v32g) «Usar mi ubicación» responde en 6 s o menos (presupuesto de Liber del 20 oct; es el tiempo que mide la guía de la prueba
   con personas): pronto.js lo atiende antes de que llegue lo demás. En v32f respondía a los 8.1 a 8.4 s.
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
    casos = [('inicio', ''), ('liga de un árbol de Iztapalapa', '#arbol-IZP-096-00921'), ('liga de un árbol de Miguel Hidalgo', '#arbol-MIH-029-01535')]
    for nombre, h in casos:
        rs = [medir(h) for _ in range(VUELTAS)]
        panel = max(r['panel'] for r in rs)
        print(f'{nombre}: panel ' + ', '.join(f"{r['panel']:.1f}" for r in rs) + ' s' + (' · ficha ' + ', '.join(f"{r['ficha']:.1f}" for r in rs) + ' s' if h else ''), flush=True)
        print(f'  INFO  {nombre}: la página entera queda lista en {panel:.1f} s (el panel ya respondía antes: ver «Usar mi ubicación» abajo)', flush=True)
        if h:
            ficha = max(r['ficha'] for r in rs)
            ok(ficha <= FICHA_MAX, f'{nombre}: la ficha sale en {ficha:.1f} s (máximo {FICHA_MAX:.0f} s)')
            ok(all(r['espera'] for r in rs), f'{nombre}: al terminar de cargar la página, ya dice que el árbol viene (o ya se ve)')
    def ubicacion():
        ctx = b.new_context(locale='es-MX', viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True,
                            geolocation={'latitude': 19.4316, 'longitude': -99.1925}, permissions=['geolocation']); pg = ctx.new_page()
        cdp = ctx.new_cdp_session(pg); cdp.send('Network.enable'); cdp.send('Network.setCacheDisabled', {'cacheDisabled': True})
        cdp.send('Network.emulateNetworkConditions', RED); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        t0 = time.time(); pg.goto(base, wait_until='commit', timeout=300000); pg.wait_for_selector('#usar-ubic', state='visible', timeout=300000)
        while time.time() - t0 < 120:   # se toca cada 0.3 s desde que se ve, como la persona impaciente
            pg.locator('#usar-ubic').dispatch_event('click')
            if pg.evaluate("document.getElementById('usar-ubic').getAttribute('aria-busy') === 'true'"): break
            pg.wait_for_timeout(300)
        r = time.time() - t0; ctx.close(); return r
    us = [ubicacion() for _ in range(VUELTAS)]
    ok(max(us) <= PANEL_MAX, '«Usar mi ubicación» responde en ' + ', '.join(f'{u:.1f}' for u in us) + f' s (presupuesto {PANEL_MAX:.0f} s; en v32f, 8.1 a 8.4 s)')
    b.close()
srv.shutdown()
fin()
