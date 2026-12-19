"""Adaptador de datos normalizados a la estructura visual original de SIMDEV DIGITAL.
No conecta a Neon ni modifica datos. El proveedor debe entregar valores oficiales
por participante y periodo, previamente consolidados y autorizados.
"""
import pandas as pd

# Posición original (base cero) -> ID oficial de actividad.
ACTIVIDADES = {25:98,26:99,27:100,28:101,29:105,30:108,31:109,32:113,
 33:1,34:12,35:13,36:14,37:15,38:16,39:17,40:18,41:19,42:20,43:21,44:22,
 46:23,47:64,48:26,49:27,50:28,51:29,52:30,53:31,54:32,55:33,56:34,57:35,58:36,
 59:86,60:37,61:39,62:40,63:41,64:43,65:65,66:66,67:67,68:68,69:69,
 72:72,73:73,74:74,75:75,76:76,77:77,78:78,79:79,80:80,81:81,82:82,83:83,84:84,85:85}
METAS = {'2.1.2.5.1':23,'2.1.2.5.2':64,'2.1.2.5.3':26,'2.1.2.5.5':27}
PADRON = {2:'ambito',3:'supervisor',4:'especialista_poscosecha',6:'extensionista',7:'tecnico',
 8:'departamento',9:'provincia',10:'distrito',11:'comunidad',15:'nombre',
 19:'superficie_crecimiento',20:'superficie_produccion',21:'superficie_total',24:'hectareas_asistidas'}

def adaptar(padron, valores, encabezados, escala_porcentaje):
    """Valores: participante_id, actividad_id, valor; una fila por clave.
    escala_porcentaje: 100 si origen 0..100, 1 si origen 0..1.
    Los ausentes permanecen nulos; no se inventan mediciones.
    """
    if len(encabezados)!=87 or encabezados[15]!='PARTICIPANTE':
        raise ValueError('Encabezados incompatibles')
    if escala_porcentaje not in (1,100): raise ValueError('Escala no validada')
    p=pd.DataFrame(padron); v=pd.DataFrame(valores,columns=['participante_id','actividad_id','valor'])
    if p.empty: return pd.DataFrame(columns=encabezados)
    if p.participante_id.duplicated().any(): raise ValueError('Padrón duplicado')
    if v.duplicated(['participante_id','actividad_id']).any(): raise ValueError('Valores no consolidados')
    p=p.set_index('participante_id'); v=v.pivot(index='participante_id',columns='actividad_id',values='valor').reindex(p.index)
    out=pd.DataFrame(index=p.index,columns=range(87))
    for i,k in PADRON.items():
        if k in p: out[i]=p[k]
    for i,k in ACTIVIDADES.items():
        if k in v:
            out[i]=pd.to_numeric(v[k],errors='raise')
            if 79<=i<=85: out[i]=out[i]/escala_porcentaje
    out.columns=encabezados
    return out.reset_index(drop=True)
