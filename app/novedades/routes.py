from flask import Blueprint, abort, render_template
from ..models import Novedad

novedades_bp = Blueprint("novedades", __name__, url_prefix="/novedades")

DEPORTES_TEPALCATE = [
    {
        "slug": "futbol",
        "nombre": "Futbol",
        "horario": "Lunes a viernes, 16:00 a 18:00 hrs",
        "categorias": "Femenil y varonil",
        "descripcion": "Entrenamientos formativos y competitivos en cancha de Deportivo El Tepalcate.",
    },
    {
        "slug": "karate",
        "nombre": "Karate",
        "horario": "Lunes, miércoles y viernes, 16:00 a 18:00 hrs",
        "categorias": "Infantil y juvenil",
        "descripcion": "Disciplina, técnica de golpeo y defensa personal impartida en la unidad.",
    },
    {
        "slug": "taekwondo",
        "nombre": "Taekwondo",
        "horario": "Martes y jueves, 16:00 a 18:00 hrs",
        "categorias": "Todas las categorías",
        "descripcion": "Trabajo de coordinación, pateo y acondicionamiento físico.",
    },
    {
        "slug": "kick-boxing",
        "nombre": "Kick Boxing",
        "horario": "Lunes a viernes, 17:00 a 19:00 hrs",
        "categorias": "Juvenil y adultos",
        "descripcion": "Acondicionamiento de alta intensidad y técnica de combate.",
    },
    {
        "slug": "sanda",
        "nombre": "Sanda",
        "horario": "Martes y jueves, 17:00 a 19:00 hrs",
        "categorias": "Juvenil y adultos",
        "descripcion": "Arte marcial chino enfocado en técnica, equilibrio y resistencia.",
    },
    {
        "slug": "voleibol",
        "nombre": "Voleibol",
        "horario": "Lunes, miércoles y viernes, 16:00 a 18:00 hrs",
        "categorias": "Rama femenil y varonil",
        "descripcion": "Fundamentos de recepción, remate, bloqueo y juego en equipo.",
    },
    {
        "slug": "gimnasia",
        "nombre": "Gimnasia",
        "horario": "Lunes a viernes, 15:30 a 17:30 hrs",
        "categorias": "Infantil y juvenil",
        "descripcion": "Desarrollo motriz, flexibilidad, fuerza y control corporal.",
    },
    {
        "slug": "atletismo",
        "nombre": "Atletismo",
        "horario": "Lunes a viernes, 16:00 a 18:30 hrs",
        "categorias": "Infantil, juvenil y libre",
        "descripcion": "Pruebas de pista, velocidad, resistencia y preparación física general.",
    },
    {
        "slug": "basquetbol",
        "nombre": "Basquetbol",
        "horario": "Martes y jueves, 16:00 a 18:00 hrs",
        "categorias": "Femenil y varonil",
        "descripcion": "Bote, tiro, táctica ofensiva y defensiva en cancha.",
    },
    {
        "slug": "baile-fitness",
        "nombre": "Baile Fitness",
        "horario": "Lunes, miércoles y viernes, 09:00 a 10:30 hrs",
        "categorias": "Público en general",
        "descripcion": "Activación física a ritmo de baile para mejorar condición y energía.",
    },
    {
        "slug": "wushu-taichi",
        "nombre": "Wushu / Taichi",
        "horario": "Martes y jueves, 08:30 a 10:00 hrs",
        "categorias": "Todas las edades",
        "descripcion": "Movimientos fluidos, respiración, postura y bienestar integral.",
    },
    {
        "slug": "tocho-bandera",
        "nombre": "Tocho Bandera",
        "horario": "Miércoles y viernes, 16:30 a 18:30 hrs",
        "categorias": "Juvenil y mixto",
        "descripcion": "Jugadas rápidas, agilidad y trabajo en equipo sin contacto brusco.",
    },
    {
        "slug": "luchas-asociadas",
        "nombre": "Luchas Asociadas",
        "horario": "Lunes a viernes, 16:00 a 18:00 hrs",
        "categorias": "Infantil y juvenil",
        "descripcion": "Fuerza funcional, técnica de derribe y control en colchoneta.",
    },
    {
        "slug": "basquetbol-sobre-ruedas",
        "nombre": "Basquetbol Sobre Ruedas",
        "horario": "Sábados, 10:00 a 12:00 hrs",
        "categorias": "Inclusivo / categorías mixtas",
        "descripcion": "Práctica inclusiva y deportiva en Deportivo El Tepalcate.",
    },
]

SECCIONES_DERECHA_NOVEDADES = [
    {
        "slug": "actividades-y-eventos",
        "nombre": "Actividades y eventos",
        "subtitulo": "Horarios, convocatorias y encuentros de Deportivo El Tepalcate",
        "descripcion": "Consulta las jornadas deportivas, exhibiciones y actividades vigentes en las instalaciones de Deportivo El Tepalcate.",
    },
    {
        "slug": "avisos-importantes",
        "nombre": "Avisos importantes",
        "subtitulo": "Comunicados, lineamientos y recordatorios generales",
        "descripcion": "Mantente al tanto de los avisos operativos, requisitos de inscripción y recomendaciones para asistir a la unidad.",
    },
    {
        "slug": "participacion-comunitaria",
        "nombre": "Participación comunitaria",
        "subtitulo": "Espacios abiertos y actividades para toda la comunidad",
        "descripcion": "Revisa las dinámicas comunitarias y espacios disponibles para fomentar la convivencia y la activación física en Chimalhuacán.",
    },
]


@novedades_bp.route("/")
def index_novedades():
    publicaciones = Novedad.query.order_by(Novedad.fecha_creacion.desc()).all()
    publicaciones_carrusel = []
    for pub in publicaciones:
        publicaciones_carrusel.append(
            {
                "id": pub.id,
                "titulo": pub.titulo or "Novedad",
                "contenido": pub.contenido or "",
                "imagen_nombre": pub.imagen_nombre or "",
                "archivo_pdf_nombre": pub.archivo_pdf_nombre or "",
                "autor_nombre": pub.autor_nombre or "",
                "url_detalle": f"/novedades/{pub.id}",
            }
        )
    return render_template(
        "sesion/novedades.html",
        deportes=DEPORTES_TEPALCATE,
        secciones_derecha=SECCIONES_DERECHA_NOVEDADES,
        publicaciones=publicaciones,
        publicaciones_carrusel=publicaciones_carrusel,
    )


@novedades_bp.route("/<int:novedad_id>")
def detalle_novedad(novedad_id):
    publicacion = Novedad.query.get(novedad_id)
    if not publicacion:
        abort(404)
    return render_template(
        "sesion/novedad_detalle.html",
        deportes=DEPORTES_TEPALCATE,
        secciones_derecha=SECCIONES_DERECHA_NOVEDADES,
        publicacion=publicacion,
    )