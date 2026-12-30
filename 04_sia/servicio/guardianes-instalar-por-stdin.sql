-- GUARDIANES DE ÁRBOLES · esquema «guardianes», la pregunta de una palabra y los mensajes al árbol. BORRADOR (30-12-2026).
-- Falta que el SIA confirme que el nombre «guardianes» está libre. El conteo de personas guardianas irá en este mismo
-- esquema. Lo corre quien administra la base:  psql -d <base> -v ON_ERROR_STOP=on < guardianes-instalar-por-stdin.sql
--
-- DE LA PALABRA SE GUARDA: cuántas veces se escribió cada palabra, por alcaldía y por mes. No hay un renglón por persona.
-- QUÉ NO SE GUARDA: nombre, foto, mensaje, árbol, colonia, calle, día, hora, dirección de conexión ni identificador del equipo.
BEGIN;

DO $$ BEGIN
  IF to_regclass('guardianes.migraciones') IS NOT NULL THEN
    RAISE EXCEPTION 'El esquema guardianes ya está instalado: los cambios van como migración';
  END IF;
END $$;

CREATE SCHEMA IF NOT EXISTS guardianes;
COMMENT ON SCHEMA guardianes IS 'Guardianes de árboles: palabras contadas y mensajes a los árboles, sin nombre de quien escribe.';
REVOKE ALL ON SCHEMA guardianes FROM PUBLIC;

CREATE TABLE guardianes.migraciones (
  version integer PRIMARY KEY, nombre text NOT NULL, aplicada_en timestamptz NOT NULL DEFAULT now());

-- Cada palabra distinta, una sola vez. «por_revisar»: no está en la lista; se cuenta, no se muestra y se borra al mes siguiente.
CREATE TABLE guardianes.palabras (
  clave       text PRIMARY KEY CHECK (clave ~ '^[a-zñ]{2,20}$'),             -- minúsculas y sin acentos (la ñ se conserva)
  id          bigint GENERATED ALWAYS AS IDENTITY UNIQUE,                    -- para la bitácora, que no lleva el texto
  forma       text NOT NULL CHECK (forma ~ '^[a-zñáéíóúü]{2,20}$'),          -- como se muestra; quien revisa puede corregirla
  estado      text NOT NULL DEFAULT 'por_revisar' CHECK (estado IN ('por_revisar','aprobada','oculta')),
  igual_a     text NULL REFERENCES guardianes.palabras (clave) ON DELETE RESTRICT,  -- «sombras» se suma a «sombra»
  revisada_en timestamptz NULL,
  CHECK (igual_a IS NULL OR (igual_a <> clave AND estado = 'aprobada')));
CREATE INDEX palabras_por_revisar ON guardianes.palabras (clave) WHERE estado = 'por_revisar';
CREATE INDEX palabras_igual_a ON guardianes.palabras (igual_a) WHERE igual_a IS NOT NULL;

CREATE TABLE guardianes.palabras_conteo (
  clave    text NOT NULL REFERENCES guardianes.palabras (clave) ON DELETE CASCADE,
  alcaldia text NOT NULL CHECK (alcaldia ~ '^0(0[2-9]|1[0-7])$'),            -- la del árbol: 002 a 017
  mes      date NOT NULL CHECK (extract(day FROM mes) = 1),
  veces    integer NOT NULL CHECK (veces > 0),
  PRIMARY KEY (clave, alcaldia, mes));

-- Groserías e insultos: si llega una, no se guarda nada. Sin acentos; se agregan o se quitan aquí.
CREATE TABLE guardianes.bloqueadas (clave text PRIMARY KEY CHECK (clave ~ '^[a-zñ]{2,20}$'));

-- Mínimos para mostrar; se cambian aquí, sin tocar código. Un solo renglón.
CREATE TABLE guardianes.parametros (
  unico boolean PRIMARY KEY DEFAULT true CHECK (unico),
  minimo_veces    integer NOT NULL CHECK (minimo_veces >= 2),                -- una palabra sale desde estas veces
  minimo_palabras integer NOT NULL CHECK (minimo_palabras >= 1));            -- la nube sale desde estas palabras distintas
INSERT INTO guardianes.parametros VALUES (true, 3, 10);

