# Insumos · Guardianes de árboles

Capas y archivos de origen. **Solo en la copia local:** no se publican en GitHub (son pesados o de uso interno). Las rutas exactas están en `02_fuente/rutas.py`; si falta un archivo, el script lo dice y se detiene.

| Ruta | Contenido | Lo usa |
|---|---|---|
| `arbolado/total.gpkg.zip` | Inventario de arbolado urbano del CIGA-UNAM, corte de diciembre de 2026 (GeoPackage, capa `arbolado_cdmx`; 1,753,870 registros, 1,639,606 árboles). Descargado por Liber el 29 dic 2026 de la plataforma del CIGA-UNAM, «Descargar datos», «Total»; procedencia: `05_documentacion/procedencia-inventario.md`. **Colocarlo a mano** (323 MB), sin descomprimir. Si llega otra entrega, reemplazarlo con el mismo nombre y anotar su procedencia en ese archivo | `leer_inventario.py` |
| `ciga/LimitesAlcaldia_MGN2025.zip` | Límite de alcaldías MGN 2025, capa que usa el CIGA-UNAM | `inventario.py` (alcaldía de los árboles sin colonia) |
| `ciga/vialidades_MGN2025.zip` | Vialidades INEGI MGN 2025, capa que usa el CIGA-UNAM: las calles del sitio desde v28f | `vialidades.py` (lo usan `construir_datos.py`, `inventario.py` y `hacer_pmtiles.py`) |
| `ciga/catastro_manzanas/Catastro_CDMX_Manzanas.zip` | Manzanas del Catastro de la Ciudad de México (53 MB), de la liga del anexo I del informe del CIGA-UNAM. Colocarla a mano | `hacer_fondo.py` (fondo del mapa) y revisión de la entrega final |
| `contexto/Inventario de Áreas Verdes 2017.*` | Inventario de Áreas Verdes 2017 de SEDEMA (shapefile, UTF-8). Solo se usan parques, arboledas, alamedas, jardines públicos, vegetación reminiscente, viveros y forestación | `hacer_fondo.py` |
| `contexto/Cuerpos de agua, canales, y tanque regulador.*` | Cuerpos de agua, canales y tanque regulador de SEDEMA (shapefile) | `hacer_fondo.py` |
| `contexto/anp_ava_geometrias.geojson` | Las 66 ANP y AVA oficiales: copia de `data/geometrias.geojson` del proyecto Categorías de protección ambiental (decretos, CONANP y SEDEMA) | `hacer_fondo.py` |
| `patrimoniales/salida_publica.csv` | Copia local de la hoja Salida_Publica del padrón de árboles patrimoniales (nunca la hoja Listado). **No se coloca a mano:** `patrimoniales.py` la descarga en cada corrida de la liga publicada (`PATRIMONIALES_URL` en `02_fuente/rutas.py`) y la guarda aquí; sin internet usa esta copia | `patrimoniales.py` |
| `frentes/frentes_manzanas_verdes.*` | Frentes de manzana INEGI CEU 2020 + SIA. Solo si se quiere recalcular `inegi_fr.npz` | `indicadores_reales.py` (opcional) |
| `colonias/` | `colonias_reforestacion.gpkg` y `alcaldias.geojson`, copiados de MODELO-PRIORIZACION-REFORESTACION | referencia |
| `vialidades/calles.pmtiles` | Teselas de calles (`hacer_pmtiles.py`). No se usan en la página (pendiente 17); se guardan para el proyecto Calles prioritarias (pendiente 18) | ninguno por ahora |

## intermedios/

Salidas de los scripts. `meta.json`, `fr.pkl` e `inegi_fr.npz` vienen de la preparación de colonias y frentes de Calles prioritarias y no se regeneran aquí.

| Archivo | Lo genera | Sirve para |
|---|---|---|
| `meta.json` | preparación de colonias y frentes (Calles prioritarias) | colonias, alcaldías y nombres de calles |
| `fr.pkl`, `inegi_fr.npz` | frentes de manzana INEGI 2020 | calle de cada árbol e indicadores |
| `inv.pkl` | `leer_inventario.py` | inventario en formato rápido |
| `inventario_meta.json` | `inventario.py` | conteos por colonia y alcaldía |
| `patrimoniales.json` | `patrimoniales.py` | árboles patrimoniales |
| `temperatura.json`, `lst_wri_2023_2025.tif` | `temperatura.py` (WRI) | calor del suelo |
| `meta_g.b64`, `calles.b64` | `construir_datos.py` | datos que `armar.py` mete en la página (estos dos sí van a GitHub) |
