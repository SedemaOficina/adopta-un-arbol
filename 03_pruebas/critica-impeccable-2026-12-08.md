# Crítica de diseño de Guardianes de árboles · 8 de diciembre de 2026

Método: dos revisiones independientes (A: diseño, pantalla por pantalla; B: detector automático de Impeccable y mediciones en el navegador), juntadas aquí. Versión revisada: **v32i**, la de `10_sitio/` (modo `?sesion` y modo de prueba). Tamaños: computadora 1440 × 900; celular 390 × 844 y 360 × 800; celular acostado 844 × 390.

Reglas que se respetaron: solo se revisó (no se cambió ningún archivo salvo este); no se proponen cambios a colores, letras, logo ni lenguaje; no se reescriben textos (cuando uno se entiende mal, se dice y la decisión es de Liber). Se dejó fuera todo lo que ya está en `05_documentacion/AUDITORIA-2026-10-20.md` y en la Lista única de `pendientes.md`. De lo que la auditoría da por corregido se revisaron B1-01, C1-06 y A6-03: siguen bien, aunque el arreglo de A6-03 parece haber causado el punto 1 de esta lista.

Notas de la corrida: el cargador de contexto de Impeccable se quedó colgado y no hay `PRODUCT.md` ni `DESIGN.md`; el contexto de producto y diseño salió de `CLAUDE.md`. No se guardó la copia en `.impeccable/critique/` para no escribir en el proyecto. Las capturas que respaldan cada punto están en una carpeta temporal que se puede borrar sola: `C:\Users\jorge\AppData\Local\Temp\claude\s\240100200935\scratchpad\critA\` (diseño) y `...\scratchpad\critB\` (mediciones).

---

## Resumen

El sitio tiene identidad propia: no parece plantilla. La ficha verde bosque y la jacarandá, el guinda reservado para la acción, el ABC del cuidado amarrado a los compromisos y las cuadras «Entre X y Y» son decisiones pensadas para este proyecto. El formulario y sus errores están muy bien resueltos.

Donde más se pierde es **en el mapa del celular** (cuando la persona elige su calle, el mapa no se la enseña) y **en reconocer un árbol en particular**: las filas de la cuadra se ven iguales, el árbol propio no se distingue después de cuidarlo y el reconocimiento no muestra el árbol. La oportunidad más grande: que en cada paso la persona vea *su* calle y *su* árbol.

**Calificación (10 heurísticas de Nielsen, 0 a 4): 27 de 40, «aceptable, cerca de bueno».**

| # | Heurística | Puntos | Lo principal |
|---|---|---|---|
| 1 | Que se vea qué está pasando | 3 | Avisos de carga claros; el árbol propio no se distingue después de cuidarlo (punto 6) |
| 2 | Lenguaje del mundo real | 3 | Español claro; «A 20 m de…» repetido no ayuda a ubicar (punto 4) |
| 3 | Control y salida | 3 | X, Escape y «atrás» funcionan; la liga compartida abre sin contexto (punto 7) |
| 4 | Consistencia | 2 | Dos buscadores a la vez (punto 9); el borde punteado significa dos cosas (punto 2); cifras que no cuadran (punto 13) |
| 5 | Prevención de errores | 3 | Formulario bien protegido |
| 6 | Reconocer en lugar de recordar | 2 | Filas de árboles iguales, alcaldías sin nombre en el celular, árbol propio sin marca |
| 7 | Flexibilidad | 2 | Ubicación, buscador y ligas; sin atajos (para este público está bien) |
| 8 | Estética y lo mínimo | 3 | En la ficha, la foto y el aviso de Google van antes del estado y del botón (punto 2) |
| 9 | Recuperarse de errores | 3 | Resumen de errores ejemplar; la colonia sin árboles ofrece salida |
| 10 | Ayuda | 3 | «Cómo funciona» está bien; en el celular solo se llega por un ícono (ya conocido, C1-08) |

## Lo que funciona bien

1. **Un solo botón guinda por vista, con textos cálidos y honestos** («Sé la primera persona en cuidarlo», «Súmate: yo también lo cuido»). La acción principal nunca se confunde.
2. **Los errores del formulario son de libro**: resumen arriba con ligas, mensaje en cada pregunta y la casilla debajo de los compromisos. El formulario va de una cosa a la vez y los opcionales están plegados.
3. **La colonia sin árboles ya no es un callejón**: botón guinda al árbol libre más cercano con su distancia y colonias vecinas.
4. **El momento de «¡Listo, … Ya eres guardiana de este árbol!»**: el nombre grande en guinda, «Descargar» primero y la vista previa. Es el pico emocional y está bien resuelto.
5. Mediciones limpias: 0 errores en la consola, nada se sale de la pantalla hacia los lados, 0 textos de la página con contraste bajo y todos los tamaños de letra dentro de la escala aprobada.

---

## Lista ordenada (de lo más importante a lo menos)

### 1. En el celular, al elegir una calle, el mapa no la muestra: la colonia es una mancha blanca · Alta (P1)
- **Pantalla:** celular (390 y 360), buscar una calle (por ejemplo «Horacio»), elegirla y tocar «Ver el mapa».
- **Qué ve la persona:** la colonia completa a zoom medio. En Polanco, los miles de árboles con su aro blanco se enciman y forman una mancha blanca; la Avenida Horacio no se distingue y el nombre «Polanco 12,802 árboles» queda sobre ese ruido. El botón de abajo dice «Ver los árboles de la calle», pero la calle no se ve. Sigue igual después de 15 s.
- **Por qué estorba:** es el paso central de la tarea («encuentra un árbol de tu calle») y el mapa no lo responde. Parece venir del aro según el verdor de v32f (A6-03): a esa distancia, el aro pesa más que el árbol. No está en la auditoría.
- **Qué propongo:** que elegir una calle lleve el mapa a la calle, no a la colonia; que de lejos (debajo de ~15 de zoom) los árboles se dibujen sin aro o como densidad; y atenuar los árboles que no son de la calle elegida.
- Capturas: `p390_04_calle_mapa.png`, `v_p390_calle_mapa_15s.png`, `p360_04_calle_mapa.png`.

### 2. En la ficha del árbol, la foto de la calle y el aviso de Google van antes de lo importante · Media (P2)
- **Pantalla:** ficha del árbol en la computadora, ficha amplia del celular y ficha patrimonial.
- **Qué ve la persona:** justo bajo el título, «Ver la foto de la calle» en un recuadro punteado; luego un párrafo sobre lo que recibe Google; y hasta después el estado del árbol y el botón guinda. El borde punteado es el mismo de «Agregar fotografía» en el formulario, donde significa «aquí subes algo».
- **Por qué estorba:** en el momento de más intención, el orden dice que lo importante es la foto y el permiso de Google, no cuidar el árbol. El borde punteado hace pensar que hay que subir algo.
- **Qué propongo:** orden estado › botón guinda › foto como renglón secundario; el aviso de Google dentro del espacio de la foto, solo cuando se pide; borde continuo en el botón de la foto.
- Capturas: `d_05_ficha.png`, `p390_05_ficha_amplia.png`, `d_06_patrimonial.png`.

### 3. En el celular, siete alcaldías del centro no tienen nombre en el mapa de la ciudad · Media (P2)
- **Pantalla:** celular (390 y 360), mapa de la ciudad.
- **Qué ve la persona:** Azcapotzalco, Miguel Hidalgo, Cuauhtémoc, Benito Juárez, Venustiano Carranza e Iztacalco salen sin nombre (Cuajimalpa sale cortado a 360). Son las más pequeñas y las más oscuras, y donde vive mucha gente. El rótulo dice «Toca tu alcaldía en el mapa».
- **Por qué estorba:** la persona tiene que adivinar cuál es la suya.
- **Qué propongo:** nombre más chico o abreviado para las alcaldías pequeñas (respetando los 12 px mínimos), o una lista corta de alcaldías debajo del mapa.
- Capturas: `p390_01_inicio_mapa.png`, `p360_01_inicio_mapa.png`.

### 4. Los árboles de una cuadra se ven todos iguales: «A 20 m de Torcuato Tasso» una y otra vez · Media (P2)
- **Pantalla:** computadora y celular, lista de árboles de una cuadra.
- **Qué ve la persona:** «A 25 m / A 15 m / A 15 m / A 20 m / A 20 m / A 20 m…» de la misma esquina, sin seguir el orden de la distancia.
- **Por qué estorba:** no se puede elegir «ese árbol» ni volver a encontrarlo después.
- **Qué propongo:** ordenarlos a lo largo de la banqueta; añadir el lado de la calle y un lugar en la fila («3.º desde Torcuato Tasso»); resaltar el árbol en el mapa al pasar el puntero o el foco por su renglón. Los textos nuevos los decide Liber.
- Capturas: `d_05_ficha.png`, `d_05c_ficha_ya_cuidan.png`, `v_p390_cuadra.png`.

### 5. La colonia elegida no se distingue de sus vecinas · Media (P2)
- **Pantalla:** computadora y celular, colonia elegida (ejemplo: Narvarte Poniente).
- **Qué ve la persona:** el límite de su colonia es una línea doble que parece una avenida más; los árboles de la colonia vecina se ven idénticos y son lo más denso de la vista; dos tercios de su colonia no tienen ni un árbol mientras el rótulo dice «1,371 árboles».
- **Por qué estorba:** quien vive en una calle vacía no sabe si su calle está fuera de la colonia, si falta en el inventario o si de verdad no tiene árboles (y el inventario se presenta como completo).
- **Qué propongo:** atenuar todo lo que queda fuera de la colonia elegida; un relleno suave para la colonia en lugar de un contorno tipo calle; y decidir qué decir de las calles sin registros (por ejemplo, rayado con una nota en la simbología).
- Capturas: `v_d_colonia_20s.png`, `d_04b_calle_en_colonia.png`, `p390_03_colonia_mapa_simb.png`.

### 6. Después de cuidar un árbol, en el mapa no se distingue de los demás · Media (P2)
- **Pantalla:** computadora y celular, al cerrar el reconocimiento y en «Mis árboles» › «Ver en el mapa».
- **Qué ve la persona:** su árbol es otro arbolito con un «1», igual a miles. El mapa no usa la lista de árboles propios.
- **Por qué estorba:** el remate emocional («este es mi árbol») no existe donde más se vería.
- **Qué propongo:** una marca propia para los árboles de la persona (por ejemplo un aro guinda más grueso, dentro de la paleta), y que «Ver en el mapa» lo resalte una vez al llegar (sin animación con «reducir movimiento»).
- Capturas: `p390_08_tras_cerrar.png`, `d_09_mis_arboles.png`.

### 7. Quien llega por una liga compartida (WhatsApp, QR) cae en una ficha sin contexto · Media (P2)
- **Pantalla:** liga `#arbol-…`, computadora y celular.
- **Qué ve la persona:** la ficha del árbol, sin nada que diga que la invitaron ni qué implica cuidarlo; en la computadora, el panel queda a media lista de cuadras; el ABC está escondido tras «Ver la foto de la calle y más».
- **Por qué estorba:** es la puerta de entrada de las invitaciones y la persona no sabe qué es el sitio.
- **Qué propongo:** al entrar por liga, un renglón de bienvenida en la ficha y una línea de qué implica cuidarlo con liga a «Cómo cuidarlo»; el panel al principio de la colonia. Necesita un texto nuevo en `textos.js` (lo decide Liber).
- Capturas: `d_14_liga_ficha.png`, `p390_14_liga_ficha.png`.

