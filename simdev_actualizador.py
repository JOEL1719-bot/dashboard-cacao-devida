from flask import jsonify

def registrar_actualizador(app):
    @app.get("/app/actualizacion")
    def version_digital():
        respuesta = jsonify(
            versionCode=16,
            versionName="1.0.15"
        )
        respuesta.headers["Cache-Control"] = "no-store"
        return respuesta
