import os
import uuid
from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from ..auth.auth import (
    activar_sesion_personal,
    correo_valido,
    fecha_nacimiento_valida,
    telefono_valido,
)
from ..extensions import db
from ..models import Novedad, Personal

personal_bp = Blueprint("personal", __name__, url_prefix="/personal")

EXTENSIONES_IMAGEN = {"png", "jpg", "jpeg", "webp", "gif"}
EXTENSIONES_PDF_ARCHIVO = {"pdf", "doc", "docx"}
MAX_TAMANO_IMAGEN_BYTES = 5 * 1024 * 1024
MAX_TAMANO_PDF_BYTES = 10 * 1024 * 1024


def _extension_valida(nombre_archivo: str, permitidas: set[str]) -> bool:
    if not nombre_archivo or "." not in nombre_archivo:
        return False
    return nombre_archivo.rsplit(".", 1)[1].lower() in permitidas


def _guardar_archivo_unico(
    archivo,
    permitidas: set[str],
    subcarpetas: tuple[str, ...],
    prefijo: str,
    max_bytes: int,
) -> str | None:
    if not archivo or not archivo.filename:
        return None
    ext = archivo.filename.rsplit(".", 1)[1].lower() if "." in archivo.filename else ""
    if not _extension_valida(archivo.filename, permitidas):
        return None

    archivo.stream.seek(0, os.SEEK_END)
    tamano = archivo.stream.tell()
    archivo.stream.seek(0)
    if tamano <= 0 or tamano > max_bytes:
        return None

    carpeta_destino = os.path.join(current_app.static_folder, *subcarpetas)
    os.makedirs(carpeta_destino, exist_ok=True)

    nombre_unico = f"{prefijo}_{uuid.uuid4().hex}.{ext}"
    nombre_seguro = secure_filename(nombre_unico)
    if not nombre_seguro:
        return None

    ruta_destino = os.path.join(carpeta_destino, nombre_seguro)
    archivo.save(ruta_destino)
    return nombre_seguro


def _eliminar_archivo_si_existe(*subcarpetas: str) -> None:
    ruta = os.path.join(current_app.static_folder, *subcarpetas)
    if os.path.exists(ruta):
        try:
            os.remove(ruta)
        except OSError:
            pass


def _guardar_foto_personal(archivo) -> str | None:
    return _guardar_archivo_unico(
        archivo,
        EXTENSIONES_IMAGEN,
        ("img", "personal"),
        "per",
        MAX_TAMANO_IMAGEN_BYTES,
    )


def _guardar_imagen_novedad(archivo) -> str | None:
    return _guardar_archivo_unico(
        archivo,
        EXTENSIONES_IMAGEN,
        ("uploads", "novedades", "imagenes"),
        "nov_img",
        MAX_TAMANO_IMAGEN_BYTES,
    )


def _guardar_pdf_novedad(archivo) -> str | None:
    return _guardar_archivo_unico(
        archivo,
        EXTENSIONES_PDF_ARCHIVO,
        ("uploads", "novedades", "pdfs"),
        "nov_doc",
        MAX_TAMANO_PDF_BYTES,
    )


def _obtener_personal_autenticado() -> Personal | None:
    if session.get("rol_activo") != "personal" or not session.get("personal_autenticado"):
        return None
    personal_id = session.get("personal_id")
    if not personal_id:
        return None
    personal_obj = db.session.get(Personal, personal_id)
    if not personal_obj or not personal_obj.activo:
        return None
    return personal_obj


