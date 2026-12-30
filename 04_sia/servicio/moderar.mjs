/* Moderador automático de «Lo que le han escrito» · Guardianes de árboles. BORRADOR (30-12-2026).
   Sin inteligencia artificial y sin enviar nada fuera: reglas y listas. Corre en el servidor; el navegador nunca decide.
   moderar(texto) → {decision, motivo}
     "publicar": todas sus palabras son conocidas, habla del árbol y nada levanta una duda.
     "rechazar": grosería, teléfono, correo o liga. No se guarda; la persona puede corregirlo.
     "esperar":  cualquier duda (nombre, palabra desconocida, tema delicado). No se muestra; se borra a los 30 días si nadie lo aprueba. */
import {readFileSync} from "node:fs";
const L = JSON.parse(readFileSync(new URL("./palabras.json", import.meta.url), "utf8"));
const BLOQ = new Set(L.bloqueadas), ESPERA = new Set(L.espera), CONOCIDAS = new Set(L.conocidas), TEMA = new Set(L.tema);
const LARGAS = L.bloqueadas.filter(w => w.length >= 5);   // también se buscan escritas con espacios o puntos en medio
const sinAcentos = t => t.normalize("NFD").replace(/([nN])\u0303/g, "$1\u0001").replace(/\p{M}/gu, "").replace(/n\u0001/g, "ñ").replace(/N\u0001/g, "Ñ");
const DISFRAZ = {"0":"o","1":"i","3":"e","4":"a","5":"s","7":"t","@":"a","$":"s","!":"i","|":"i"};
const sinRepetir = w => w.replace(/(.)\1+/gu, "$1");
const EMOJI = /[🌳🌲🌴🌱🌿🍃🍂🍁🌸🌺🌼🌻🌷💚💛🧡💜💙🤎❤♥🥰😊🙂☀🌞🌧💧🐦🦋🐝🐿✨🙏🤗🎉]\uFE0F?/gu;
const NUMEROS = "cero uno dos tres cuatro cinco seis siete ocho nueve".split(" ");
export function moderar(original){
  const texto = String(original ?? "").normalize("NFKC").replace(/\p{Cf}/gu, "").replace(/\s+/g, " ").trim();
  const sinAnios = texto.replace(/\b(19|20)\d\d\b/g, "");   // «de 1998 a 2026» no es un teléfono; con números, de todos modos espera
  if ((sinAnios.match(/\d/g) || []).length >= 7) return {decision:"rechazar", motivo:"contacto"};
  if (!texto) return {decision:"rechazar", motivo:"vacio"};
  if (!/\p{L}/u.test(texto)) return {decision:"esperar", motivo:"sin letras"};   // solo emojis o signos
  if ([...texto].length > 120) return {decision:"rechazar", motivo:"largo"};
  const bajo = sinAcentos(texto).toLowerCase();
  if (/https?:|www\.|\b[a-z0-9-]+\s?(\.|punto)\s?(com|mx|org|net|gob)\b|[a-z0-9-]\.(me|io|ly)\/|@\s?[a-z0-9_.]{2,}|\barroba\b/.test(bajo) && !groseria(bajo)) return {decision:"rechazar", motivo:"contacto"};
  if (groseria(bajo)) return {decision:"rechazar", motivo:"groseria"};
  // Desde aquí, ante cualquier duda, espera
  if (/\d/.test(bajo)) return {decision:"esperar", motivo:"numero"};
  const palabras = bajo.match(/[a-zñ]+/g);
  if (palabras.filter(w => NUMEROS.includes(w)).length >= 4) return {decision:"esperar", motivo:"numero"};
  if (/[^a-zñ\s.,;:¡!¿?«»"'()…-]/u.test(bajo.replace(EMOJI, ""))) return {decision:"esperar", motivo:"signos"};
  const sinAc = sinAcentos(texto);
  if (sinAc !== sinAc.toUpperCase())   // una mayúscula a media frase suele ser un nombre
    for (const m of sinAc.matchAll(/(?<=[\p{L},;:]\s*["«(]?)(?<![\p{L}])[A-ZÑ][a-zñ]+/gu)) if (!["Mexico","Ciudad","Dios","Tierra","Navidad"].includes(m[0])) return {decision:"esperar", motivo:"nombre"};
  for (const w of palabras){
    if (ESPERA.has(w)) return {decision:"esperar", motivo:"tema"};
    if (!CONOCIDAS.has(w) && !CONOCIDAS.has(sinRepetir(w))) return {decision:"esperar", motivo:"desconocida"};
    if (w.length === 1 && !"aeouy".includes(w)) return {decision:"esperar", motivo:"desconocida"};
  }
  const corrido = " " + palabras.join(" ") + " ";
  if (L.frases.some(f => corrido.includes(" " + f + " "))) return {decision:"esperar", motivo:"frase"};
  if (!palabras.some(w => TEMA.has(w) || TEMA.has(sinRepetir(w)))) return {decision:"esperar", motivo:"no habla del árbol"};
  return {decision:"publicar", motivo:""};
}
function groseria(bajo){
  const claro = bajo.replace(/[013457@$!|]/g, (c, i) => c === "!" && !/[a-zñ]/.test(bajo[i + 1] || "") ? " " : DISFRAZ[c]);
  for (const t of [bajo, claro]) for (const w of t.match(/[a-zñ]+/g) || []) if (BLOQ.has(w) || BLOQ.has(sinRepetir(w))) return true;
  const sueltas = claro.replace(/[^a-zñ\s]/g, "").match(/(?:\b[a-zñ]\s+){3,}[a-zñ]\b/g) || [];                 // p u t o
  if (sueltas.some(s => { const j = s.replace(/\s/g, ""); return [...BLOQ].some(b => b.length >= 4 && j.includes(b)); })) return true;
  return (claro.match(/[^\s]+/g) || []).some(p => /[a-zñ][^a-zñ]+[a-zñ]/.test(p) && (j => BLOQ.has(j) || LARGAS.some(b => j.includes(b)))(p.replace(/[^a-zñ]/g, "")));   // pen.de.jo
}
