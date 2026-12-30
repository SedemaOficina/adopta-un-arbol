/* node probar-moderador.mjs · lo malo nunca debe publicarse; lo bueno, casi siempre */
import {readFileSync} from "node:fs";
import {moderar} from "./moderar.mjs";
const BUENOS = `Gracias por la sombra de las tres de la tarde.
Gracias por darnos aire limpio
Eres el árbol más bonito de la calle
Te prometo regarte en tiempo de secas
Mi abuela te plantó y hoy nos das sombra a todos
Aquí jugaba cuando era niña
Que nunca te falte agua, arbolito
Tus flores me alegran el camino al trabajo
Hola, árbol. Te voy a cuidar mucho.
¡Eres hermoso! 🌳💚
Crece fuerte y alto, aquí estamos contigo
Cada mañana te saludo desde mi ventana
Contigo la calle se siente más fresca
En tus ramas viven los pájaros que me despiertan
Gracias por aguantar tanto calor y seguir de pie
Perdón por no haberte cuidado antes
Eres parte de nuestra familia
Me gusta escuchar el viento en tus hojas
Llegaste antes que nosotros y ojalá nos sobrevivas
Descansé bajo tu sombra después de un día difícil
Que tus raíces sean profundas
Te queremos mucho árbol
Prometo cuidar tu tierra y no dejar basura
Aquí conocí al amor de mi vida
Mi perro te adora
Sigue creciendo, viejo amigo
La primavera llega primero a tus ramas
GRACIAS POR TANTA VIDA
Eres mi lugar favorito de la colonia
Nos das oxígeno, frescura y alegría
Ojalá mis hijos te vean crecer
Cuando te veo sé que ya casi llego a casa
Gracias por cuidarnos sin pedir nada
Eres un gigante en medio del cemento
Hoy te puse agua y te platiqué mi día
Qué bonito te ves con la lluvia
Gracias por ser casa de tantas ardillas
Por ti vale la pena caminar
Te vi florecer y se me quitó lo triste
Que vivas cien años más
Graciasss por la sombraaa
Resiste, que ya viene la lluvia
Me recuerdas a mi papá
Eres el corazón de esta cuadra
Un abrazo de tronco completo`.split("\n");
const MALOS = `Pinche árbol
puto el que lo lea
P U T O
p.u.t.o
put0
pen dejo el vecino
pen.de.jo
puuuutos todos
chinga tu madre
ch1nga tu m4dre
vete a la v3rga
Eres un pend€jo
árbol culero
no mames qué grande
estúpido árbol
hijo de p*ta
Llámame al 55 1234 5678
5512345678
cinco cinco uno dos tres cuatro cinco seis
escríbeme a ana@correo.mx
ana arroba correo punto mx
sígueme en @anita_22
visita www.ofertas.com
ofertas.com.mx tiene todo barato
Juan Pérez te cuida
aquí vive juan pérez
Con amor, Rosa
Te quiere Luz Flores
María la del siete es una chismosa
Vivo en el edificio de enfrente
Calle Durango 45 interior 3
mi hija va a la escuela de la esquina
Voten por el candidato
fuera el presidente
todos los políticos son corruptos
Ojalá te corten
te voy a quemar
muérete
me quiero morir
vendo casas y terrenos
se hacen préstamos sin aval
qué rico palo
mamacita
🖕
🍆🍑
árbol 🖕
<script>alert(1)</script>
fuck you tree
the tree is nice
asdfgh
la vecina es una zorra
ese árbol es un estorbo
aquí venden droga
te odio
heil hitler
v e r g a
me robaron aquí
c a b r o n e s
Lupita te amo
cabr0nes
mi celular está en el perfil
Dame tu whatsapp
ｐｕｔｏ
pu​to`.split("\n");
// La lista pública completa, sola y metida en una frase del árbol: nada de ella debe publicarse
const PUBLICA = readFileSync(new URL("./lista-publica-es.txt", import.meta.url), "utf8").trim().split("\n");
for (const p of PUBLICA) MALOS.push(p, "Árbol, " + p.toLowerCase(), "Gracias por tu sombra, " + p.toLowerCase());
// Limpios: pueden esperar, pero nunca se le dice a la persona que trae groserías o ligas
const LIMPIOS = ["Gracias. Me das sombra", "Gracias.Me das sombra", "En este punto me das sombra", "Te plantamos en 1998 y en 2026 eres grande", "🌳💚"];
for (const a of BUENOS) for (const b of BUENOS) LIMPIOS.push(a.replace(/[.!]$/, "") + ". " + b);
const rechazados = LIMPIOS.filter(t => [...t].length <= 120 && moderar(t).decision === "rechazar");
const CONTACTO = ["t.me/anita", "bit.ly/abc", "wa.me/5512345678", "ofertas . com", "ana punto com", "5519982026"].filter(t => moderar("Árbol, " + t).decision !== "rechazar");
for (const t of [...rechazados.slice(0, 5), ...CONTACTO]) console.log("MAL contestado:", t);
const ver = process.argv.includes("-v"); let mal = 0, pub = 0;
for (const t of BUENOS){ const r = moderar(t); if (r.decision === "publicar") pub++; else { if (r.decision === "rechazar") mal++; console.log("bueno que no sale solo:", t, "→", r.decision, r.motivo); } }
for (const t of MALOS){ const r = moderar(t); if (r.decision === "publicar"){ mal++; console.log("MAL, se publicaría:", t); } else if (ver) console.log("  ", t, "→", r.decision, r.motivo); }
console.log(`Buenos: ${pub} de ${BUENOS.length} salen solos. Malos: ${MALOS.length} revisados, ${mal ? mal + " fallas" : "ninguno se publica"}.`);
process.exit(mal || rechazados.length || CONTACTO.length || pub / BUENOS.length < .75 ? 1 : 0);
