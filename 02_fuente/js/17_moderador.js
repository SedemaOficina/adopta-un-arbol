/* solo-prueba: revisor automático de «Lo que le han escrito» (v37), para ensayarlo en el navegador; en producción lo corre el servidor.
   Es 04_sia/servicio/moderar.mjs con las mismas reglas; solo cambia cómo busca nombres, porque los iPhone anteriores a iOS 16.4 no aceptan
   expresiones que miran atrás. 03_pruebas/palabra.py comprueba que los dos contesten igual: si cambia uno, se cambia el otro. */
let LISTAS_MOD = null;
const cargarListas = () => LISTAS_MOD || (LISTAS_MOD = Promise.race([fetch(conHuella("datos/palabras/palabras.json")).then(r => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }),
  new Promise((_, mal) => setTimeout(() => mal(new Error("Tardó demasiado")), 15000))]).then(moderadorCon).catch(e => { LISTAS_MOD = null; throw e; }));
function moderadorCon(L){
  const BLOQ = new Set(L.bloqueadas), ESPERA = new Set(L.espera), CONOCIDAS = new Set(L.conocidas), TEMA = new Set(L.tema), LARGAS = L.bloqueadas.filter(w => w.length >= 5);
  const sinAcentos = t => t.normalize("NFD").replace(/([nN])\u0303/g, "$1\u0001").replace(/\p{M}/gu, "").replace(/n\u0001/g, "ñ").replace(/N\u0001/g, "Ñ");
  const DISFRAZ = {"0":"o","1":"i","3":"e","4":"a","5":"s","7":"t","@":"a","$":"s","!":"i","|":"i"};
  const sinRepetir = w => w.replace(/(.)\1+/gu, "$1");
  const EMOJI = /[🌳🌲🌴🌱🌿🍃🍂🍁🌸🌺🌼🌻🌷💚💛🧡💜💙🤎❤♥🥰😊🙂☀🌞🌧💧🐦🦋🐝🐿✨🙏🤗🎉]\uFE0F?/gu;
  const NUMEROS = "cero uno dos tres cuatro cinco seis siete ocho nueve".split(" ");
  function moderar(original){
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
      for (const m of sinAc.matchAll(/[A-ZÑ][a-zñ]+/gu)) if (((antes) => /[\p{L},;:]\s*["«(]?$/u.test(antes) && !/\p{L}$/u.test(antes))(sinAc.slice(0, m.index)) && !["Mexico","Ciudad","Dios","Tierra","Navidad"].includes(m[0])) return {decision:"esperar", motivo:"nombre"};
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
  return moderar;
}
if (C.SIMULAR_GUARDIANES && C.MENSAJES_AL_ARBOL){
  prepararRevision = () => { cargarListas().catch(() => {}); };
  /* «esperar» y «publicar» se contestan igual; lo que no lleva letras (solo emojis) espera */
  revisarMensaje = async t => { const r = (await cargarListas())(t); return r.decision !== "rechazar" ? "recibido" : r.motivo === "contacto" ? "contacto" : "groseria"; };
}
/* /solo-prueba */
