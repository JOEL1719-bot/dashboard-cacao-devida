import requests
from flask import request, jsonify

CAMPO = 'https://simdev-campo-2027-api.onrender.com'
ROLES = {1, 2, 3, 4}

def error(status):
    return jsonify(error={400:'Solicitud invalida',401:'Sesion invalida o vencida',403:'Acceso no autorizado',429:'Acceso temporalmente bloqueado',503:'Autenticacion no disponible'}.get(status,'Autenticacion no disponible')), status

def campo(method, path, **kwargs):
    try:
        r = requests.request(method, CAMPO + path, timeout=(10,90), allow_redirects=False, **kwargs)
        if r.status_code != 200:
            return None, r.status_code if r.status_code in (400,401,403,429) else 503
        data = r.json()
        if not isinstance(data,dict): return None,503
        return data,200
    except (requests.RequestException, ValueError):
        return None,503

def permitido(data):
    u = data.get('usuario')
    return (data.get('estado') == 'AUTENTICADO' and isinstance(u,dict)
            and type(u.get('rol_id')) is int and u['rol_id'] in ROLES
            and u.get('cambiar_password') is False and bool(u.get('usuario_id'))
            and type(u.get('version_sesion')) is int)

def validar():
    auth = request.headers.get('Authorization','')
    if not auth.startswith('Bearer ') or not 20 <= len(auth) <= 8192:
        return None,401
    data,status = campo('GET','/auth/me',headers={'Authorization':auth})
    if status != 200: return None,status
    if not permitido(data): return None,403
    return data,200

def registrar_auth(app):
    @app.after_request
    def no_cache(response):
        if request.path.startswith(('/auth/v1/','/sync/v1/')):
            response.headers['Cache-Control']='no-store'
        return response

    @app.post('/auth/v1/login')
    def digital_login():
        if request.content_length is None or request.content_length > 4096: return error(400)
        body=request.get_json(silent=True)
        if not isinstance(body,dict): return error(400)
        u,p=body.get('usuario'),body.get('password')
        if not isinstance(u,str) or not isinstance(p,str) or not 1<=len(u)<=150 or not 1<=len(p.encode('utf-8'))<=72: return error(400)
        data,status=campo('POST','/auth/login',json={'usuario':u,'password':p})
        if status!=200: return error(status)
        if not permitido(data): return error(403)
        token=data.get('access_token')
        if not isinstance(token,str) or not token: return error(503)
        perfil,status=campo('GET','/auth/me',headers={'Authorization':'Bearer '+token})
        if status!=200: return error(status)
        if not permitido(perfil): return error(403)
        return jsonify(estado='AUTENTICADO',access_token=token,token_type='bearer',expires_in=data.get('expires_in'),usuario=perfil['usuario'])

    @app.get('/auth/v1/me')
    def digital_me():
        data,status=validar()
        return jsonify(data) if status==200 else error(status)
