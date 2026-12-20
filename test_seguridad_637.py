import unittest
from unittest.mock import patch
import simdev_auth_632 as auth
import simdev_web_auth_637 as web
from api_simdev import app

class Seguridad(unittest.TestCase):
    def test_roles(self):
        for rol in range(1,8):
            d={'estado':'AUTENTICADO','usuario':{'rol_id':rol,'usuario_id':'prueba','version_sesion':1,'cambiar_password':False}}
            self.assertEqual(auth.permitido(d),rol<=4)
            self.assertEqual(web.permitido(d),rol<=4)
            with patch.object(auth,'campo',return_value=(d,200)):
                r=app.test_client().get('/auth/v1/me',headers={'Authorization':'Bearer '+('x'*40)})
                self.assertEqual(r.status_code,200 if rol<=4 else 403)
            d['usuario']['cambiar_password']=True
            self.assertFalse(auth.permitido(d)); self.assertFalse(web.permitido(d))
    def test_revocacion(self):
        with patch.object(auth,'campo',return_value=(None,401)):
            for ruta in ['/auth/v1/me','/sync/v1/periodo?anio=2026&mes=11']:
                self.assertEqual(app.test_client().get(ruta,headers={'Authorization':'Bearer '+('x'*40)}).status_code,401)
    def test_ruta_retirada(self):
        self.assertEqual(app.test_client().get('/actualizacion').status_code,410)

if __name__=='__main__': unittest.main(verbosity=2)