-- Último día en que se borró lo vencido. Un solo renglón.
CREATE TABLE guardianes.limpieza (unico boolean PRIMARY KEY DEFAULT true CHECK (unico), ultima date NOT NULL);
INSERT INTO guardianes.limpieza VALUES (true, '2000-01-01');

-- Bitácora de la revisión: quién aprobó, ocultó o borró. No se edita ni se borra. Lleva el id de la palabra, no su texto: al borrarla no queda rastro de lo escrito.
CREATE TABLE guardianes.bitacora (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(), fecha timestamptz NOT NULL DEFAULT now(),
  usuario_id uuid NOT NULL, accion text NOT NULL, entidad text NOT NULL, entidad_id text NOT NULL, detalle text NOT NULL DEFAULT '');
CREATE FUNCTION guardianes.bitacora_inmutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'La bitácora de guardianes no se edita ni se borra'; END $$;
CREATE TRIGGER bitacora_inmutable BEFORE UPDATE OR DELETE ON guardianes.bitacora
  FOR EACH ROW EXECUTE FUNCTION guardianes.bitacora_inmutable();
CREATE TRIGGER bitacora_sin_vaciar BEFORE TRUNCATE ON guardianes.bitacora
  FOR EACH STATEMENT EXECUTE FUNCTION guardianes.bitacora_inmutable();

-- Limpia lo que llega. NULL si no es una sola palabra de 2 a 20 letras (números, correos, espacios y signos no pasan).
CREATE FUNCTION guardianes.limpiar_palabra(texto text) RETURNS text LANGUAGE sql IMMUTABLE AS $$
  SELECT CASE WHEN p ~ '^[a-zñáéíóúü]{2,20}$' THEN p END
  FROM (SELECT lower(translate(btrim(normalize(texto, NFC), E' \t\r\n.,;:!¡?¿"«»'), 'ÁÉÍÓÚÜÑ', 'áéíóúüñ')) AS p) x $$;
CREATE FUNCTION guardianes.clave_palabra(forma text) RETURNS text LANGUAGE sql IMMUTABLE AS $$
  SELECT translate(forma, 'áéíóúü', 'aeiouu') $$;

-- Borra lo vencido, una vez al día. REGLA PROPUESTA, por confirmar con Liber y Transparencia: las palabras que no están en ninguna
-- lista (alguien pudo escribir un nombre) se borran, con su conteo, al empezar el mes siguiente. Mensajes en espera: a los 30 días.
-- La llaman registrar_palabra y guardar_mensaje; el módulo la llama además cada día, por si nadie escribe.
CREATE FUNCTION guardianes.borrar_vencidos() RETURNS void LANGUAGE plpgsql AS $$
DECLARE hoy date := (now() AT TIME ZONE 'America/Mexico_City')::date;
BEGIN
  UPDATE guardianes.limpieza SET ultima = hoy WHERE ultima < hoy;
  IF NOT FOUND THEN RETURN; END IF;
  DELETE FROM guardianes.palabras_conteo c USING guardianes.palabras p
   WHERE p.clave = c.clave AND p.estado = 'por_revisar' AND c.mes < date_trunc('month', hoy)::date;
  DELETE FROM guardianes.palabras p WHERE p.estado = 'por_revisar'
     AND NOT EXISTS (SELECT 1 FROM guardianes.palabras_conteo c WHERE c.clave = p.clave);
  DELETE FROM guardianes.mensajes WHERE estado = 'en_espera' AND en_espera_desde <= hoy - 30;
END $$;