### 8. En el celular, el bloque «¿Dónde está tu árbol?» ocupa media pantalla en todos los niveles · Media (P2)
- **Pantalla:** celular, alcaldía, colonia y calle elegidas.
- **Qué ve la persona:** «Usar mi ubicación», la nota y el buscador (~300 px) siguen arriba aunque ya eligió lugar. El contenido empieza a media pantalla y las cuadras de la calle quedan al borde de abajo.
- **Por qué estorba:** obliga a desplazarse para ver lo que acaba de pedir.
- **Qué propongo:** plegarlo a una barra de búsqueda de un renglón en cuanto hay un lugar elegido.
- Capturas: `p390_02_alcaldia.png`, `p390_03_colonia.png`, `p390_04b_calle_en_colonia.png`.

### 9. Dos buscadores a la vez dentro de una colonia · Media (P2)
- **Pantalla:** computadora y celular, colonia o calle elegida.
- **Qué ve la persona:** el buscador general («Horacio, Polanco») y, abajo, «¿En qué calle vives? Escribe tu calle», con el mismo aspecto.
- **Por qué estorba:** ¿en cuál escribo? Junto con las migas, la lista de calles y los botones, el panel de la colonia ofrece unas 14 opciones a la vez.
- **Qué propongo:** dentro de una colonia, que el buscador general se vuelva compacto (como en el punto 8) o que la caja de la colonia se vea como filtro de la lista y no como otro buscador.
- Capturas: `d_04_calle_elegida.png`, `p390_04_calle_elegida.png`.

