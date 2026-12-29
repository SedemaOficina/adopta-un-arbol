"""Revisiones rápidas, sin navegador y sin instalar nada (solo Python; v32r, decisión 13 de Liber del 29 dic 2026, A1-01).
GitHub las corre antes de publicar (.github/workflows/publicar.yml): si una falla, no se publica.
1. Ningún texto de textos.js usa palabras retiradas (los criterios de cuidado del 29 dic y «avisa», porque no hay canal para avisar).
2. El código no usa expresiones que miran atrás, (?<= y (?<!: los iPhone anteriores a iOS 16.4 rechazan el archivo completo y no sale ni el
   aviso de que su navegador no puede abrir la página.
3. Totales: 1,639,606 árboles, 2,019 colonias en el sitio y 16 alcaldías.
4. 10_sitio/ es igual, archivo por archivo, a lo que arma armar.py.
Uso: python rapidas.py"""
import base64, gzip, json, subprocess, sys, tempfile
from pathlib import Path
from pantallas import RAIZ, SITIO, revisiones

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, str(RAIZ / '02_fuente'))
from rutas import JS_DIR, TEXTOS_JS, leer_textos
ok, fin = revisiones()
datos = lambda f: gzip.decompress(base64.b64decode((SITIO / 'datos' / f).read_text(encoding='ascii').strip()))

print('1. Palabras retiradas de los textos', flush=True)
# «Aviso de privacidad» y «Cerrar aviso» son correctos: por eso se busca «avisa» y no «avis»
RETIRADAS = ['cascajo', 'hierba', 'afloja', 'forma de dona', 'estaciones', 'avisa', 'y aviso si', 'a quién avisar', 'a quién llamar']
T = leer_textos()
mal = [f'{k} («{p}»)' for k, v in T.items() for p in RETIRADAS if p in v.lower()]
ok(not mal, f'{len(T)} textos sin palabras retiradas: ' + (', '.join(mal) or 'ninguna'))

print('2. Código que los iPhone sin actualizar rechazan', flush=True)
codigo = [*JS_DIR.glob('*'), TEXTOS_JS, *SITIO.glob('*.js'), *(SITIO / 'vendor').rglob('*.js')]
mal = [f.relative_to(RAIZ).as_posix() for f in codigo if any(x in f.read_text(encoding='utf-8') for x in ('(?<=', '(?<!'))]
ok(len(codigo) > 15 and not mal, f'{len(codigo)} archivos de código sin (?<= ni (?<!: ' + (', '.join(mal) or 'ninguno las usa'))

print('3. Totales', flush=True)
def primero(b):   # el primer número de cada archivo de árboles es cuántos trae
    r = sh = 0
    for x in b:
        r |= (x & 0x7f) << sh; sh += 7
        if not x & 0x80: return r // 2
P = json.loads(datos('colonias.txt')); archivos = sorted((SITIO / 'datos').glob('arboles_*.txt'))
hay = (sum(primero(datos(f.name)) for f in archivos), sum(x['arb'] for x in P['inv']['alc'].values()), sum(c is not None for c in P['colonias']), len(P['alc']), len(archivos))
ok(hay == (1_639_606, 1_639_606, 2_019, 16, 16), f'{hay[0]:,} árboles en sus archivos y {hay[1]:,} en el panel, {hay[2]:,} colonias, {hay[3]} alcaldías y {hay[4]} archivos de alcaldía')

print('4. 10_sitio/ es lo que arma armar.py', flush=True)
crlf = [f.relative_to(SITIO).as_posix() for f in SITIO.rglob('*') if f.suffix in ('.html', '.css', '.js') and b'\r\n' in f.read_bytes()]
ok(not crlf, 'sin fines de línea de Windows, que cambian la huella de cada archivo (A3-01): ' + (', '.join(crlf) or 'ninguno'))
with tempfile.TemporaryDirectory() as tmp:
    r = subprocess.run([sys.executable, '-X', 'utf8', str(RAIZ / '02_fuente' / 'armar.py'), '--destino', tmp], capture_output=True, text=True, encoding='utf-8', errors='replace')
    ok(r.returncode == 0, 'armar.py termina bien' + ('' if r.returncode == 0 else ': ' + (r.stdout + r.stderr)[-600:]))
    if r.returncode == 0:
        lista = lambda base: {f.relative_to(base).as_posix() for f in base.rglob('*') if f.is_file()}
        nuevo, hoy = lista(Path(tmp)), lista(SITIO) - {'abrir-sitio-local.bat', 'servidor-local.ps1'}   # los de la computadora de trabajo no se publican
        dif = sorted((nuevo ^ hoy) | {f for f in nuevo & hoy if (Path(tmp) / f).read_bytes() != (SITIO / f).read_bytes()})
        ok(not dif, f'{len(nuevo)} archivos iguales: ' + ((', '.join(dif[:6]) + '. Corre python 02_fuente/armar.py y guarda 10_sitio/') if dif else 'todos'))
fin()
