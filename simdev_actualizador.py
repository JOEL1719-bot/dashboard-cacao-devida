from flask import jsonify

VERSION = {
    "versionCode": 20,
    "versionName": "1.0.19",
    "downloadUrl": "https://github.com/JOEL1719-bot/dashboard-cacao-devida/releases/download/v1.0.19/SIMDEV_DIGITAL_V1.0.19.apk",
    "sha256": "58B9D572BCE6B1CA2C87D42DE8CC6883FBC305E2F93E30C6C2441C96DBDBDEB8",
    "size": 738984
}

def registrar_actualizador(app):
    @app.get("/app/actualizacion")
    def version_digital():
        respuesta = jsonify(VERSION)
        respuesta.headers["Cache-Control"] = "no-store"
        return respuesta