### 10. El reconocimiento no muestra el árbol · Media (P2)
- **Pantalla:** paso 2 (reconocimiento), computadora y celular.
- **Qué ve la persona:** sin foto, un hueco blanco entre «Avenida Horacio · Col. Polanco» y los compromisos. El árbol común solo se nombra por su calle (los patrimoniales sí llevan especie).
- **Por qué estorba:** el reconocimiento celebra a la persona pero no al árbol; sin foto se ve como un diploma genérico, a medio llenar.
- **Qué propongo:** cuando no hay foto, llenar el espacio con una ilustración de árbol o con el sello del sitio; poner el número del árbol pequeño (como en la ficha) y la especie si el inventario la tiene.
- Capturas: `d_08_paso2.png`, `p390_08_paso2.png`.

### 11. Con el formulario abierto en la computadora, la ficha de atrás sigue activa y se ven dos botones guinda · Media (P2)
- **Pantalla:** computadora, «Cuidar este árbol» abierto sobre la ficha.
- **Qué ve la persona:** el botón guinda de la ficha («Sé la primera persona…») y el del formulario («Cuidar este árbol») a la vez. Además, la ficha de atrás no queda desactivada: sus botones siguen al alcance del teclado y del lector de pantalla.
- **Por qué estorba:** rompe la regla de un solo botón principal y, con teclado o lector de pantalla, se puede salir del formulario sin querer.
- **Qué propongo:** desactivar la ficha mientras el formulario está abierto (como ya se hace con las pantallas del celular) y atenuarla o esconderla.
- Evidencia: medición B (`scratchpad\critB\medidas.json`).

