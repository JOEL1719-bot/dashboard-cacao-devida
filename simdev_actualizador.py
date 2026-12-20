from flask import jsonify

VERSION = {
    "versionCode": 16,
    "versionName": "1.0.15",
    "downloadUrl": "https://github.com/JOEL1719-bot/dashboard-cacao-devida/releases/download/v1.0.15/SIMDEV_DIGITAL_V1.0.15.apk",
    "sha256": "E7C39E1E4D361D4080119741831A00150115BF51BE6DF55C614B4C6108D4791B",
    "size": 734888
}

def registrar_actualizador(app):
    @app.get("/app/actualizacion")
    def version_digital():
        respuesta = jsonify(VERSION)
        respuesta.headers["Cache-Control"] = "no-store"
        return respuesta
