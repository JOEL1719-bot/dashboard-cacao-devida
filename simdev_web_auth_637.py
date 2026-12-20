import requests
CAMPO = 'https://simdev-campo-2027-api.onrender.com'

def permitido(data):
    u = data.get('usuario') if isinstance(data, dict) else None
    return (isinstance(u,dict) and data.get('estado')=='AUTENTICADO'
            and type(u.get('rol_id')) is int and u['rol_id'] in (1,2,3,4)
            and u.get('cambiar_password') is False and bool(u.get('usuario_id'))
            and type(u.get('version_sesion')) is int)

def consultar(method,path,**kwargs):
    try:
        r=requests.request(method,CAMPO+path,timeout=(10,90),allow_redirects=False,**kwargs)
        if r.status_code!=200: return None,r.status_code
        d=r.json()
        return (d,200) if isinstance(d,dict) else (None,503)
    except (requests.RequestException,ValueError):
        return None,503

def limpiar(st):
    for k in list(st.session_state): del st.session_state[k]

def exigir_sesion(st):
    token=st.session_state.get('_digital_token')
    if token:
        d,status=consultar('GET','/auth/me',headers={'Authorization':'Bearer '+token})
        if status==200 and permitido(d):
            if st.sidebar.button('Cerrar Sesión',key='_digital_logout'):
                limpiar(st); st.rerun()
            return
        limpiar(st)
        st.warning('Sesión no autorizada o servicio no disponible. Ingrese nuevamente.')
    st.title('SIMDEV DIGITAL | INICIAR SESIÓN')
    with st.form('_digital_login',clear_on_submit=True):
        u=st.text_input('Usuario Institucional')
        p=st.text_input('Contraseña',type='password')
        enviar=st.form_submit_button('Ingresar')
    if enviar:
        if not 1<=len(u)<=150 or not 1<=len(p.encode('utf-8'))<=72:
            st.error('Credenciales inválidas.')
        else:
            d,status=consultar('POST','/auth/login',json={'usuario':u,'password':p})
            if status==200 and permitido(d) and isinstance(d.get('access_token'),str) and d['access_token']:
                st.session_state['_digital_token']=d['access_token']
                st.rerun()
            st.error('Acceso no autorizado o servicio no disponible.')
    st.stop()
