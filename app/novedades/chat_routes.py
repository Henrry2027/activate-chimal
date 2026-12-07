from flask import Blueprint, jsonify, request

chat_bp = Blueprint("chat_ia", __name__)


def _responder_cecyt_ia(mensaje: str) -> str:
    texto = (mensaje or "").strip().lower()
    if not texto:
        return "Escribe una pregunta sobre Deportivo El Tepalcate, disciplinas, horarios o inscripciones."

    if any(saludo in texto for saludo in ("hola", "buenas", "que tal", "qué tal", "hey")):
        return (
            "¡Hola! Soy Cecyto IA de Activate + Chimal. Puedo orientarte sobre deportes "
            "de Deportivo El Tepalcate, horarios, categorías, convocatorias e inscripciones."
        )

    if any(pal in texto for pal in ("deporte", "deportes", "disciplina", "disciplinas", "taller")):
        return (
            "En Deportivo El Tepalcate puedes consultar las disciplinas vigentes y sus "
            "categorías y horarios desde el panel desplegable de Deportes en Novedades, "
            "o revisar convocatorias activas en la cartelera."
        )

    if any(pal in texto for pal in ("inscri", "requisito", "pdf", "registro", "formato")):
        return (
            "Para inscribirte o revisar requisitos, abre el anuncio correspondiente en "
            "Novedades; si la convocatoria incluye formato o PDF de inscripciones, ahí "
            "encontrarás el enlace para abrirlo o descargarlo."
        )

    if any(pal in texto for pal in ("horario", "horarios", "hora", "dias", "días")):
        return (
            "Los horarios varían según cada disciplina y categoría. Abre la sección "
            "Deportes en Novedades y selecciona una disciplina para ver su horario detallado."
        )

    if any(pal in texto for pal in ("personal", "publicar", "cartelera", "novedad", "novedades")):
        return (
            "Las publicaciones de Novedades se gestionan desde el Panel de Personal "
            "(módulo Cartelera de novedades), donde se puede publicar descripción, "
            "imagen opcional y archivo o PDF de inscripciones."
        )

    return (
        "Estoy aquí para ayudarte con Activate + Chimal y Deportivo El Tepalcate. "
        "Puedes preguntarme por deportes, horarios, inscripciones, convocatorias o novedades."
    )


@chat_bp.post("/api/chat-ia")
def api_chat_ia():
    payload = request.get_json(silent=True) or {}
    mensaje = str(payload.get("mensaje") or "").strip()
    if not mensaje:
        return jsonify({"error": "Escribe un mensaje para consultar a Cecyto IA."}), 400

    respuesta = _responder_cecyt_ia(mensaje)
    return jsonify({"respuesta": respuesta})