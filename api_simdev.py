import os, hmac, json, secrets, hashlib, urllib.request, threading, time
from io import BytesIO
import pandas as pd
from flask import Flask, request, Response
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
app = Flask(__name__)
MAPA = {'atp': 33, 'poda_mantenimiento': 41, 'mip_prod': 39, 'aplic_biofert': 43, 'abonamiento': 35, 'crecimiento': 19, 'produccion_ha': 20, 'poda_formacion': 36, 'mip_crec': 37, 'abon_fructificacion': 40, 'abon_boton': 42, 'abon_floracion': 44, 'mant_biofermentos': 46, 'compost_producido_kg': 49, 'biofermentos_producidos_l': 47, 'biofertilizantes_aplicados_l': 48, 'acodos': 67, 'humato_l': 72, 'sulfopotasico_l': 73, 'cobre_quelatado_l': 74, 'fosfito_potasio_l': 75, 'foliar_cbz_l': 76, 'foliar_pk_l': 77, 'foliar_completo_l': 78, 'dolomita': 65, 'cal_agricola': 66, 'asist_poscosecha': 59, 'modulos_poscosecha': 60, 'analisis_granos': 64, 'estimado': 61, 'reporte': 62, 'escoba': 82, 'carmenta': 84, 'moniliasis': 81, 'chinche': 85, 'pudricion': 83, 'sanos': 79, 'enfermos': 80, 'ctg': 32, 'eca': 28, 'parcela': 29, 'modulos': 30, 'dias': 31, 'hectareas': 21, 'comite_fitosanitario': 26, 'reuniones_actas': 25, 'metodologias_documento': 27, 'crecimiento_base': 19, 'produccion_base': 20}
HEADERS = ['N°', 'ALMACEN', 'AMBITO', 'SUPERVISOR', 'ESPECIALISTA POSCOSECHA', 'EXTENSIONISTA AMBIENTAL', 'EXTENSIONISTA', 'TECNICO', 'DEPARTAMENTO', 'PROVINCIA', 'DISTRITO', 'COMUNIDAD', 'APPATERNO', 'APMATERNO', 'NOMBRE', 'PARTICIPANTE', 'MASCULINO', 'FEMENINO', 'TOTAL DE FAMILIA', 'CREC', 'PROD. CACAO', 'TOTAL', 'Familias Asistidas (Extensión Agraria) ', 'Hectáreas en Mantenimiento (b)', 'Hectáreas Asistidas (a+b) ', 'Reuniones de motivación y socialización con autoridades comunales (actas)', 'Conformación de comités fitosanitarios', 'Organización de las metodologías para el servicio de extensión (Documento)', 'Escuela de campo para agricultores (Eca)', 'Instalación y manejo de parcela demostrativas', 'Implementación de módulos demostrativos de innovación', 'Días de campo', 'Capacitación Técnica Grupal', 'Visitas Técnicas Personalizadas', 'Asistencia Técnica en el Mantenimiento de Áreas en Crecimiento (16.5 ha)', 'a). Abonamiento', 'b). Poda de Formación', 'c). Manejo de Plagas y enfermedades ', 'Asistencia Técnica en el Mantenimiento de áreas en producción  (3856.5 ha)', 'a). Manejo de Plagas y enfermedades ', 'b). Abonamiento al inicio del Llenado de Grano (FRUCTIFICACION)', 'c). Poda de Mantenimiento', 'd). Abonamiento al inicio del botón Floral (BOTON FLORAL)', 'e). Aplicación de Biofermentos y bioestimulantes', 'f). Abonamiento al inicio de floración (FLORACION)', 'Asistencia Técnica en producción de Abonos Orgánicos (biofertilizantes y compost)', ' a). Mantenimiento de Módulo de Biofertlizantes familiares.', 'b) Producción de Biofermentos (Litros)', 'c). Biofertilizantes aplicados (Litros)', 'd). Producción de compost (kg)', 'Asistencia técnica para la gestión de plagas a través del mapeo mensual', 'Total de frutos', 'Total de frutos sanos', 'Total de frutos enfermos', 'Moniliasis', 'Escoba de bruja', 'Pudrición parda', 'Carmenta', 'Chinche', 'Asistencia Técnica en el Mejoramiento de las prácticas de Cosecha y Post cosecha', 'a). Mantenimiento de Módulos de Post Cosecha Instalados (2016-2020) (579)', 'b). Elaboración de Reporte de estimado de producción', 'c). Elaboración de Reporte de Producción 2026', 'd). Precio promedio de venta de un kilo de cacao (S/)', 'f). Elaboración del reporte de análisis físico de granos', 'Aplicación de Dolomita (kg)', 'Aplicación de cal agricola', 'N° Acodos aereos realizados', 'Edad del cultivo', 'Participantes con análisis de suelo', 'Hectáreas adicionales de cacao (Ha)', 'Edad del participante (Años)', 'HUMATO DE POTASIO (Litros)', 'CALDO SULFOPOTASICO (Litros)', 'COBRE QUELATADO (Litros)', 'FOSFITO DE POTASIO (Litros)', 'FOLIAR CALCIO BORO ZINC (Litros)', 'FOLIAR PK (Litros)', 'FOLIAR COMPLETO (Litros)', 'Total de frutos sanos (%)', 'Total de frutos enfermos (%)', 'Moniliasis (%)', 'Escoba de bruja (%)', 'Pudrición parda (%)', 'Carmenta (%)', 'Chinche (%)', 'MINIMO PORCENTAJE']
lock = threading.Lock()
cache = {}
def convert(raw):
    with pd.ExcelFile(BytesIO(raw)) as book:
        base = pd.read_excel(book, sheet_name=0)
        metas = {}
        if 'METAS' in book.sheet_names:
            tabla = pd.read_excel(book, sheet_name='METAS', dtype={'CODIGO':str})
            claves = {'2.1.2.5.1':'mant_biofermentos', '2.1.2.5.2':'biofermentos_producidos_l', '2.1.2.5.3':'biofertilizantes_aplicados_l', '2.1.2.5.5':'compost_producido_kg'}
            if {'CODIGO','META_ANUAL'}.issubset(tabla.columns):
                for codigo, valor in zip(tabla['CODIGO'], pd.to_numeric(tabla['META_ANUAL'], errors='coerce')):
                    clave = claves.get(str(codigo).strip())
                    if clave and pd.notna(valor) and 0 < valor < float('inf'):
                        metas[clave] = float(valor)
    if list(base.columns) != HEADERS: raise ValueError('Estructura incompatible')
    base = base.loc[base.PARTICIPANTE.notna() & base.PARTICIPANTE.astype(str).str.strip().ne('')].copy()
    if base.empty: raise ValueError('Base vacia')
    fields = {'ambito':2,'comunidad':11,'supervisor':3,'extensionista':6,'tecnico':7}
    d = pd.DataFrame({k:base.iloc[:,i].fillna('').astype(str).str.strip() for k,i in fields.items()})
    d['participantes']=1
    agg={'participantes':'sum'}
    for k,i in MAPA.items():
        v=pd.to_numeric(base.iloc[:,i],errors='coerce')
        for suffix,series,op in [('_sum',v,'sum'),('_count',v.notna().astype(int),'sum'),('_min',v,'min')]:
            d[k+suffix]=series; agg[k+suffix]=op
        if k in ('parcela','modulos','dias'):
            for suffix in ('_nonempty','_nonempty_sum'):
                d[k+suffix]=(v>0).astype(int); agg[k+suffix]='sum'
    public=d.groupby(list(fields),dropna=False,sort=False).agg(agg).reset_index().fillna(0)
    d['nombre']=base.PARTICIPANTE.astype(str).str.strip()
    period=os.environ.get('SIMDEV_PERIODO','NOVIEMBRE 2026')
    def encode(frame): return json.dumps({'periodo':period,'metas':metas,'rows':json.loads(frame.fillna(0).to_json(orient='records',force_ascii=False))},ensure_ascii=False,allow_nan=False).encode()
    return encode(public),encode(d)
