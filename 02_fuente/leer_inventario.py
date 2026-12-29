"""Paso 1. Lee el inventario de arbolado del CIGA-UNAM (GeoPackage dentro de un .zip) y lo guarda en formato rápido para los demás scripts.
Entrada: 00_insumos/arbolado/total.gpkg.zip  ->  Salida: 00_insumos/intermedios/inv.pkl
Un GeoPackage es una base SQLite: se descomprime en una carpeta temporal (1.3 GB), se lee y la carpeta se quita sola."""
import shutil, sqlite3, tempfile, zipfile
from contextlib import closing
from pathlib import Path
import pandas as pd
from rutas import ARBOLADO_ZIP, INV_PKL, exigir

exigir(ARBOLADO_ZIP)
CAPA = 'arbolado_cdmx'
# nombre en la capa -> nombre que usan los demás scripts
COLS = {'id': 'fid', 'idc': 'idc', 'uuid': 'uuid', 'lat': 'lat', 'lng': 'lng', 'registro': 'registro', 'cve_alcaldia': 'alcaldia', 'cve_uga': 'uga',
        'pano_id': 'pano_id', 'panorama_date': 'pano_date', 'panorama_url': 'pano_url', 'excluir': 'excluir'}
with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(ARBOLADO_ZIP) as z:
    capas = [n for n in z.namelist() if n.lower().endswith('.gpkg') and not n.startswith('__MACOSX')]
    if len(capas) != 1: raise SystemExit(f'Se esperaba un GeoPackage en {ARBOLADO_ZIP.name} y hay {len(capas)}')
    gpkg = Path(tmp) / 'inventario.gpkg'
    with z.open(capas[0]) as de, open(gpkg, 'wb') as a: shutil.copyfileobj(de, a, 1 << 22)
    with closing(sqlite3.connect(gpkg)) as con:
        df = pd.read_sql(f'SELECT {", ".join(COLS)} FROM {CAPA} ORDER BY idc', con).rename(columns=COLS)
print('archivo', capas[0])
if df.excluir.astype(bool).any(): print('AVISO: el CIGA marcó para excluir', int(df.excluir.astype(bool).sum()), 'registros: no se usan')
df = df[~df.excluir.astype(bool)].drop(columns='excluir').reset_index(drop=True)
if df.idc.duplicated().any() or df.idc.isna().any(): raise SystemExit('Hay claves (idc) repetidas o vacías')
df['pano_date'] = df['pano_date'].fillna('sin fecha').astype(str)
INV_PKL.parent.mkdir(parents=True, exist_ok=True)
df.to_pickle(INV_PKL)
print('registros', len(df), '|', df.registro.value_counts().to_dict())
