import base64
import hashlib
import json
import os
import time
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from flask import request, jsonify
from simdev_auth_632 import validar, error


def b64(data):
    return base64.b64encode(data).decode('ascii')


def emitir(usuario, dispositivo, privada, ahora):
    raw = json.dumps({'schema':'simdev-digital-lease-1', 'aud':'com.simdev.digital2027',
        'sub':str(usuario['usuario_id']), 'rol_id':usuario['rol_id'],
        'vs':usuario['version_sesion'], 'device_sha256':hashlib.sha256(dispositivo).hexdigest(),
        'iat':ahora, 'exp':ahora+604800}, separators=(',', ':'), sort_keys=True).encode('utf-8')
    return {'payload':b64(raw), 'signature':b64(privada.sign(raw,ec.ECDSA(hashes.SHA256())))}


def registrar_offline_auth(app):
    @app.post('/auth/v1/offline')
    def offline_auth():
        perfil,status = validar()
        if status != 200:
            return error(status)
        if request.content_length is None or request.content_length > 4096:
            return error(400)
        body = request.get_json(silent=True)
        try:
            dispositivo = base64.b64decode(body['device_public_key'], validate=True)
            pub = serialization.load_der_public_key(dispositivo)
            if not isinstance(pub,ec.EllipticCurvePublicKey) or not isinstance(pub.curve,ec.SECP256R1):
                return error(400)
            dispositivo = pub.public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
        except (ValueError,TypeError,KeyError):
            return error(400)
        try:
            privada = serialization.load_der_private_key(base64.b64decode(os.environ['SIMDEV_OFFLINE_PRIVATE_KEY'],validate=True),password=None)
            if not isinstance(privada,ec.EllipticCurvePrivateKey) or not isinstance(privada.curve,ec.SECP256R1):
                return error(503)
            return jsonify(emitir(perfil['usuario'],dispositivo,privada,int(time.time())))
        except Exception as exc:
            app.logger.warning('Emision offline fallida: %s',type(exc).__name__)
            return error(503)