-- POST /palabras. true: recibida. false: no es una sola palabra (el servicio responde 400).
CREATE FUNCTION guardianes.registrar_palabra(texto text, alcaldia_arbol text) RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE f text := guardianes.limpiar_palabra(texto); k text := guardianes.clave_palabra(f);
BEGIN
  IF f IS NULL THEN RETURN false; END IF;
  PERFORM guardianes.borrar_vencidos();
  -- Bloqueada (también con letras repetidas: «puuuta»): no se guarda y se responde igual, para no enseñar a darle la vuelta
  IF EXISTS (SELECT 1 FROM guardianes.bloqueadas b WHERE b.clave = k OR b.clave = regexp_replace(k, '(.)\1+', '\1', 'g')) THEN RETURN true; END IF;
  LOOP   -- la aparta mientras cuenta, por si en ese momento se está borrando lo vencido
    INSERT INTO guardianes.palabras (clave, forma) VALUES (k, f) ON CONFLICT (clave) DO NOTHING;
    PERFORM 1 FROM guardianes.palabras WHERE clave = k FOR KEY SHARE;
    EXIT WHEN FOUND;
  END LOOP;
  INSERT INTO guardianes.palabras_conteo AS c (clave, alcaldia, mes, veces)
    VALUES (k, alcaldia_arbol, date_trunc('month', now() AT TIME ZONE 'America/Mexico_City')::date, 1)
    ON CONFLICT (clave, alcaldia, mes) DO UPDATE SET veces = c.veces + 1;
  RETURN true;
END $$;

-- GET /palabras. Sin alcaldía: toda la ciudad. Solo aprobadas, desde el mínimo de veces; vacía si aún son pocas.
CREATE FUNCTION guardianes.nube(alcaldia_arbol text DEFAULT NULL) RETURNS TABLE (palabra text, veces bigint)
LANGUAGE sql STABLE AS $$
  WITH suma AS (
    SELECT coalesce(p.igual_a, p.clave) AS k, sum(c.veces) AS n
      FROM guardianes.palabras p JOIN guardianes.palabras_conteo c USING (clave)
     WHERE p.estado = 'aprobada' AND (alcaldia_arbol IS NULL OR c.alcaldia = alcaldia_arbol)
     GROUP BY 1 HAVING sum(c.veces) >= (SELECT minimo_veces FROM guardianes.parametros)),
  visibles AS (SELECT p.forma, s.n, count(*) OVER () AS cuantas
                 FROM suma s JOIN guardianes.palabras p ON p.clave = s.k AND p.estado = 'aprobada')
  SELECT forma, n FROM visibles WHERE cuantas >= (SELECT minimo_palabras FROM guardianes.parametros)
   ORDER BY n DESC, forma LIMIT 60 $$;

-- Revisión, opcional: para agregar a la lista una palabra que no estaba. Solo personal autorizado. accion: aprobar, ocultar o borrar (para datos personales: se quita del todo).
CREATE FUNCTION guardianes.revisar_palabra(k text, accion text, usuario uuid, forma_nueva text DEFAULT NULL, sumar_a text DEFAULT NULL)
RETURNS void LANGUAGE plpgsql AS $$
DECLARE f text; n bigint; n_suma bigint;
BEGIN
  SELECT id INTO n FROM guardianes.palabras WHERE clave = k FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'Esa palabra no existe'; END IF;
  IF accion IN ('ocultar','borrar') OR sumar_a IS NOT NULL THEN
    IF EXISTS (SELECT 1 FROM guardianes.palabras WHERE igual_a = k) THEN
      RAISE EXCEPTION 'Otras palabras se suman a esta: sepáralas primero'; END IF;
  END IF;
  IF accion = 'aprobar' THEN
    IF forma_nueva IS NOT NULL THEN
      f := guardianes.limpiar_palabra(forma_nueva);
      IF f IS NULL OR guardianes.clave_palabra(f) <> k THEN RAISE EXCEPTION 'Solo se corrigen acentos; para otra palabra, súmala'; END IF;
    END IF;
    IF sumar_a IS NOT NULL THEN
      SELECT id INTO n_suma FROM guardianes.palabras WHERE clave = sumar_a AND estado = 'aprobada' AND igual_a IS NULL FOR UPDATE;
      IF NOT FOUND THEN RAISE EXCEPTION 'Solo se suma a una palabra aprobada'; END IF;
    END IF;
    UPDATE guardianes.palabras SET estado = 'aprobada', forma = coalesce(f, forma), igual_a = sumar_a, revisada_en = now() WHERE clave = k;
  ELSIF accion = 'ocultar' THEN
    UPDATE guardianes.palabras SET estado = 'oculta', igual_a = NULL, revisada_en = now() WHERE clave = k;
  ELSIF accion = 'borrar' THEN
    DELETE FROM guardianes.palabras WHERE clave = k;
  ELSE RAISE EXCEPTION 'Acción desconocida'; END IF;
  INSERT INTO guardianes.bitacora (usuario_id, accion, entidad, entidad_id, detalle)
    VALUES (usuario, accion, 'palabra', n::text, coalesce('se suma a ' || n_suma, ''));