### 12. En el celular, la ficha compacta de un árbol patrimonial tapa el propio árbol · Media (P2)
- **Pantalla:** celular vertical, ficha compacta de un patrimonial (es más alta por su botón).
- **Qué ve la persona:** solo asoma el borde del círculo del árbol. El caso del teléfono acostado ya se conocía (B1-02); este, en vertical, es nuevo.
- **Qué propongo:** centrar el árbol con la altura real de la ficha.
- Captura: `p390_06_patrimonial.png`.

### 13. Cifras que no cuadran en la Col. Guerrero · Media (P2)
- **Pantalla:** computadora, Col. Guerrero.
- **Qué ve la persona:** «1 árbol en el inventario», pero la lista trae dos calles con 1 árbol cada una (una es la del patrimonial).
- **Por qué estorba:** una cifra que no cuadra hace dudar de todo el inventario.
- **Qué propongo:** decidir si los patrimoniales cuentan y aplicar la misma regla en el encabezado y en la lista.
- Captura: `d_06_patrimonial.png`.

### 14. El «0 personas guardianas» es lo más grande de la ficha · Baja (P3)
- **Pantalla:** ficha de un árbol que espera quien lo cuide.
- **Qué ve la persona:** un «0» grande antes de decidir.
- **Por qué estorba:** justo antes del botón, lo que más pesa es la ausencia; el mensaje «Puedes ser la primera persona» es el que debería llevar el peso.
- **Qué propongo:** bajar el cero de tamaño o no mostrarlo cuando es 0, y dejar el mensaje como lo principal.
- Capturas: `d_05_ficha.png`, `p390_05_ficha.png`.

### 15. «Aviso de privacidad» se puede tocar solo en 18 px de alto, y aparece de dos formas · Baja (P3)
- **Pantalla:** ficha y formulario, computadora y celular.
- **Qué ve la persona:** una liga de 112 × 18 px en la ficha (verde claro, 13 px) y otra de 104 × 19 px en el formulario (verde hoja, 12 px).
- **Por qué estorba:** la regla del proyecto es 44 px de área táctil; y la misma liga con dos aspectos parece cosas distintas.
- **Qué propongo:** darle 44 px de alto de área táctil (sin cambiar cómo se ve) y un solo estilo de liga de texto por fondo.

### 16. Pequeñas diferencias entre botones del mismo grupo · Baja (P3)
- En la ficha del celular, los íconos para compartir van sobre un verde y «Copiar la liga» sobre otro un poco distinto.
- Se cuentan 12 a 17 estilos de botón distintos en la ficha y el formulario (complementa C6-02, ya conocido).
- **Qué propongo:** que los botones de un mismo grupo compartan exactamente el mismo estilo.

