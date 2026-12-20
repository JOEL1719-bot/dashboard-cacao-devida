from flask import jsonify

VERSION = {
    "versionCode": 18,
    "versionName": "1.0.17",
    "downloadUrl": "https://github.com/JOEL1719-bot/dashboard-cacao-devida/releases/download/v1.0.17/SIMDEV_DIGITAL_V1.0.17.apk",
    "sha256": "EA00CF2D30C53298FDAD18891D53DB715B4B80E75182CE00320B00F8413EB72D",
    "size": 738984
}

def registrar_actualizador(app):
    @app.get("/app/actualizacion")
    def version_digital():
        respuesta = jsonify(VERSION)
        respuesta.headers["Cache-Control"] = "no-store"
        return respuesta
