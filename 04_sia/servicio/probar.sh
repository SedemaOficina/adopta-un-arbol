#!/bin/bash
# Prueba en una base desechable. Uso: bash probar.sh   (requiere PostgreSQL; no toca ninguna base real)
set -u; B=$(ls -d /usr/lib/postgresql/*/bin | tail -1); D=$(mktemp -d); chmod 777 $D; AQ=$(cd "$(dirname "$0")"; pwd)
U=(); [ $(id -u) = 0 ] && { chown postgres $D; U=(runuser -u postgres --); }
"${U[@]}" $B/initdb -D $D/d -A trust --locale=C -E UTF8 >/dev/null; "${U[@]}" $B/pg_ctl -D $D/d -o "-k $D -h ''" -l $D/log -w start >/dev/null
trap '"${U[@]}" $B/pg_ctl -D $D/d -m immediate stop >/dev/null; rm -rf $D' EXIT
A="psql -h $D -U postgres -d postgres -qAtX"; S="psql -h $D -U guardianes_api -d postgres -qAtX"; ok=0; mal=0
es(){ if [ "$2" = "$3" ]; then ok=$((ok+1)); echo "ok   $1"; else mal=$((mal+1)); echo "MAL  $1: esperaba [$2], salió [$3]"; fi; }
falla(){ if $S -v ON_ERROR_STOP=1 -c "$2" >/dev/null 2>&1; then mal=$((mal+1)); echo "MAL  debía fallar: $1"; else ok=$((ok+1)); echo "ok   se rechaza: $1"; fi; }
r(){ $S -c "SELECT registrar_palabra(\$q\$$1\$q\$, '${2:-016}')"; }
$A -v ON_ERROR_STOP=1 < $AQ/guardianes-instalar-por-stdin.sql || exit 1
es "la segunda instalación se detiene" 1 "$($A < $AQ/guardianes-instalar-por-stdin.sql 2>&1 | grep -c 'ya está instalado')"
for p in sombra ' Sombra. ' SOMBRA; do es "acepta [$p]" t "$(r "$p")"; done
es "acepta COMPAÑÍA" t "$(r 'COMPAÑÍA')"; es "acepta compañia" t "$(r compañia)"; es "acepta compañía con acento suelto (iPhone)" t "$(r "$(printf 'compan\xcc\x83i\xcc\x81a')")"
es "las tres formas son una sola palabra" 'compañia|compañía|3' "$($S -c "SELECT clave,forma,sum(veces) FROM palabras JOIN palabras_conteo USING(clave) WHERE clave LIKE 'compa%' GROUP BY 1,2")"
for p in 'aire puro' 5512345678 'ana@correo.mx' 'casa12' '' ' ' 'a' 'abcdefghijklmnopqrstuvwxyz' '🌳' "x'); DROP TABLE palabras;--" '<b>hola</b>' 'сомбра'; do es "no acepta [$p]" f "$(r "$p")"; done
es "«sombra» se aprueba sola" aprobada "$($S -c "SELECT estado FROM palabras WHERE clave='sombra'")"
for p in puta PUTO puuuta pendejo Cabrón Follar ojete Kapullo pinchurriento; do es "bloqueada, responde igual [$p]" t "$(r "$p")"; done
es "de lo bloqueado no queda nada" 0 "$($S -c "SELECT count(*) FROM palabras WHERE clave ~ '^pu+t|pendej|cabron'")"
falla "alcaldía inexistente" "SELECT registrar_palabra('paz','099')"
Q="'00000000-0000-0000-0000-000000000001'"
es "con menos de 10 palabras la nube sigue vacía" 0 "$($S -c 'SELECT count(*) FROM nube()')"
for p in calma vida aire paz color casa barrio alegría; do for i in 1 2 3; do r $p 007 >/dev/null; done; done
es "con 10 palabras ya sale, sin que nadie revise" 10 "$($S -c 'SELECT count(*) FROM nube()')"
es "en una alcaldía con pocas palabras no sale" 0 "$($S -c "SELECT count(*) FROM nube('016')")"
for i in 1 2 3; do r maría >/dev/null; done; es "un nombre sin aprobar no sale" 0 "$($S -c "SELECT count(*) FROM nube() WHERE palabra='maría'")"
for i in 1 2 3 4 5; do r putisima >/dev/null; r xochitla >/dev/null; done; es "lo que no está en ninguna lista no sale, aunque se repita" 0 "$($S -c "SELECT count(*) FROM nube() WHERE palabra IN ('putisima','xochitla')")"
$S -c "SELECT revisar_palabra('maria','borrar',$Q)" >/dev/null; es "borrar quita la palabra y su conteo" 0 "$($S -c "SELECT (SELECT count(*) FROM palabras WHERE clave='maria')+(SELECT count(*) FROM palabras_conteo WHERE clave='maria')+(SELECT count(*) FROM bitacora WHERE entidad_id !~ '^[0-9]+\$' OR detalle ~ 'maria')")"
r sombras >/dev/null; $S -c "SELECT revisar_palabra('sombras','aprobar',$Q,NULL,'sombra')" >/dev/null; es "sombras se suma a sombra" 'sombra|4' "$($S -c "SELECT * FROM nube() WHERE palabra LIKE 'sombra%'")"
falla "ocultar una palabra que recibe a otras" "SELECT revisar_palabra('sombra','ocultar',$Q)"
falla "cambiar una palabra por otra al aprobar" "SELECT revisar_palabra('paz','aprobar',$Q,'guerra')"
$S -c "SELECT revisar_palabra('casa','ocultar',$Q)" >/dev/null; r casa >/dev/null; es "una palabra oculta no vuelve a la lista por revisar" oculta "$($S -c "SELECT estado FROM palabras WHERE clave='casa'")"
for i in $(seq 40); do r brisa 010 >/dev/null & done; wait; es "40 personas al mismo tiempo: 40" 40 "$($S -c "SELECT sum(veces) FROM palabras_conteo WHERE clave='brisa'")"
n(){ $S -c "SELECT count(*) FROM mensajes_de('MIH-029-1491')"; }
$S -c "SELECT guardar_mensaje('MIH-029-1491','Gracias por tu sombra','publicar'), guardar_mensaje('MIH-029-1491','Te cuida Juan','esperar')" >/dev/null
es "se ve el mensaje publicado y no el que espera" 1 "$(n)"
falla "guardar un mensaje rechazado" "SELECT guardar_mensaje('MIH-029-1491','x','rechazar')"
$S -c "SELECT reportar_mensaje(id) FROM mensajes WHERE estado='publicado'" >/dev/null; es "con un reporte deja de verse" 0 "$(n)"
$S -c "SELECT revisar_mensaje(id,'aprobar',$Q) FROM mensajes WHERE texto LIKE 'Gracias%'" >/dev/null; $S -c "SELECT reportar_mensaje(id) FROM mensajes WHERE texto LIKE 'Gracias%'" >/dev/null; es "aprobado por una persona, un reporte ya no lo quita" 1 "$(n)"
$A -c "UPDATE guardianes.mensajes SET en_espera_desde=current_date-31 WHERE estado='en_espera'; UPDATE guardianes.limpieza SET ultima=current_date-2" >/dev/null; $S -c "SELECT guardar_mensaje('MIH-029-1491','Hola','publicar')" >/dev/null
es "lo que espera 30 días se borra solo" 0 "$($S -c "SELECT count(*) FROM mensajes WHERE texto='Te cuida Juan'")"
M="date_trunc('month',now() AT TIME ZONE 'America/Mexico_City')::date"
r lupita >/dev/null; r toñita >/dev/null; r brisa >/dev/null
$A -c "UPDATE guardianes.palabras_conteo SET mes=($M - interval '1 month')::date WHERE clave IN ('lupita','brisa')" >/dev/null
$A -c "INSERT INTO guardianes.palabras_conteo SELECT 'toñita','016',($M - interval '1 month')::date,5" >/dev/null
r paz >/dev/null; es "el mismo día no vuelve a borrar" 1 "$($S -c "SELECT count(*) FROM palabras WHERE clave='lupita'")"
$A -c "UPDATE guardianes.limpieza SET ultima=current_date-2" >/dev/null; r paz >/dev/null
es "palabra fuera de las listas: se borra al mes siguiente" 0 "$($S -c "SELECT (SELECT count(*) FROM palabras WHERE clave='lupita')+(SELECT count(*) FROM palabras_conteo WHERE clave='lupita')")"
es "si se repite este mes, solo queda lo de este mes" 1 "$($S -c "SELECT sum(veces) FROM palabras_conteo WHERE clave='toñita'")"
es "una palabra de la lista conserva sus meses" 41 "$($S -c "SELECT sum(veces) FROM palabras_conteo WHERE clave='brisa'")"
$A -c "UPDATE guardianes.palabras_conteo SET mes=($M - interval '1 month')::date WHERE clave='toñita'; UPDATE guardianes.limpieza SET ultima=current_date-2" >/dev/null
for i in $(seq 30); do r toñita >/dev/null & done; wait; es "borrar y escribir al mismo tiempo: 30 sin error" 30 "$($S -c "SELECT sum(veces) FROM palabras_conteo WHERE clave='toñita'")"
falla "editar la bitácora" "UPDATE bitacora SET detalle='x'"; falla "borrar la bitácora" "DELETE FROM bitacora"; falla "crear tablas" "CREATE TABLE guardianes.otra(x int)"; falla "cambiar la lista de bloqueadas" "DELETE FROM bloqueadas"; falla "cambiar los mínimos" "UPDATE parametros SET minimo_veces=2"
es "columnas del conteo: ninguna sobre la persona" 'clave,alcaldia,mes,veces' "$($A -c "SELECT string_agg(column_name,',' ORDER BY ordinal_position) FROM information_schema.columns WHERE table_schema='guardianes' AND table_name='palabras_conteo'")"
es "permisos fuera de su esquema" 0 "$($A -c "SELECT count(*) FROM information_schema.role_table_grants WHERE grantee='guardianes_api' AND table_schema<>'guardianes'")"
echo "$ok bien, $mal mal"; [ $mal = 0 ]
