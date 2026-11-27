// Arma 10_sitio/vendor/deck.gl-9.4.0-medida.min.js con esbuild (v32h; D4-02). Uso: npm run armar (después de npm ci). Ver LEEME.md.
import * as esbuild from 'esbuild';
import {createHash} from 'node:crypto';
import {readFileSync, statSync} from 'node:fs';
import {gzipSync} from 'node:zlib';

const SALIDA = '../../10_sitio/vendor/deck.gl-9.4.0-medida.min.js';
await esbuild.build({
  entryPoints: ['entrada.js'],
  bundle: true, minify: true, format: 'iife',
  // Navegadores que ya pide el sitio: Safari 16.4 (DecompressionStream) y los Chrome, Edge y Firefox de los últimos años
  target: ['es2020', 'safari16.4', 'chrome109', 'firefox115', 'edge109'],
  conditions: ['visgl:webgl-only'],   // la versión solo WebGL 2 de deck.gl: el sitio no usa WebGPU
  define: {'process.env.NODE_ENV': '"production"'},
  legalComments: 'eof',   // las licencias (MIT) quedan al final del archivo
  outfile: SALIDA, logLevel: 'warning'
});
const b = readFileSync(SALIDA);
console.log(`${SALIDA}: ${statSync(SALIDA).size.toLocaleString('es-MX')} bytes, ${Math.round(gzipSync(b, {level: 6}).length / 1024)} KB comprimido (gzip), ` +
  `sha384-${createHash('sha384').update(b).digest('base64')}`);