END $$;

-- REVISOR AUTOMÁTICO. Las palabras de esta lista se aprueban solas; las de «bloqueadas» ni siquiera se guardan; cualquier otra
-- se cuenta, pero no se muestra. Nadie tiene que revisar para que la nube funcione. Lista inicial: BORRADOR por aprobar.
INSERT INTO guardianes.palabras (clave, forma, estado)
SELECT guardianes.clave_palabra(f), f, 'aprobada' FROM unnest(ARRAY[
  'sombra', 'frescura', 'fresco', 'fresca', 'frescor', 'aire', 'oxígeno', 'respiro', 'respirar', 'brisa', 'viento',
  'clima', 'lluvia', 'agua', 'humedad', 'sol', 'luz', 'calor', 'abrigo', 'refugio', 'techo', 'cobijo', 'protección',
  'resguardo', 'vida', 'vitalidad', 'salud', 'bienestar', 'energía', 'fuerza', 'fortaleza', 'firmeza', 'resistencia',
  'resiliencia', 'equilibrio', 'armonía', 'calma', 'paz', 'tranquilidad', 'serenidad', 'quietud', 'silencio',
  'descanso', 'reposo', 'relajación', 'pausa', 'alivio', 'consuelo', 'alegría', 'felicidad', 'gozo', 'dicha', 'sonrisa',
  'risa', 'risas', 'juego', 'juegos', 'diversión', 'amor', 'cariño', 'ternura', 'afecto', 'amistad', 'compañía',
  'compañero', 'compañera', 'amigo', 'amiga', 'familia', 'abuelo', 'abuela', 'madre', 'hermano', 'vecino', 'vecina',
  'esperanza', 'ilusión', 'sueños', 'inspiración', 'gratitud', 'agradecimiento', 'gracias', 'respeto', 'orgullo',
  'confianza', 'seguridad', 'libertad', 'paciencia', 'sabiduría', 'memoria', 'recuerdo', 'recuerdos', 'nostalgia',
  'historia', 'historias', 'infancia', 'niñez', 'raíces', 'raíz', 'origen', 'identidad', 'pertenencia', 'arraigo',
  'hogar', 'casa', 'barrio', 'colonia', 'calle', 'comunidad', 'ciudad', 'parque', 'jardín', 'bosque', 'campo', 'monte',
  'montaña', 'tierra', 'naturaleza', 'planeta', 'mundo', 'verde', 'verdor', 'color', 'colores', 'belleza', 'hermosura',
  'bonito', 'hermoso', 'magia', 'encanto', 'asombro', 'maravilla', 'arte', 'poesía', 'música', 'pájaro', 'pájaros',
  'ave', 'aves', 'canto', 'trino', 'nido', 'nidos', 'colibrí', 'colibríes', 'ardilla', 'ardillas', 'abeja', 'abejas',
  'mariposa', 'mariposas', 'flor', 'flores', 'hoja', 'hojas', 'hojarasca', 'fruto', 'frutos', 'fruta', 'frutas',
  'semilla', 'semillas', 'rama', 'ramas', 'tronco', 'corteza', 'copa', 'follaje', 'savia', 'madera', 'primavera',
  'otoño', 'verano', 'invierno', 'jacaranda', 'jacarandas', 'ahuehuete', 'fresno', 'aroma', 'olor', 'perfume', 'pureza',
  'limpieza', 'purificación', 'oxigenación', 'biodiversidad', 'ecosistema', 'ambiente', 'medioambiente', 'cuidado',
  'cuidados', 'ayuda', 'generosidad', 'nobleza', 'bondad', 'amabilidad', 'presencia', 'grandeza', 'majestuosidad',
  'altura', 'crecimiento', 'renovación', 'renacer', 'cambio', 'tiempo', 'futuro', 'mañana', 'presente', 'eternidad',
  'hoy', 'motivación', 'ánimo', 'alma', 'espíritu', 'corazón', 'conexión', 'unión', 'encuentro', 'convivencia',
  'plática', 'lectura', 'paseo', 'camino', 'paisaje', 'vista', 'horizonte', 'cielo', 'tranquilo', 'feliz', 'vivo',
  'viva', 'todo', 'mucho', 'equidad', 'justicia', 'solidaridad', 'cultura', 'tradición', 'patrimonio', 'frondosidad',
  'suavidad', 'dulzura', 'placer', 'gusto', 'bálsamo']) f;
