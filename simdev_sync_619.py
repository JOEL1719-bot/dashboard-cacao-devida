import os, hmac, gzip, hashlib
import pandas as pd
from flask import request, Response
from simdev_digital_cliente import consultar
from simdev_digital_adaptador import adaptar
from simdev_offline import paquete

ENCABEZADOS=[f'campo_{i}' for i in range(87)]
ENCABEZADOS[15]='PARTICIPANTE'
ENCABEZADOS[11]='COMUNIDAD'
ENCABEZADOS[62]='c). Elaboración de Reporte de Producción 2026'

# Indicadores derivados exclusivamente de Hoja 1, sin publicar filas individuales.
MAPA_INDICADORES = {'atp': 33, 'poda_mantenimiento': 41, 'mip_prod': 39, 'aplic_biofert': 43, 'abonamiento': 35, 'crecimiento': 19, 'produccion_ha': 20, 'poda_formacion': 36, 'mip_crec': 37, 'abon_fructificacion': 40, 'abon_boton': 42, 'abon_floracion': 44, 'mant_biofermentos': 46, 'compost_producido_kg': 49, 'biofermentos_producidos_l': 47, 'biofertilizantes_aplicados_l': 48, 'acodos': 67, 'humato_l': 72, 'sulfopotasico_l': 73, 'cobre_quelatado_l': 74, 'fosfito_potasio_l': 75, 'foliar_cbz_l': 76, 'foliar_pk_l': 77, 'foliar_completo_l': 78, 'dolomita': 65, 'cal_agricola': 66, 'asist_poscosecha': 59, 'modulos_poscosecha': 60, 'analisis_granos': 64, 'estimado': 61, 'reporte': 62, 'escoba': 82, 'carmenta': 84, 'moniliasis': 81, 'chinche': 85, 'pudricion': 83, 'sanos': 79, 'enfermos': 80, 'ctg': 32, 'eca': 28, 'parcela': 29, 'modulos': 30, 'dias': 31, 'hectareas': 21, 'comite_fitosanitario': 26, 'reuniones_actas': 25, 'metodologias_documento': 27, 'crecimiento_base': 19, 'produccion_base': 20}

def agrupar_indicadores(base):
 if base.shape[1] != 87 or 'PARTICIPANTE' not in base.columns or base.columns[62] != 'c). Elaboración de Reporte de Producción 2026':
  raise ValueError('Estructura de Hoja 1 incompatible')
 base=base.loc[base['PARTICIPANTE'].notna() & base['PARTICIPANTE'].astype(str).str.strip().ne('')].copy()
 if base.empty: raise ValueError('Base sin participantes')
 campos={'ambito':2,'comunidad':11,'supervisor':3,'extensionista':6,'tecnico':7}
 datos=pd.DataFrame({k:base.iloc[:,i].fillna('').astype(str).str.strip() for k,i in campos.items()})
 datos['participantes']=1
 agg={'participantes':'sum'}
 for k,i in MAPA_INDICADORES.items():
  v=pd.to_numeric(base.iloc[:,i],errors='coerce')
  for suf,serie,op in [('_sum',v,'sum'),('_count',v.notna().astype(int),'sum'),('_min',v,'min')]:
   datos[k+suf]=serie; agg[k+suf]=op
  if k in ('parcela','modulos','dias'):
   datos[k+'_nonempty']=(v>0).astype(int); agg[k+'_nonempty']='sum'
   datos[k+'_nonempty_sum']=datos[k+'_nonempty']; agg[k+'_nonempty_sum']='sum'
 return datos.groupby(list(campos),dropna=False,sort=False).agg(agg).reset_index().fillna(0)


def registrar_sync(app):
 @app.get('/sync/v1/periodo')
 def sync_periodo():
  token=os.environ.get('SIMDEV_SYNC_TOKEN','')
  key=os.environ.get('SIMDEV_DIGITAL_KEY','')
  url=os.environ.get('SIMDEV_API_URL','')
  if len(token)<32 or not key or url.rstrip('/')!='https://simdev-campo-2027-api.onrender.com':
   return {'error':'Sin configurar'},503
  if not hmac.compare_digest(request.headers.get('Authorization','').encode(),('Bearer '+token).encode()):
   return {'error':'No autorizado'},401
  try:
   anio=int(request.args['anio']); mes=int(request.args['mes'])
   if not 2026<=anio<=2100 or not 0<=mes<=12: raise ValueError()
  except (KeyError,ValueError):
   return {'error':'Periodo invalido'},400
  try:
   try:
    r=consultar(key,anio,mes or None,url=url)
   except RuntimeError as exc:
    if not mes or str(exc)!='Consulta SIMDEV no disponible (HTTP 404)': raise
    r={'padron':[],'valores':[],'metas':[],'comunales':[],'escala_porcentaje':100}
   b=adaptar(r['padron'],r['valores'],ENCABEZADOS,r['escala_porcentaje'])
   g=agrupar_indicadores(b) if not b.empty else pd.DataFrame()
   m={int(x['actividad_id']):float(x['meta']) for x in r['metas'] if x.get('meta') is not None}
   raw=paquete(b,MAPA_INDICADORES,g,r,anio,mes or None,m)
   data=gzip.compress(raw,compresslevel=6)
   return Response(data,mimetype='application/gzip',headers={'Cache-Control':'no-store','X-SIMDEV-SHA256':hashlib.sha256(data).hexdigest()})
  except Exception as exc:
   app.logger.warning('SYNC periodo fallido: %s',type(exc).__name__)
   return {'error':'Consulta no disponible'},503
