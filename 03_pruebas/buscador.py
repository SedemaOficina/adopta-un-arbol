"""El buscador perdona una letra equivocada (v33), y lo bien escrito da lo mismo que antes.
1. Errores reales de escritura encuentran su calle, colonia o alcaldía entre las primeras cinco opciones, con el aviso «Quizá buscas».
2. Lo bien escrito no cambia ni lleva aviso; números y disparates no se adivinan.
3. 400 nombres de calle al azar con un error al azar: se encuentra la calle; y cuánto tarda cada búsqueda.
4. La caja de calle de una colonia también lo perdona; una calle bien escrita de otra colonia no se cambia por una parecida.
Uso: python buscador.py [--sitio <carpeta>]"""
import random, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from pantallas import FLAGS, LISTO, SITIO, servidor, revisiones
ok, fin = revisiones(); arg = sys.argv[1:]
base, srv = servidor(Path(arg[arg.index('--sitio') + 1]).resolve() if '--sitio' in arg else SITIO)
ERRORES = [('Oracio', 'Horacio'), ('Insurjentes', 'Insurgentes'), ('Loma Alta Batala', 'Batalla'), ('Cale Horacio', 'Horacio'), ('Horcaio', 'Horacio'),
           ('Masarik', 'Masaryk'), ('Narbarte', 'Narvarte'), ('Polamco', 'Polanco'), ('Cuahtemoc', 'Cuauhtémoc'), ('Coyocan', 'Coyoacán'), ('Istapalapa', 'Iztapalapa'),
           ('Horacio Polamco', 'Horacio'), ('Tlalpam', 'Tlalpan'), ('Xochimlco', 'Xochimilco'), ('Division del Nrote', 'Norte'), ('Chapultepek', 'Chapultepec')]
BIEN = ['Avenida Horacio', 'Narvarte', 'Eje 8 Sur', 'Coyoacán', 'Horacio Polanco', 'Loma Alta Batalla', '03020', 'insur']
NADA = ['zzzzqqq', 'xkcdwvut', '99999']
with sync_playwright() as p:
    b = p.chromium.launch(args=FLAGS); pg = b.new_page(viewport={'width': 1440, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto(base); pg.wait_for_function(LISTO, timeout=90000); pg.wait_for_function("window.__BUSCAR && window.__BUSCAR('horacio')", timeout=60000)
    def busca(q):
        pg.fill('#omni', q); pg.wait_for_timeout(60)
        return pg.locator('#omni-list li[id^="op-"]').all_inner_texts(), 'Quizá buscas' in pg.inner_text('#omni-list')
    print('1. Con una letra equivocada')
    for q, n in ERRORES:
        r, av = busca(q); ok(av and any(n in x for x in r[:5]), f'«{q}» → {[x.replace(chr(10), " ")[:45] for x in r[:3]]}{"" if av else " (sin aviso)"}')
    print('2. Lo bien escrito y lo que no existe')
    for q in BIEN: r, av = busca(q); ok(r and not av, f'«{q}» da resultados sin aviso: {r[0][:50]!r}' if r else f'«{q}» sin resultados')
    for q in NADA: r, av = busca(q); ok(not r and not av, f'«{q}» no se adivina ({len(r)})')
    print('3. 400 calles al azar con un error')
    nom = pg.evaluate("['a','e','i','o','u'].flatMap(x => window.__BUSCAR(x)).map(x => x[0])"); random.seed(33); nom = sorted(set(nom)); L = 'abcdefghijklmnopqrstuvwxyz'; casos = []
    while len(casos) < 400:
        n = random.choice(nom); w = n.split(); k = [i for i, x in enumerate(w) if len(x) >= 5 and x.isalpha() and x.isascii()]
        if not k: continue
        i = random.choice(k); x = w[i].lower(); j = random.randrange(len(x)); t = random.choice('qpct'); l = random.choice(L)
        x2 = x[:j] + x[j+1:] if t == 'q' else x[:j] + l + x[j:] if t == 'p' else x[:j] + l + x[j+1:] if t == 'c' else x[:j] + x[j+1:j+2] + x[j:j+1] + x[j+2:]
        if x2 != x: casos.append([' '.join(w[:i] + [x2] + w[i+1:]), n])
    r = pg.evaluate("cs => cs.map(([q, n]) => { const t = performance.now(), e = window.__BUSCAR(q), c = e.length ? null : window.__BUSCAR(q, true); return [e.length, c ? c.findIndex(x => x[0] === n) : -2, performance.now() - t]; })", casos)
    err = [(c, x) for c, x in zip(casos, r) if x[1] != -2]; halla = [x for _, x in err if x[1] >= 0]; ms = sorted(x[2] for x in r)
    print(f'     {len(casos) - len(err)} de 400 con el error coinciden tal cual con otra calle (se muestran como siempre)')
    ok(len(halla) >= .97 * len(err), f'{len(halla)} de {len(err)} encuentran su calle; {sum(x[1] < 5 for x in halla)} entre las 5 primeras. No: {[c for c, x in err if x[1] < 0][:6]}')
    print(f'     tiempo por búsqueda: mediana {ms[200]:.0f} ms, la más lenta {ms[-1]:.0f} ms')
    ok(sum(x[1] < 5 for x in halla) >= .95 * len(halla) and ms[200] < 100, 'casi siempre entre las 5 primeras y en menos de 100 ms')
    r, _ = busca('Oracio'); ok('en Polanco' in r[0], f'«Oracio»: primero la calle que se llama solo Horacio ({r[0]!r})'.replace(chr(10), ' '))
    cdp = pg.context.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    t = pg.evaluate("['Oracio','Insurjentes','Division del Nrote','Chapultepek'].map(q => { const o = document.getElementById('omni'), t = performance.now(); o.value = q; o.dispatchEvent(new Event('input')); return Math.round(performance.now() - t); })")
    cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1}); ok(max(t) < 500, f'con un procesador 4 veces más lento, la búsqueda completa tarda {t} ms')
    print('4. La caja de calle de la colonia')
    pg.evaluate("location.hash = '#colonia-1693'"); pg.wait_for_selector('#filtro', timeout=60000)
    pg.fill('#filtro', 'Oracio'); pg.wait_for_timeout(300); t = pg.inner_text('#tp'); ok('Horacio' in t and 'Quizá buscas' in t, f'Polanco, «Oracio»: {t[:90]!r}')
    pg.fill('#filtro', 'Horacio'); pg.wait_for_timeout(300); ok('Quizá' not in pg.inner_text('#tp') and 'Horacio' in pg.inner_text('#tp'), 'Polanco, «Horacio»: sin aviso')
    pg.fill('#filtro', 'Eugenia'); pg.wait_for_timeout(300); t = pg.inner_text('#tp'); ok('Quizá' not in t and 'Eugenia' in t, f'Polanco, «Eugenia» (de otra colonia): {t[:90]!r}')
    pg.fill('#filtro', 'Eujenia'); pg.wait_for_timeout(300); t = pg.inner_text('#tp'); ok('No encontramos «Eujenia». Quizá' in t and 'Eugenia' in t, f'Polanco, «Eujenia»: {t[:90]!r}')
    b.close()
srv.shutdown(); ok(not errs, f'sin errores de página ({errs[:2]})'); fin()