UPDATE guardianes.palabras p SET igual_a = guardianes.clave_palabra(x.a) FROM (VALUES
  ('fresco','frescura'), ('fresca','frescura'), ('frescor','frescura'), ('risas','risa'), ('juegos','juego'),
  ('recuerdos','recuerdo'), ('historias','historia'), ('raíz','raíces'), ('colores','color'), ('pájaro','pájaros'),
  ('ave','aves'), ('nidos','nido'), ('colibríes','colibrí'), ('ardilla','ardillas'), ('abeja','abejas'),
  ('mariposa','mariposas'), ('flor','flores'), ('hoja','hojas'), ('frutos','fruto'), ('frutas','fruta'),
  ('semillas','semilla'), ('ramas','rama'), ('jacarandas','jacaranda'), ('cuidados','cuidado'), ('amiga','amigo'),
  ('compañera','compañero'), ('vecina','vecino'), ('viva','vivo')) x(de, a)
 WHERE p.clave = guardianes.clave_palabra(x.de);
INSERT INTO guardianes.bloqueadas SELECT unnest(ARRAY[
  'achinga', 'alv', 'asno', 'asshole', 'atumadre', 'babosa', 'baboso', 'bastarda', 'bastardo', 'bitch', 'bollera',
  'boludo', 'cabron', 'cabrona', 'cabronada', 'cabronas', 'cabroncita', 'cabroncito', 'cabrones', 'caca', 'caga',
  'cagada', 'cagadas', 'cagadero', 'cagado', 'cagan', 'cagando', 'cagar', 'cagarme', 'cagarruta', 'cagarse', 'cagarte',
  'cagas', 'cagaste', 'cago', 'cagon', 'cague', 'capullo', 'caraculo', 'chichis', 'chichona', 'chichonas', 'chichotas',
  'chinga', 'chingada', 'chingadas', 'chingadazo', 'chingadazos', 'chingadera', 'chingaderas', 'chingado', 'chingados',
  'chingamos', 'chingan', 'chingaquedito', 'chingar', 'chingaron', 'chingas', 'chingaste', 'chingasumadre', 'chingate',
  'chingatu', 'chingatumadre', 'chingazo', 'chingazos', 'chingo', 'chingon', 'chingona', 'chingonas', 'chingonazo',
  'chingones', 'chinguen', 'chingues', 'chupapitos', 'chupapollas', 'chupaverga', 'chupavergas', 'cogerte', 'cogida',
  'cogidas', 'cojerte', 'cojones', 'comemierda', 'conchatumadre', 'conchudo', 'coprofagia', 'coño', 'ctm', 'culazo',
  'culeado', 'culear', 'culera', 'culerada', 'culeradas', 'culeras', 'culerisima', 'culerisimo', 'culero', 'culeros',
  'culiar', 'culicagado', 'culito', 'culo', 'culona', 'culos', 'culote', 'drogadicto', 'emputada', 'emputado',
  'encabronada', 'encabronado', 'enchinga', 'estupida', 'estupidas', 'estupido', 'estupidos', 'follada', 'follador',
  'follame', 'follar', 'fuck', 'fucking', 'gilipichis', 'gilipollas', 'gilipuertas', 'guevon', 'guevones', 'guila',
  'hdp', 'hdtpm', 'hijaputa', 'hijodeputa', 'hijoputa', 'hijueputa', 'hijuesu', 'hitler', 'hocicon', 'hocicona',
  'huevon', 'huevona', 'huevonada', 'huevonas', 'huevones', 'idiota', 'idiotas', 'imbecil', 'imbeciles', 'indiopata',
  'indiorante', 'jilipollas', 'joda', 'jodan', 'jodanse', 'jodas', 'jode', 'joden', 'joder', 'jodete', 'jodida',
  'jodidas', 'jodido', 'jodidos', 'jodienda', 'jodiendo', 'jota', 'joteria', 'jotito', 'joto', 'jotos', 'kapullo',
  'lameculos', 'lamehuevos', 'lameverga', 'machorra', 'macizorra', 'malparida', 'malparido', 'mamada', 'mamadas',
  'mamahuevo', 'mamalona', 'mamando', 'mamapito', 'mamar', 'mamarracho', 'mamaste', 'mamaverga', 'mamavergas', 'mamen',
  'mamerto', 'mames', 'mamon', 'mamona', 'mamones', 'marica', 'maricas', 'maricon', 'maricona', 'mariconazo',
  'maricones', 'marimacha', 'marimacho', 'mariquita', 'masturbacion', 'masturbar', 'masturbarse', 'mayate', 'mayates',
  'meada', 'meado', 'meados', 'mear', 'mearse', 'mecos', 'miados', 'mierda', 'mierdas', 'mongol', 'naca', 'nacas',
  'naco', 'nacos', 'nalga', 'nalgas', 'nalgon', 'nalgona', 'nalgotas', 'naquita', 'naquito', 'naquiza', 'nazi', 'nigga',
  'nigger', 'ojete', 'ojetes', 'orgasmo', 'pajearse', 'pajero', 'panocha', 'panochas', 'panochita', 'panochon', 'pedo',
  'pedorro', 'pedos', 'pelotudo', 'pendeja', 'pendejada', 'pendejadas', 'pendejas', 'pendejazo', 'pendejeando',
  'pendejete', 'pendejez', 'pendejita', 'pendejito', 'pendejitos', 'pendejo', 'pendejos', 'pene', 'pervertida',
  'pervertido', 'picha', 'pija', 'pinche', 'pinchenaco', 'pinches', 'pinchi', 'pinchis', 'pinchurrienta',
  'pinchurriento', 'pinshes', 'pinshi', 'piruja', 'pirujas', 'pirujo', 'pndj', 'pndjo', 'polla', 'pollas', 'porn',
  'porno', 'pornografia', 'poronga', 'prieta', 'prieto', 'prostituta', 'ptm', 'punetas', 'pussy', 'puta', 'putada',
  'putarraca', 'putas', 'putazo', 'putazos', 'puteada', 'putear', 'putete', 'putin', 'putisima', 'putita', 'putito',
  'putiza', 'puto', 'puton', 'putona', 'putos', 'putote', 'putotes', 'puñeta', 'puñetas', 'puñetera', 'puñetero',
  'ramera', 'retrasada', 'retrasado', 'semen', 'shit', 'soplagaitas', 'soplanucas', 'soplapollas', 'sorete', 'tarada',
  'tarado', 'tarados', 'teta', 'tetas', 'tetona', 'tetotas', 'tortillera', 'vagina', 'verga', 'vergas', 'vergazo',
  'vergazos', 'vergon', 'vergona', 'vergonon', 'vergota', 'vergudo', 'verguero', 'verguita', 'verguiza', 'verijas',
  'verijona', 'violador', 'vrg', 'vrga', 'vtalv', 'vulva', 'wevon', 'wevos', 'zorra', 'zorras', 'zorrita', 'zorron']);