### 17. Detalles de acomodo · Baja (P3)
- **Paso 2, computadora:** el título «…Ya eres guardiana de» llega hasta el botón de cerrar. Dejarle margen a la derecha. (`d_08_paso2.png`)
- **Error en «¿Cómo te nombramos?», celular:** el borde rojo del grupo se encima con los bordes de las tres opciones (doble borde, esquinas cortadas). (`p390_07_form_errores.png`)
- **Simbología, computadora:** la insignia «3» toca la palabra «Ya lo cuidan». (`zoom_leyenda.png`)
- **Ficha patrimonial, celular:** la clave larga baja a otro renglón y deja un «·» suelto. (`p390_06_patrimonial.png`)
- **Mapa del celular:** nombres cortados en el borde («Argentina (Argentina Poniente)», «Bosque de Chapultepec III»). (`p390_04_calle_mapa.png`)
- **Celular acostado:** la franja «Versión de prueba» y el encabezado ocupan ~22 % del alto; en el inicio solo caben los dos campos. (`land_01_inicio.png`)
- **Créditos del mapa (computadora):** 2 px de relleno arriba y abajo; quedan apretados.
- **Texto de fuentes del inicio (computadora):** termina con «SEDEMA.» solo en el último renglón.

### 18. El nombre de la colonia elegida es el rótulo más débil del mapa de cerca · Baja (P3)
- **Pantalla:** colonia elegida, mapa acercado.
- **Qué ve la persona:** el nombre de su propia colonia en letra delgada y chica, más tenue que el de las calles.
- **Qué propongo:** que el nombre de la colonia elegida tenga el peso de un título (por ejemplo Cabin 700, una de las 3 combinaciones permitidas).
- Capturas: `zoom_etq_colonia.png`, `d_13_colonia_sin_arboles.png`.

### 19. El ABC del cuidado aparece con dos redacciones · Baja (P3)
- **Pantalla:** compromisos del formulario y guía de cuidado.
- **Qué ve la persona:** «Le doy agua en secas» en los compromisos y «Agua en secas» en la guía; el ABC sale en cinco lugares. Además, «Ver la guía completa» es una liga de texto en la ficha y un botón en el paso 2.
- **Por qué estorba:** poco, pero se nota que son dos piezas distintas. No propongo redacción: si conviene igualarlas, lo decide Liber.

### 20. Los avisos de error llevan una franja de color a la izquierda · Baja (P3)
- **Pantalla:** avisos de tipo error.
- **Qué ve la persona:** una franja roja de 4 px al borde izquierdo del aviso (`estilos.css:881`).
- **Por qué estorba:** casi nada para la persona; es un recurso muy común y genérico que no se usa en ningún otro lugar del sitio, que tiene su propia forma de marcar estados.
- **Qué propongo:** marcar el error con el ícono y el color de fondo de `--estado-*`, igual que los otros avisos.

---

## Personas

- **Primera vez, en el celular:** lo primero y más fuerte es «Ver el mapa» (C6-01, ya conocido); en el mapa de la ciudad no encuentra su alcaldía si es del centro (punto 3); al elegir su calle, el mapa le enseña una mancha blanca (punto 1); arriba siempre está el bloque de búsqueda (punto 8).
- **Persona mayor con baja visión:** filas iguales «A 20 m de…» (punto 4); el nombre de su colonia delgado en el mapa (punto 18); el aviso de Google en letra chica antes del botón (punto 2); ligas de 18 px de alto (punto 15).
- **Alguien que abre la liga desde WhatsApp:** sin bienvenida ni contexto (punto 7); si es patrimonial, la ficha tapa el árbol (punto 12); si lo cuida, después no lo distingue en el mapa (punto 6).

## Preguntas para pensar

1. Si el inventario se presenta completo, ¿qué debe ver quien vive en una calle vacía: un mapa mudo o una invitación?
2. ¿Qué hace que un árbol común sea «mío» si no tiene especie, foto ni marca en el mapa?
3. ¿El reconocimiento celebra a la persona o al árbol? Hoy el árbol no aparece.
4. ¿En el celular, el mapa sirve para elegir el árbol o solo para confirmar el que se eligió en la lista?
5. ¿Vale la pena que la foto de Google y su aviso estén antes del botón de cuidar?

## Evidencia automática (revisión B)

- Detector de Impeccable sobre `10_sitio/index.html` y el sitio en 1440 y 390: relleno apretado del panel y de los créditos, franja lateral en los avisos de error (punto 20), renglón final con una sola palabra (punto 17). Descartados: «letra muy usada» (Roboto es la letra aprobada), «jerarquía plana» en `02_fuente/index.html` (se leyó sin su CSS), cuatro «textos tapados» en el celular (son de la pantalla del mapa, escondida a propósito) y radios de 20 px (su etiqueta mide 44 px).
- Navegador: 0 errores; nada se sale hacia los lados; 0 textos con contraste bajo (los nombres del mapa no se pudieron medir porque se dibujan dentro del mapa); tamaños de letra 12, 13, 15, 16 (campo), 18, 24, 28 y 34.
