import json
from datetime import datetime, timezone
import pandas as pd

def paquete(base, mapa, agrupado, respuesta, anio, mes, metas_id):
    campos={'ambito':2,'comunidad':11,'supervisor':3,'extensionista':6,'tecnico':7,'nombre':15}
    filas=pd.DataFrame({k:base.iloc[:,i].fillna('').astype(str).str.strip() for k,i in campos.items()})
    for k,i in mapa.items(): filas[k]=pd.to_numeric(base.iloc[:,i],errors='coerce')
    filas=filas[filas.nombre.ne('')]
    return json.dumps({'schema':'simdev-offline-1','anio':anio,'mes':mes,'fecha':datetime.now(timezone.utc).isoformat(),'filas':json.loads(filas.to_json(orient='records',force_ascii=False)),'grupos':json.loads(agrupado.to_json(orient='records',force_ascii=False)),'metas':metas_id,'comunales':respuesta.get('comunales',[])},ensure_ascii=False,allow_nan=False,default=float).encode('utf-8')


def paquete_anual(anio, obtener):
    periodos=[json.loads(obtener(m)) for m in [None,*range(1,13)]]
    return json.dumps({'schema':'simdev-anual-2','anio':anio,'periodos':periodos},ensure_ascii=False,allow_nan=False).encode('utf-8')