-- MENSAJES AL ÁRBOL («Lo que le han escrito»). Solo los que la persona pidió publicar. El módulo los pasa antes por moderar.mjs:
-- «rechazar» nunca llega aquí. Se guarda el texto, el árbol y el día; nada de quien lo escribió.
CREATE TABLE guardianes.mensajes (
  id       uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  arbol    text NOT NULL CHECK (arbol ~ '^[A-Z0-9-]{8,40}$'),
  texto    text NOT NULL CHECK (char_length(texto) BETWEEN 1 AND 120),
  estado   text NOT NULL CHECK (estado IN ('publicado','en_espera','aprobado')),   -- aprobado: lo vio una persona
  recibido date NOT NULL DEFAULT (now() AT TIME ZONE 'America/Mexico_City')::date,
  en_espera_desde date NULL,
  CHECK ((estado = 'en_espera') = (en_espera_desde IS NOT NULL)),
  UNIQUE (arbol, texto));
CREATE INDEX mensajes_en_espera ON guardianes.mensajes (en_espera_desde) WHERE estado = 'en_espera';

-- decision: lo que contestó moderar().
CREATE FUNCTION guardianes.guardar_mensaje(arbol_clave text, mensaje text, decision text) RETURNS void LANGUAGE plpgsql AS $$
DECLARE hoy date := (now() AT TIME ZONE 'America/Mexico_City')::date;
BEGIN
  IF decision NOT IN ('publicar','esperar') THEN RAISE EXCEPTION 'Un mensaje rechazado no se guarda'; END IF;
  PERFORM guardianes.borrar_vencidos();
  INSERT INTO guardianes.mensajes (arbol, texto, estado, en_espera_desde)
    VALUES (arbol_clave, mensaje, CASE decision WHEN 'publicar' THEN 'publicado' ELSE 'en_espera' END, CASE decision WHEN 'esperar' THEN hoy END)
    ON CONFLICT (arbol, texto) DO NOTHING;