@personal_bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        modo_acceso = (
            request.form.get("modo") or request.form.get("modo_acceso") or "login"
        ).strip().lower()
        if modo_acceso not in {"crear", "login"}:
            flash("No se pudo procesar la solicitud. Intenta nuevamente.", "error")
            return redirect(url_for("personal.index"))

        correo = (request.form.get("correo") or "").strip().lower()
        password = (request.form.get("password") or "").strip()

        if modo_acceso == "login":
            if not correo or not password:
                flash(
                    "Ingresa tu correo electrónico y contraseña de personal para continuar.",
                    "error",
                )
                return redirect(url_for("personal.index"))

            if not correo_valido(correo):
                flash("Ingresa un correo electrónico válido.", "error")
                return redirect(url_for("personal.index"))

            personal_bd = Personal.query.filter_by(correo=correo).first()
            if (
                not personal_bd
                or not personal_bd.password_hash
                or not check_password_hash(personal_bd.password_hash, password)
            ):
                flash("Correo o contraseña de personal incorrectos.", "error")
                return redirect(url_for("personal.index"))

            if not personal_bd.activo:
                flash("Esta cuenta de personal se encuentra inactiva.", "error")
                return redirect(url_for("personal.index"))

            activar_sesion_personal(personal_bd)
            flash("Sesión de personal iniciada.", "success")
            return redirect(url_for("personal.index"))

        # Modo CREAR / REGISTRAR DATOS
        nombre = (request.form.get("nombre") or "").strip()[:80]
        apellido = (request.form.get("apellido") or "").strip()[:80]
        fecha_raw = (request.form.get("fecha_nacimiento") or "").strip()
        numero = (request.form.get("numero") or "").strip()

        if (
            not nombre
            or not apellido
            or not password
            or not fecha_raw
            or not correo
            or not numero
        ):
            flash(
                "Completa todos los campos obligatorios: nombre, apellido, contraseña, fecha de nacimiento, correo y número.",
                "error",
            )
            return redirect(url_for("personal.index"))

        if len(password) < 6 or len(password) > 128:
            flash("La contraseña debe tener entre 6 y 128 caracteres.", "error")
            return redirect(url_for("personal.index"))

        fecha_ok, fecha_normalizada = fecha_nacimiento_valida(fecha_raw, obligatoria=True)
        if not fecha_ok:
            flash("Ingresa una fecha de nacimiento válida (sin fechas futuras).", "error")
            return redirect(url_for("personal.index"))

        if not correo_valido(correo):
            flash("Ingresa un correo electrónico válido.", "error")
            return redirect(url_for("personal.index"))

        if not telefono_valido(numero):
            flash("Ingresa un número telefónico válido.", "error")
            return redirect(url_for("personal.index"))

        archivo_foto = request.files.get("foto") or request.files.get("foto_personal")
        foto_subida = _guardar_foto_personal(archivo_foto)
        if archivo_foto and archivo_foto.filename and not foto_subida:
            flash(
                "Formato o tamaño de foto no permitido. Usa PNG, JPG, JPEG, WEBP o GIF (máx. 5 MB).",
                "error",
            )
            return redirect(url_for("personal.index"))

        personal_existente = Personal.query.filter_by(correo=correo).first()
        if personal_existente:
            if not personal_existente.password_hash or not check_password_hash(
                personal_existente.password_hash, password
            ):
                if foto_subida:
                    _eliminar_archivo_si_existe("img", "personal", foto_subida)
                flash(
                    "Ya existe una cuenta de personal con ese correo. Ingresa la contraseña actual para actualizarla.",
                    "error",
                )
                return redirect(url_for("personal.index"))
            foto_final = foto_subida or personal_existente.foto_nombre
            personal_existente.nombre = nombre
            personal_existente.apellido = apellido
            personal_existente.fecha_nacimiento = fecha_normalizada
            personal_existente.numero = numero
            personal_existente.foto_nombre = foto_final
            personal_existente.activo = True
            personal_obj = personal_existente
        else:
            foto_final = foto_subida
            hash_pwd = generate_password_hash(password)
            personal_obj = Personal(
                nombre=nombre,
                apellido=apellido,
                fecha_nacimiento=fecha_normalizada,
                correo=correo,
                numero=numero,
                password_hash=hash_pwd,
                foto_nombre=foto_final,
                cargo="Personal Operativo",
                activo=True,
            )
            db.session.add(personal_obj)

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            if foto_subida:
                _eliminar_archivo_si_existe("img", "personal", foto_subida)
            flash("No se pudo guardar el registro de personal.", "error")
            return redirect(url_for("personal.index"))

        activar_sesion_personal(personal_obj)
        flash(f"Registro completado para {nombre} {apellido}.", "success")
        return redirect(url_for("personal.index"))

    if session.get("rol_activo") == "usuario" and session.get("usuario_autenticado"):
        flash(
            "Estás navegando como Usuario. Esta sección es exclusiva para cuentas de Personal.",
            "warning",
        )
        return redirect(url_for("novedades.index_novedades"))

    personal_actual = _obtener_personal_autenticado()
    if not personal_actual:
        return render_template("personal/index.html")

    novedades_recientes = Novedad.query.order_by(Novedad.fecha_creacion.desc()).all()
    return render_template("sesion/personal.html", novedades=novedades_recientes)


@personal_bp.route("/cartelera-novedades", methods=["POST"])
def publicar_cartelera_novedades():
    personal_actual = _obtener_personal_autenticado()
    if not personal_actual:
        flash("Inicia sesión como personal para publicar en la cartelera.", "error")
        return redirect(url_for("personal.index"))

    titulo = (request.form.get("titulo") or "Aviso / Convocatoria").strip()[:160]
    descripcion = (request.form.get("descripcion") or "").strip()[:4000]

    if not descripcion:
        flash(
            "La descripción es obligatoria para publicar en Cartelera de novedades.",
            "error",
        )
        return redirect(url_for("personal.index") + "#cartelera-novedades")

    archivo_imagen = request.files.get("imagen")
    imagen_guardada = None
    if archivo_imagen and archivo_imagen.filename:
        imagen_guardada = _guardar_imagen_novedad(archivo_imagen)
        if not imagen_guardada:
            flash(
                "Formato o tamaño de imagen no permitido. Usa PNG, JPG, JPEG, WEBP o GIF (máx. 5 MB).",
                "error",
            )
            return redirect(url_for("personal.index") + "#cartelera-novedades")

    archivo_pdf = request.files.get("archivo_pdf")
    pdf_guardado = None
    if archivo_pdf and archivo_pdf.filename:
        pdf_guardado = _guardar_pdf_novedad(archivo_pdf)
        if not pdf_guardado:
            if imagen_guardada:
                _eliminar_archivo_si_existe("uploads", "novedades", "imagenes", imagen_guardada)
            flash(
                "Formato o tamaño de archivo no permitido. Usa PDF, DOC o DOCX (máx. 10 MB).",
                "error",
            )
            return redirect(url_for("personal.index") + "#cartelera-novedades")

    autor = (
        f"{personal_actual.nombre} {personal_actual.apellido}".strip()
        or personal_actual.correo
        or "Personal"
    )

    nueva_novedad = Novedad(
        titulo=titulo or "Aviso / Convocatoria",
        contenido=descripcion,
        imagen_nombre=imagen_guardada,
        archivo_pdf_nombre=pdf_guardado,
        autor_nombre=autor,
    )
    db.session.add(nueva_novedad)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        if imagen_guardada:
            _eliminar_archivo_si_existe("uploads", "novedades", "imagenes", imagen_guardada)
        if pdf_guardado:
            _eliminar_archivo_si_existe("uploads", "novedades", "pdfs", pdf_guardado)
        flash("No se pudo guardar la publicación en la cartelera.", "error")
        return redirect(url_for("personal.index") + "#cartelera-novedades")

    flash("Publicación agregada a la Cartelera de novedades.", "success")
    return redirect(url_for("novedades.index_novedades"))