"""Cliente de consulta. Requiere publicar el endpoint de consolidación antes de usarlo."""
import requests

URL = 'http://127.0.0.1:8001'

def consultar(token, anio, mes=None, *, session=None, url=URL):
    if not token or not isinstance(anio, int) or anio < 2026:
        raise ValueError('Sesión o año inválido')
    if mes is not None and (not isinstance(mes, int) or not 1 <= mes <= 12):
        raise ValueError('Mes inválido')
    params = {'anio': anio}
    if mes is not None:
        params['mes'] = mes
    cliente = session or requests
    r = cliente.get(url.rstrip('/') + '/web/digital/consulta', params=params,
                    headers={'X-SIMDEV-DIGITAL-KEY': token, 'Accept': 'application/json'},
                    timeout=(10, 90), allow_redirects=False)
    if r.status_code != 200:
        raise RuntimeError(f'Consulta SIMDEV no disponible (HTTP {r.status_code})')
    data = r.json()
    if not isinstance(data, dict) or data.get('anio') != anio or data.get('mes') != mes:
        raise ValueError('Periodo de respuesta incompatible')
    for key in ('padron', 'valores', 'metas'):
        if not isinstance(data.get(key), list):
            raise ValueError('Respuesta incompleta: ' + key)
    if data.get('escala_porcentaje') not in (1, 100):
        raise ValueError('Escala de porcentajes no validada')
    return data