def fetch():
    with lock:
        if cache and time.monotonic()-cache['time']<60: return cache['data']
        req=urllib.request.Request('https://api.github.com/repos/JOEL1719-bot/devida-cacao-privado/contents/dash.xlsx',headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'Accept':'application/vnd.github.raw+json','User-Agent':'SIMDEV-API','X-GitHub-Api-Version':'2022-11-28'})
        with urllib.request.urlopen(req,timeout=30) as r: raw=r.read(20000001)
        if len(raw)>20000000: raise ValueError('Archivo demasiado grande')
        data=convert(raw); cache.update(time=time.monotonic(),data=data); return data
@app.get('/')
def health(): return {'status':'ok'}
@app.get('/actualizacion')
def update():
    password=os.environ.get('SIMDEV_PASSWORD','')
    token=os.environ.get('SIMDEV_ACCESS_TOKEN','')
    if not password or not token: return {'error':'Servicio sin configurar'},503
    if not hmac.compare_digest(request.headers.get('Authorization','').encode(),('Bearer '+token).encode()): return {'error':'No autorizado'},401
    try:
        public,private=fetch()
        salt=secrets.token_bytes(16); iv=secrets.token_bytes(12)
        key=hashlib.pbkdf2_hmac('sha256',password.encode(),salt,600000,32)
        encrypted=b'SDV5'+salt+iv+AESGCM(key).encrypt(iv,private,None)
        import base64
        return Response(json.dumps({'publico':json.loads(public),'privado':base64.b64encode(encrypted).decode()}),mimetype='application/json',headers={'Cache-Control':'no-store'})
    except Exception:
        return {'error':'No se pudo generar la actualizacion'},503

from simdev_sync_619 import registrar_sync
registrar_sync(app)