END $$;
CREATE FUNCTION guardianes.mensajes_de(arbol_clave text) RETURNS TABLE (id uuid, texto text) LANGUAGE sql STABLE AS $$
  SELECT id, texto FROM guardianes.mensajes WHERE arbol = arbol_clave AND estado IN ('publicado','aprobado')
   ORDER BY recibido DESC, id LIMIT 3 $$;
-- «Reportar»: con un solo reporte deja de verse, salvo que una persona ya lo haya aprobado.
CREATE FUNCTION guardianes.reportar_mensaje(mensaje_id uuid) RETURNS void LANGUAGE sql AS $$
  UPDATE guardianes.mensajes SET estado = 'en_espera', en_espera_desde = (now() AT TIME ZONE 'America/Mexico_City')::date
   WHERE id = mensaje_id AND estado = 'publicado' $$;
-- Opcional, solo personal autorizado: aprobar o borrar.
CREATE FUNCTION guardianes.revisar_mensaje(mensaje_id uuid, accion text, usuario uuid) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
  IF accion = 'aprobar' THEN UPDATE guardianes.mensajes SET estado = 'aprobado', en_espera_desde = NULL WHERE id = mensaje_id;
  ELSIF accion = 'borrar' THEN DELETE FROM guardianes.mensajes WHERE id = mensaje_id;
  ELSE RAISE EXCEPTION 'Acción desconocida'; END IF;
  IF NOT FOUND THEN RAISE EXCEPTION 'Ese mensaje no existe'; END IF;
  INSERT INTO guardianes.bitacora (usuario_id, accion, entidad, entidad_id) VALUES (usuario, accion, 'mensaje', mensaje_id::text);
END $$;

-- La cuenta del servicio, con lo mínimo y SIN contraseña: la pone después, de forma interactiva, quien administra la base.
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'guardianes_api') THEN
    CREATE ROLE guardianes_api LOGIN INHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS CONNECTION LIMIT 20;
  END IF;
END $$;
ALTER ROLE guardianes_api SET search_path = guardianes, public;
GRANT USAGE ON SCHEMA guardianes TO guardianes_api;
GRANT SELECT, INSERT, UPDATE, DELETE ON guardianes.palabras TO guardianes_api;
GRANT SELECT, INSERT, UPDATE, DELETE ON guardianes.palabras_conteo TO guardianes_api;
GRANT SELECT, INSERT, UPDATE, DELETE ON guardianes.mensajes TO guardianes_api;
GRANT SELECT, UPDATE ON guardianes.limpieza TO guardianes_api;
GRANT SELECT, INSERT ON guardianes.bitacora TO guardianes_api;
GRANT SELECT ON guardianes.bloqueadas, guardianes.parametros, guardianes.migraciones TO guardianes_api;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA guardianes FROM PUBLIC;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA guardianes TO guardianes_api;

INSERT INTO guardianes.migraciones (version, nombre) VALUES (1, 'Instalación: palabra y mensajes');
COMMIT;
