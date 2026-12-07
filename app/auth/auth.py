import os
import re
import uuid
from datetime import date
from flask import (
    Blueprint,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from jinja2 import TemplateNotFound
from sqlalchemy import and_, or_
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from app.extensions import db
from app.models import MensajePerfil, Personal, SolicitudPerfil, Usuario

auth_bp = Blueprint("auth", __name__)

EXTENSIONES_IMAGEN = {"png", "jpg", "jpeg", "webp", "gif"}
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MAX_TAMANO_IMAGEN_BYTES = 5 * 1024 * 1024

CAMPOS_CECYTO = (
    "cecyto_skin",
    "cecyto_inferior",
    "cecyto_superior",
    "cecyto_cara",
    "cecyto_cuello",
    "cecyto_sombrero",
)


def correo_valido(correo: str | None) -> bool:
    if not correo or len(correo) > 120:
        return False
    return bool(EMAIL_REGEX.match(correo))


def telefono_valido(numero: str | None) -> bool:
    if not numero or len(numero) > 25:
        return False
    digitos = "".join(ch for ch in numero if ch.isdigit())
    return 7 <= len(digitos) <= 15


def fecha_nacimiento_valida(fecha_str: str | None, obligatoria: bool = False) -> tuple[bool, str]:
    limpia = (fecha_str or "").strip()
    if not limpia:
        return (False, "") if obligatoria else (True, "")

    partes = limpia.split("-")
    if len(partes) != 3:
        return False, ""

    try:
        anio = int(partes[0])
        mes = int(partes[1])
        dia = int(partes[2])
        fecha_obj = date(anio, mes, dia)
    except ValueError:
        return False, ""

    hoy = date.today()
    minima = date(1920, 1, 1)
    if fecha_obj < minima or fecha_obj > hoy:
        return False, ""

    return True, fecha_obj.isoformat()


def _calcular_edad_desde_fecha(fecha_iso: str | None) -> int | None:
    if not fecha_iso:
        return None
    partes = fecha_iso.strip().split("-")
    if len(partes) != 3:
        return None
    try:
        nac = date(int(partes[0]), int(partes[1]), int(partes[2]))
    except ValueError:
        return None
    hoy = date.today()
    return hoy.year - nac.year - ((hoy.month, hoy.day) < (nac.month, nac.day))


def _parsear_numero_opcional(valor_raw, minimo: float, maximo: float) -> tuple[bool, float | None]:
    if valor_raw is None:
        return True, None
    texto = str(valor_raw).strip().replace(",", ".")
    if not texto:
        return True, None
    try:
        num = float(texto)
    except ValueError:
        return False, None
    if num < minimo or num > maximo:
        return False, None
    return True, round(num, 1)


def _imagen_permitida(nombre_archivo: str) -> bool:
    if not nombre_archivo or "." not in nombre_archivo:
        return False
    ext = nombre_archivo.rsplit(".", 1)[1].lower()
    return ext in EXTENSIONES_IMAGEN


def _guardar_foto_personal(archivo) -> str | None:
    if not archivo or not archivo.filename:
        return None
    if not _imagen_permitida(archivo.filename):
        return None

    archivo.stream.seek(0, os.SEEK_END)
    tamano = archivo.stream.tell()
    archivo.stream.seek(0)
    if tamano <= 0 or tamano > MAX_TAMANO_IMAGEN_BYTES:
        return None

    carpeta_personal = os.path.join(current_app.static_folder, "img", "personal")
    os.makedirs(carpeta_personal, exist_ok=True)

    ext = archivo.filename.rsplit(".", 1)[1].lower()
    nombre_unico = f"per_{uuid.uuid4().hex}.{ext}"
    nombre_seguro = secure_filename(nombre_unico)
    if not nombre_seguro:
        return None

    ruta_destino = os.path.join(carpeta_personal, nombre_seguro)
    archivo.save(ruta_destino)
    return nombre_seguro


def _normalizar_foto_personal(valor: str | None) -> str | None:
    if not valor:
        return None
    limpio = valor.strip().replace("\\", "/")
    for prefijo in (
        "/static/img/personal/",
        "static/img/personal/",
        "img/personal/",
        "/static/uploads/personal/",
        "static/uploads/personal/",
        "uploads/personal/",
    ):
        if limpio.startswith(prefijo):
            limpio = limpio[len(prefijo) :]
    return os.path.basename(limpio) or None


def guardar_capas_cecyto_en_sesion(capas_dict: dict) -> None:
    for campo in CAMPOS_CECYTO:
        valor = (capas_dict.get(campo) or "").strip()
        session[campo] = valor[:255]


def activar_sesion_usuario(usuario_obj: Usuario, capas_fallback: dict | None = None) -> None:
    fallback = capas_fallback or {}
    session.pop("personal_autenticado", None)
    session.pop("personal_id", None)
    session.pop("personal_correo", None)
    session.pop("personal_foto", None)
    session.pop("personal_nombre_completo", None)

    session["usuario_autenticado"] = True
    session["rol_activo"] = "usuario"
    session["usuario_id"] = usuario_obj.id
    session["usuario_nombre"] = (
        f"{usuario_obj.nombre} {usuario_obj.apellido}".strip()
        or usuario_obj.correo
        or usuario_obj.numero
        or "Usuario"
    )
    session["usuario_correo"] = usuario_obj.correo or ""

    capas_guardadas = {
        "cecyto_skin": usuario_obj.cecyto_skin or fallback.get("cecyto_skin", ""),
        "cecyto_inferior": usuario_obj.cecyto_inferior or fallback.get("cecyto_inferior", ""),
        "cecyto_superior": usuario_obj.cecyto_superior or fallback.get("cecyto_superior", ""),
        "cecyto_cara": usuario_obj.cecyto_cara or fallback.get("cecyto_cara", ""),
        "cecyto_cuello": usuario_obj.cecyto_cuello or fallback.get("cecyto_cuello", ""),
        "cecyto_sombrero": usuario_obj.cecyto_sombrero or fallback.get("cecyto_sombrero", ""),
    }
    guardar_capas_cecyto_en_sesion(capas_guardadas)


def activar_sesion_personal(personal_obj: Personal) -> None:
    foto_limpia = _normalizar_foto_personal(personal_obj.foto_nombre)

    session.pop("usuario_autenticado", None)
    session.pop("usuario_id", None)
    session.pop("usuario_nombre", None)
    session.pop("usuario_correo", None)

    session["personal_autenticado"] = True
    session["rol_activo"] = "personal"
    session["personal_id"] = personal_obj.id
    session["personal_nombre_completo"] = (
        f"{personal_obj.nombre} {personal_obj.apellido}".strip() or personal_obj.correo
    )
    session["personal_correo"] = personal_obj.correo
    session["personal_foto"] = (
        url_for("static", filename=f"img/personal/{foto_limpia}") if foto_limpia else ""
    )


def procesar_acceso_usuario(form_data, destino_error: str = "auth.inicio"):
    modo = (
        form_data.get("modo") or form_data.get("modo_acceso") or "crear"
    ).strip().lower()
    if modo not in {"crear", "login"}:
        flash("No se pudo procesar la solicitud. Intenta nuevamente.", "error")
        return redirect(url_for(destino_error))

    nombre = (form_data.get("nombre") or "").strip()[:80]
    apellido = (form_data.get("apellido") or "").strip()[:80]
    fecha_raw = (form_data.get("fecha_nacimiento") or "").strip()
    correo = (form_data.get("correo") or "").strip().lower() or None
    numero = (form_data.get("numero") or "").strip() or None

    peso_ok, peso_val = _parsear_numero_opcional(form_data.get("peso"), 20.0, 350.0)
    estatura_ok, estatura_val = _parsear_numero_opcional(form_data.get("estatura"), 80.0, 260.0)

    cecyto_capas = {
        campo: (form_data.get(campo) or "").strip() for campo in CAMPOS_CECYTO
    }

    if modo == "crear":
        if not nombre or not apellido or not fecha_raw:
            flash("Completa nombre, apellido y fecha de nacimiento.", "error")
            return redirect(url_for(destino_error))

        fecha_ok, fecha_normalizada = fecha_nacimiento_valida(fecha_raw, obligatoria=True)
        if not fecha_ok:
            flash("Ingresa una fecha de nacimiento válida (sin fechas futuras).", "error")
            return redirect(url_for(destino_error))

        if not correo and not numero:
            flash("Ingresa al menos un correo electrónico o un número.", "error")
            return redirect(url_for(destino_error))

        if correo and not correo_valido(correo):
            flash("Ingresa un correo electrónico válido.", "error")
            return redirect(url_for(destino_error))

        if numero and not telefono_valido(numero):
            flash("Ingresa un número telefónico válido.", "error")
            return redirect(url_for(destino_error))

        if not peso_ok:
            flash("Ingresa un peso válido en kg (entre 20 y 350 kg) o déjalo vacío.", "error")
            return redirect(url_for(destino_error))

        if not estatura_ok:
            flash("Ingresa una estatura válida en cm (entre 80 y 260 cm) o déjala vacía.", "error")
            return redirect(url_for(destino_error))

        edad_calc = _calcular_edad_desde_fecha(fecha_normalizada)

        usuario_existente = None
        if correo:
            usuario_existente = Usuario.query.filter_by(correo=correo).first()
        if not usuario_existente and numero:
            usuario_existente = Usuario.query.filter_by(numero=numero).first()

        if usuario_existente:
            usuario_existente.nombre = nombre
            usuario_existente.apellido = apellido
            usuario_existente.fecha_nacimiento = fecha_normalizada
            usuario_existente.edad = edad_calc
            if peso_val is not None:
                usuario_existente.peso = peso_val
            if estatura_val is not None:
                usuario_existente.estatura = estatura_val
            usuario_existente.correo = correo or usuario_existente.correo
            usuario_existente.numero = numero or usuario_existente.numero
            usuario_existente.cecyto_skin = cecyto_capas["cecyto_skin"]
            usuario_existente.cecyto_inferior = cecyto_capas["cecyto_inferior"]
            usuario_existente.cecyto_superior = cecyto_capas["cecyto_superior"]
            usuario_existente.cecyto_cara = cecyto_capas["cecyto_cara"]
            usuario_existente.cecyto_cuello = cecyto_capas["cecyto_cuello"]
            usuario_existente.cecyto_sombrero = cecyto_capas["cecyto_sombrero"]
            usuario_obj = usuario_existente
        else:
            usuario_obj = Usuario(
                nombre=nombre,
                apellido=apellido,
                fecha_nacimiento=fecha_normalizada,
                edad=edad_calc,
                peso=peso_val,
                estatura=estatura_val,
                correo=correo,
                numero=numero,
                rol="usuario",
                cecyto_skin=cecyto_capas["cecyto_skin"],
                cecyto_inferior=cecyto_capas["cecyto_inferior"],
                cecyto_superior=cecyto_capas["cecyto_superior"],
                cecyto_cara=cecyto_capas["cecyto_cara"],
                cecyto_cuello=cecyto_capas["cecyto_cuello"],
                cecyto_sombrero=cecyto_capas["cecyto_sombrero"],
            )
            db.session.add(usuario_obj)

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            flash("No se pudo guardar el perfil de usuario. Intenta de nuevo.", "error")
            return redirect(url_for(destino_error))

        activar_sesion_usuario(usuario_obj, cecyto_capas)
        flash(f"Bienvenido, {session['usuario_nombre']}.", "success")
        return redirect(url_for("novedades.index_novedades"))

    # Modo login: exige que el usuario exista en base de datos
    if not correo and not numero:
        flash(
            "Ingresa tu correo electrónico o número registrado para iniciar sesión.",
            "error",
        )
        return redirect(url_for(destino_error))

    if correo and not correo_valido(correo):
        flash("Ingresa un correo electrónico válido.", "error")
        return redirect(url_for(destino_error))

    if numero and not telefono_valido(numero):
        flash("Ingresa un número telefónico válido.", "error")
        return redirect(url_for(destino_error))

    fecha_ok, fecha_normalizada = fecha_nacimiento_valida(fecha_raw, obligatoria=False)
    if fecha_raw and not fecha_ok:
        flash("Ingresa una fecha de nacimiento válida.", "error")
        return redirect(url_for(destino_error))

    usuario_bd = None
    if correo:
        usuario_bd = Usuario.query.filter_by(correo=correo).first()
    if not usuario_bd and numero:
        usuario_bd = Usuario.query.filter_by(numero=numero).first()

    if not usuario_bd:
        flash(
            "No encontramos una cuenta con esos datos. Registra tu perfil primero.",
            "error",
        )
        return redirect(url_for(destino_error))

    if (
        fecha_normalizada
        and usuario_bd.fecha_nacimiento
        and fecha_normalizada != usuario_bd.fecha_nacimiento
    ):
        flash("La fecha de nacimiento no coincide con el registro.", "error")
        return redirect(url_for(destino_error))

    activar_sesion_usuario(usuario_bd, cecyto_capas)
    flash(f"Bienvenido de nuevo, {session['usuario_nombre']}.", "success")
    return redirect(url_for("novedades.index_novedades"))


@auth_bp.route("/", methods=["GET"])
def inicio():
    try:
        return render_template("index.html")
    except TemplateNotFound:
        return render_template("usuarios/index.html")


@auth_bp.route("/acceso/usuario", methods=["POST"])
def acceso_usuario():
    return procesar_acceso_usuario(request.form, destino_error="auth.inicio")


@auth_bp.route("/acceso/personal", methods=["POST"])
def acceso_personal():
    modo = (
        request.form.get("modo") or request.form.get("modo_acceso") or "login"
    ).strip().lower()
    correo = (request.form.get("correo") or "").strip().lower()
    password = (request.form.get("password") or "").strip()

    if modo == "crear":
        nombre = (request.form.get("nombre") or "").strip()[:80]
        apellido = (request.form.get("apellido") or "").strip()[:80]
        fecha_raw = (request.form.get("fecha_nacimiento") or "").strip()
        numero = (request.form.get("numero") or "").strip()
        archivo_foto = request.files.get("foto") or request.files.get("foto_personal")

        if not nombre or not apellido or not correo or not password or not numero:
            flash(
                "Completa nombre, apellido, correo, contraseña y número del personal.",
                "error",
            )
            return redirect(url_for("personal.index"))

        if len(password) < 6 or len(password) > 128:
            flash("La contraseña debe tener entre 6 y 128 caracteres.", "error")
            return redirect(url_for("personal.index"))

        fecha_ok, fecha_normalizada = fecha_nacimiento_valida(fecha_raw, obligatoria=False)
        if fecha_raw and not fecha_ok:
            flash("Ingresa una fecha de nacimiento válida.", "error")
            return redirect(url_for("personal.index"))

        if not correo_valido(correo):
            flash("Ingresa un correo electrónico válido.", "error")
            return redirect(url_for("personal.index"))

        if not telefono_valido(numero):
            flash("Ingresa un número telefónico válido.", "error")
            return redirect(url_for("personal.index"))

        foto_guardada = _guardar_foto_personal(archivo_foto)
        if archivo_foto and archivo_foto.filename and not foto_guardada:
            flash(
                "Formato o tamaño de foto no permitido. Usa PNG, JPG, JPEG, WEBP o GIF (máx. 5 MB).",
                "error",
            )
            return redirect(url_for("personal.index"))

        existente = Personal.query.filter_by(correo=correo).first()
        if existente:
            if not existente.password_hash or not check_password_hash(
                existente.password_hash, password
            ):
                if foto_guardada:
                    ruta_huerfana = os.path.join(
                        current_app.static_folder, "img", "personal", foto_guardada
                    )
                    if os.path.exists(ruta_huerfana):
                        os.remove(ruta_huerfana)
                flash(
                    "Ya existe una cuenta de personal con ese correo. Ingresa la contraseña actual para actualizarla.",
                    "error",
                )
                return redirect(url_for("personal.index"))
            existente.nombre = nombre
            existente.apellido = apellido
            if fecha_normalizada:
                existente.fecha_nacimiento = fecha_normalizada
            existente.numero = numero
            if foto_guardada:
                existente.foto_nombre = foto_guardada
            existente.activo = True
            personal_obj = existente
        else:
            hash_pwd = generate_password_hash(password)
            personal_obj = Personal(
                nombre=nombre,
                apellido=apellido,
                fecha_nacimiento=fecha_normalizada or None,
                correo=correo,
                numero=numero,
                password_hash=hash_pwd,
                foto_nombre=foto_guardada,
                cargo="Personal Operativo",
                activo=True,
            )
            db.session.add(personal_obj)

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            flash("No se pudo guardar el registro de personal.", "error")
            return redirect(url_for("personal.index"))

        activar_sesion_personal(personal_obj)
        flash("Datos de personal guardados e iniciaste sesión.", "success")
        return redirect(url_for("novedades.index_novedades"))

    # Modo login personal
    if not correo or not password:
        flash(
            "Ingresa tu correo electrónico y contraseña de personal para continuar.",
            "error",
        )
        return redirect(url_for("personal.index"))

    if not correo_valido(correo):
        flash("Ingresa un correo electrónico válido.", "error")
        return redirect(url_for("personal.index"))

    personal_obj = Personal.query.filter_by(correo=correo).first()
    if (
        not personal_obj
        or not personal_obj.password_hash
        or not check_password_hash(personal_obj.password_hash, password)
    ):
        flash("Correo o contraseña de personal incorrectos.", "error")
        return redirect(url_for("personal.index"))

    if not personal_obj.activo:
        flash("Esta cuenta de personal se encuentra inactiva.", "error")
        return redirect(url_for("personal.index"))

    activar_sesion_personal(personal_obj)
    flash(f"Sesión iniciada como {session['personal_nombre_completo']}.", "success")
    return redirect(url_for("novedades.index_novedades"))


@auth_bp.get("/api/perfil")
def obtener_perfil_actual():
    rol = session.get("rol_activo")
    if rol == "personal" and session.get("personal_autenticado") and session.get("personal_id"):
        per_obj = db.session.get(Personal, session.get("personal_id"))
        if not per_obj or not per_obj.activo:
            return jsonify({"error": "Sesión de personal no válida."}), 401
        foto_limpia = _normalizar_foto_personal(per_obj.foto_nombre)
        foto_url = url_for("static", filename=f"img/personal/{foto_limpia}") if foto_limpia else ""
        return jsonify(
            {
                "rol": "personal",
                "nombre": per_obj.nombre or "",
                "apellido": per_obj.apellido or "",
                "nombre_visualizacion": f"{per_obj.nombre} {per_obj.apellido}".strip() or per_obj.correo,
                "correo": per_obj.correo or "",
                "tiene_correo": bool((per_obj.correo or "").strip()),
                "numero": per_obj.numero or "",
                "tiene_numero": bool((per_obj.numero or "").strip()),
                "foto_url": foto_url,
            }
        )

    if rol == "usuario" and session.get("usuario_autenticado") and session.get("usuario_id"):
        usr_obj = db.session.get(Usuario, session.get("usuario_id"))
        if not usr_obj:
            return jsonify({"error": "Sesión de usuario no válida."}), 401
        return jsonify(
            {
                "rol": "usuario",
                "nombre": usr_obj.nombre or "",
                "apellido": usr_obj.apellido or "",
                "nombre_visualizacion": f"{usr_obj.nombre} {usr_obj.apellido}".strip()
                or usr_obj.correo
                or usr_obj.numero
                or "Usuario",
                "correo": usr_obj.correo or "",
                "tiene_correo": bool((usr_obj.correo or "").strip()),
                "numero": usr_obj.numero or "",
                "tiene_numero": bool((usr_obj.numero or "").strip()),
                "privado_usuario": {
                    "peso": usr_obj.peso,
                    "estatura": usr_obj.estatura,
                    "objetivo": usr_obj.objetivo or "",
                },
                "cecyto": {
                    "cecyto_skin": usr_obj.cecyto_skin or session.get("cecyto_skin", ""),
                    "cecyto_inferior": usr_obj.cecyto_inferior or session.get("cecyto_inferior", ""),
                    "cecyto_superior": usr_obj.cecyto_superior or session.get("cecyto_superior", ""),
                    "cecyto_cara": usr_obj.cecyto_cara or session.get("cecyto_cara", ""),
                    "cecyto_cuello": usr_obj.cecyto_cuello or session.get("cecyto_cuello", ""),
                    "cecyto_sombrero": usr_obj.cecyto_sombrero or session.get("cecyto_sombrero", ""),
                },
            }
        )

    return jsonify({"error": "No hay sesión activa."}), 401


@auth_bp.post("/api/perfil/actualizar")
def actualizar_perfil_actual():
    rol = session.get("rol_activo")
    nombre = (request.form.get("nombre") or "").strip()[:80]
    apellido = (request.form.get("apellido") or "").strip()[:80]
    correo_raw = (request.form.get("correo") or "").strip().lower()
    numero_raw = (request.form.get("numero") or "").strip()

    if not nombre:
        return jsonify({"error": "El nombre de visualización es obligatorio."}), 400

    if correo_raw and not correo_valido(correo_raw):
        return jsonify({"error": "Ingresa un correo electrónico válido."}), 400

    if numero_raw and not telefono_valido(numero_raw):
        return jsonify({"error": "Ingresa un número telefónico válido (7 a 15 dígitos)."}), 400

    if rol == "personal" and session.get("personal_autenticado") and session.get("personal_id"):
        per_obj = db.session.get(Personal, session.get("personal_id"))
        if not per_obj or not per_obj.activo:
            return jsonify({"error": "Sesión de personal no válida."}), 401

        if not correo_raw:
            return jsonify({"error": "El correo electrónico del personal es obligatorio."}), 400

        duplicado_correo = (
            Personal.query.filter(Personal.correo == correo_raw, Personal.id != per_obj.id).first()
        )
        if duplicado_correo:
            return jsonify({"error": "Ese correo ya está registrado por otro personal."}), 400

        archivo_foto = request.files.get("foto")
        foto_guardada = None
        if archivo_foto and archivo_foto.filename:
            foto_guardada = _guardar_foto_personal(archivo_foto)
            if not foto_guardada:
                return jsonify(
                    {"error": "Formato o tamaño de imagen no permitido (máx. 5 MB)."}
                ), 400

        per_obj.nombre = nombre
        per_obj.apellido = apellido
        per_obj.correo = correo_raw
        per_obj.numero = numero_raw
        if foto_guardada:
            per_obj.foto_nombre = foto_guardada

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            if foto_guardada:
                ruta_huerfana = os.path.join(
                    current_app.static_folder, "img", "personal", foto_guardada
                )
                if os.path.exists(ruta_huerfana):
                    os.remove(ruta_huerfana)
            return jsonify({"error": "No se pudieron guardar los cambios del perfil."}), 500

        activar_sesion_personal(per_obj)
        return jsonify(
            {
                "ok": True,
                "mensaje": "Perfil de personal actualizado.",
                "rol": "personal",
                "nombre_visualizacion": session["personal_nombre_completo"],
                "correo": per_obj.correo,
                "tiene_correo": True,
                "numero": per_obj.numero or "",
                "tiene_numero": bool((per_obj.numero or "").strip()),
                "foto_url": session.get("personal_foto", ""),
            }
        )

    if rol == "usuario" and session.get("usuario_autenticado") and session.get("usuario_id"):
        usr_obj = db.session.get(Usuario, session.get("usuario_id"))
        if not usr_obj:
            return jsonify({"error": "Sesión de usuario no válida."}), 401

        correo_final = correo_raw or None
        numero_final = numero_raw or None

        if correo_final:
            dup_usr_correo = (
                Usuario.query.filter(Usuario.correo == correo_final, Usuario.id != usr_obj.id).first()
            )
            if dup_usr_correo:
                return jsonify({"error": "Ese correo ya está en uso por otra cuenta."}), 400

        if numero_final:
            dup_usr_num = (
                Usuario.query.filter(Usuario.numero == numero_final, Usuario.id != usr_obj.id).first()
            )
            if dup_usr_num:
                return jsonify({"error": "Ese número ya está en uso por otra cuenta."}), 400

        peso_ok, peso_val = _parsear_numero_opcional(request.form.get("peso"), 20.0, 350.0)
        estatura_ok, estatura_val = _parsear_numero_opcional(request.form.get("estatura"), 80.0, 260.0)
        if not peso_ok:
            return jsonify({"error": "Peso inválido (entre 20 y 350 kg)."}), 400
        if not estatura_ok:
            return jsonify({"error": "Estatura inválida (entre 80 y 260 cm)."}), 400

        capas_actualizadas = {
            campo: (request.form.get(campo) or "").strip()[:255] for campo in CAMPOS_CECYTO
        }

        usr_obj.nombre = nombre
        usr_obj.apellido = apellido
        usr_obj.correo = correo_final
        usr_obj.numero = numero_final
        if "peso" in request.form:
            usr_obj.peso = peso_val
        if "estatura" in request.form:
            usr_obj.estatura = estatura_val
        if "objetivo" in request.form:
            usr_obj.objetivo = (request.form.get("objetivo") or "").strip()[:150] or None
        usr_obj.cecyto_skin = capas_actualizadas["cecyto_skin"]
        usr_obj.cecyto_inferior = capas_actualizadas["cecyto_inferior"]
        usr_obj.cecyto_superior = capas_actualizadas["cecyto_superior"]
        usr_obj.cecyto_cara = capas_actualizadas["cecyto_cara"]
        usr_obj.cecyto_cuello = capas_actualizadas["cecyto_cuello"]
        usr_obj.cecyto_sombrero = capas_actualizadas["cecyto_sombrero"]

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            return jsonify({"error": "No se pudieron guardar los cambios del perfil."}), 500

        activar_sesion_usuario(usr_obj, capas_actualizadas)
        return jsonify(
            {
                "ok": True,
                "mensaje": "Perfil de usuario actualizado.",
                "rol": "usuario",
                "nombre_visualizacion": session["usuario_nombre"],
                "correo": usr_obj.correo or "",
                "tiene_correo": bool((usr_obj.correo or "").strip()),
                "numero": usr_obj.numero or "",
                "tiene_numero": bool((usr_obj.numero or "").strip()),
                "privado_usuario": {
                    "peso": usr_obj.peso,
                    "estatura": usr_obj.estatura,
                    "objetivo": usr_obj.objetivo or "",
                },
                "cecyto": capas_actualizadas,
            }
        )

    return jsonify({"error": "Debes iniciar sesión para editar tu perfil."}), 401


def _sesion_actual_identidad() -> tuple[str | None, int | None, str]:
    rol = session.get("rol_activo")
    if rol == "personal" and session.get("personal_autenticado") and session.get("personal_id"):
        per = db.session.get(Personal, session.get("personal_id"))
        if per and per.activo:
            nombre = f"{per.nombre} {per.apellido}".strip() or per.correo
            return "personal", per.id, nombre
    if rol == "usuario" and session.get("usuario_autenticado") and session.get("usuario_id"):
        usr = db.session.get(Usuario, session.get("usuario_id"))
        if usr:
            nombre = f"{usr.nombre} {usr.apellido}".strip() or usr.correo or usr.numero or "Usuario"
            return "usuario", usr.id, nombre
    return None, None, ""


def _serializar_perfil(rol: str, obj) -> dict:
    # Nunca incluir peso ni estatura en perfiles públicos o de búsqueda
    if rol == "personal":
        foto_limpia = _normalizar_foto_personal(obj.foto_nombre)
        foto_url = url_for("static", filename=f"img/personal/{foto_limpia}") if foto_limpia else ""
        nombre_completo = f"{obj.nombre} {obj.apellido}".strip() or obj.correo
        return {
            "rol": "personal",
            "id": obj.id,
            "nombre": obj.nombre or "",
            "apellido": obj.apellido or "",
            "nombre_completo": nombre_completo,
            "inicial": (nombre_completo[:1] or "P").upper(),
            "correo": obj.correo or "",
            "numero": obj.numero or "",
            "cargo": obj.cargo or "Personal Operativo",
            "foto_url": foto_url,
            "cecyto": {},
        }

    nombre_completo = f"{obj.nombre} {obj.apellido}".strip() or obj.correo or obj.numero or "Usuario"
    return {
        "rol": "usuario",
        "id": obj.id,
        "nombre": obj.nombre or "",
        "apellido": obj.apellido or "",
        "nombre_completo": nombre_completo,
        "inicial": (nombre_completo[:1] or "U").upper(),
        "correo": obj.correo or "",
        "numero": obj.numero or "",
        "cargo": "",
        "foto_url": "",
        "cecyto": {
            "cecyto_skin": obj.cecyto_skin or "",
            "cecyto_inferior": obj.cecyto_inferior or "",
            "cecyto_superior": obj.cecyto_superior or "",
            "cecyto_cara": obj.cecyto_cara or "",
            "cecyto_cuello": obj.cecyto_cuello or "",
            "cecyto_sombrero": obj.cecyto_sombrero or "",
        },
    }


@auth_bp.get("/api/perfiles/buscar")
def buscar_perfiles():
    rol_act, id_act, _ = _sesion_actual_identidad()
    if not rol_act or not id_act:
        return jsonify({"resultados": []}), 401

    q = (request.args.get("q") or "").strip()[:80]
    if not q:
        return jsonify({"resultados": []})

    patron = f"%{q}%"
    resultados = []

    usuarios_match = (
        Usuario.query.filter(
            or_(
                Usuario.nombre.ilike(patron),
                Usuario.apellido.ilike(patron),
                Usuario.correo.ilike(patron),
            )
        )
        .limit(8)
        .all()
    )
    for u in usuarios_match:
        if rol_act == "usuario" and u.id == id_act:
            continue
        item = _serializar_perfil("usuario", u)
        item["subtitulo"] = u.correo or u.numero or "Usuario"
        resultados.append(item)

    personal_match = (
        Personal.query.filter(
            Personal.activo.is_(True),
            or_(
                Personal.nombre.ilike(patron),
                Personal.apellido.ilike(patron),
                Personal.correo.ilike(patron),
                Personal.cargo.ilike(patron),
            ),
        )
        .limit(8)
        .all()
    )
    for p in personal_match:
        if rol_act == "personal" and p.id == id_act:
            continue
        item = _serializar_perfil("personal", p)
        item["subtitulo"] = f"{p.cargo or 'Personal'} · {p.correo}"
        resultados.append(item)

    return jsonify({"resultados": resultados[:10]})


@auth_bp.get("/api/perfiles/<rol_destino>/<int:id_destino>")
def detalle_perfil_objetivo(rol_destino: str, id_destino: int):
    rol_act, id_act, _ = _sesion_actual_identidad()
    if not rol_act or not id_act:
        return jsonify({"error": "No hay sesión activa."}), 401

    rol_limpio = rol_destino.strip().lower()
    if rol_limpio not in {"usuario", "personal"}:
        return jsonify({"error": "Perfil no válido."}), 400

    obj = db.session.get(Personal if rol_limpio == "personal" else Usuario, id_destino)
    if not obj or (rol_limpio == "personal" and not obj.activo):
        return jsonify({"error": "Perfil no encontrado."}), 404

    datos = _serializar_perfil(rol_limpio, obj)

    solicitud_enviada = SolicitudPerfil.query.filter_by(
        origen_rol=rol_act,
        origen_id=id_act,
        destino_rol=rol_limpio,
        destino_id=id_destino,
    ).first()

    solicitud_recibida = SolicitudPerfil.query.filter_by(
        origen_rol=rol_limpio,
        origen_id=id_destino,
        destino_rol=rol_act,
        destino_id=id_act,
    ).first()

    estado_solicitud = "ninguna"
    if solicitud_enviada:
        estado_solicitud = solicitud_enviada.estado
    elif solicitud_recibida:
        estado_solicitud = f"recibida_{solicitud_recibida.estado}"

    conversacion = (
        MensajePerfil.query.filter(
            or_(
                and_(
                    MensajePerfil.remitente_rol == rol_act,
                    MensajePerfil.remitente_id == id_act,
                    MensajePerfil.destinatario_rol == rol_limpio,
                    MensajePerfil.destinatario_id == id_destino,
                ),
                and_(
                    MensajePerfil.remitente_rol == rol_limpio,
                    MensajePerfil.remitente_id == id_destino,
                    MensajePerfil.destinatario_rol == rol_act,
                    MensajePerfil.destinatario_id == id_act,
                ),
            )
        )
        .order_by(MensajePerfil.fecha_creacion.asc())
        .limit(30)
        .all()
    )

    mensajes_lista = [
        {
            "id": m.id,
            "mio": m.remitente_rol == rol_act and m.remitente_id == id_act,
            "contenido": m.contenido,
        }
        for m in conversacion
    ]

    return jsonify(
        {
            "perfil": datos,
            "rol_actual": rol_act,
            "estado_solicitud": estado_solicitud,
            "mensajes": mensajes_lista,
        }
    )


@auth_bp.post("/api/solicitudes/enviar")
def enviar_solicitud_perfil():
    rol_act, id_act, _ = _sesion_actual_identidad()
    if not rol_act or not id_act:
        return jsonify({"error": "No hay sesión activa."}), 401

    payload = request.get_json(silent=True) or request.form
    destino_rol = (payload.get("destino_rol") or "").strip().lower()
    try:
        destino_id = int(payload.get("destino_id") or 0)
    except (ValueError, TypeError):
        destino_id = 0

    if destino_rol not in {"usuario", "personal"} or destino_id <= 0:
        return jsonify({"error": "Destino de solicitud inválido."}), 400

    if destino_rol == rol_act and destino_id == id_act:
        return jsonify({"error": "No puedes enviarte solicitud a ti mismo."}), 400

    obj_destino = db.session.get(Personal if destino_rol == "personal" else Usuario, destino_id)
    if not obj_destino or (destino_rol == "personal" and not obj_destino.activo):
        return jsonify({"error": "El perfil destino no existe."}), 404

    existente = SolicitudPerfil.query.filter_by(
        origen_rol=rol_act,
        origen_id=id_act,
        destino_rol=destino_rol,
        destino_id=destino_id,
    ).first()

    if existente:
        if existente.estado == "rechazada":
            existente.estado = "pendiente"
            db.session.commit()
        return jsonify({"ok": True, "estado": existente.estado, "mensaje": "Solicitud enviada."})

    nueva = SolicitudPerfil(
        origen_rol=rol_act,
        origen_id=id_act,
        destino_rol=destino_rol,
        destino_id=destino_id,
        estado="pendiente",
    )
    db.session.add(nueva)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "No se pudo enviar la solicitud."}), 500

    return jsonify({"ok": True, "estado": "pendiente", "mensaje": "Solicitud enviada."})


@auth_bp.get("/api/notificaciones")
def listar_notificaciones():
    rol_act, id_act, _ = _sesion_actual_identidad()
    if not rol_act or not id_act:
        return jsonify({"solicitudes": [], "mensajes": [], "total": 0}), 401

    pendientes = (
        SolicitudPerfil.query.filter_by(
            destino_rol=rol_act,
            destino_id=id_act,
            estado="pendiente",
        )
        .order_by(SolicitudPerfil.fecha_creacion.desc())
        .all()
    )

    solicitudes_data = []
    for sol in pendientes:
        origen_obj = db.session.get(
            Personal if sol.origen_rol == "personal" else Usuario,
            sol.origen_id,
        )
        if not origen_obj:
            continue
        info = _serializar_perfil(sol.origen_rol, origen_obj)
        solicitudes_data.append(
            {
                "id": sol.id,
                "origen_rol": sol.origen_rol,
                "origen_id": sol.origen_id,
                "nombre_completo": info["nombre_completo"],
                "rol_etiqueta": "Personal" if sol.origen_rol == "personal" else "Usuario",
            }
        )

    mensajes_recibidos = (
        MensajePerfil.query.filter_by(
            destinatario_rol=rol_act,
            destinatario_id=id_act,
        )
        .order_by(MensajePerfil.fecha_creacion.desc())
        .limit(15)
        .all()
    )

    mensajes_data = []
    for m in mensajes_recibidos:
        rem_obj = db.session.get(
            Personal if m.remitente_rol == "personal" else Usuario,
            m.remitente_id,
        )
        rem_info = _serializar_perfil(m.remitente_rol, rem_obj) if rem_obj else {
            "nombre_completo": "Perfil"
        }
        mensajes_data.append(
            {
                "id": m.id,
                "remitente_rol": m.remitente_rol,
                "remitente_id": m.remitente_id,
                "remitente_nombre": rem_info["nombre_completo"],
                "contenido": m.contenido,
            }
        )

    return jsonify(
        {
            "solicitudes": solicitudes_data,
            "mensajes": mensajes_data,
            "total": len(solicitudes_data) + sum(1 for m in mensajes_recibidos if not m.leido),
        }
    )


@auth_bp.post("/api/solicitudes/<int:solicitud_id>/responder")
def responder_solicitud(solicitud_id: int):
    rol_act, id_act, _ = _sesion_actual_identidad()
    if not rol_act or not id_act:
        return jsonify({"error": "No hay sesión activa."}), 401

    payload = request.get_json(silent=True) or request.form
    accion = (payload.get("accion") or "").strip().lower()
    if accion not in {"aceptar", "rechazar"}:
        return jsonify({"error": "Acción no válida."}), 400

    sol = db.session.get(SolicitudPerfil, solicitud_id)
    if not sol or sol.destino_rol != rol_act or sol.destino_id != id_act:
        return jsonify({"error": "Solicitud no encontrada."}), 404

    sol.estado = "aceptada" if accion == "aceptar" else "rechazada"
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "No se pudo actualizar la solicitud."}), 500

    return jsonify(
        {
            "ok": True,
            "estado": sol.estado,
            "mensaje": "Solicitud aceptada." if accion == "aceptar" else "Solicitud rechazada.",
        }
    )


@auth_bp.post("/api/mensajes/enviar")
def enviar_mensaje_perfil():
    rol_act, id_act, _ = _sesion_actual_identidad()
    if not rol_act or not id_act:
        return jsonify({"error": "No hay sesión activa."}), 401

    payload = request.get_json(silent=True) or request.form
    destino_rol = (payload.get("destino_rol") or "").strip().lower()
    try:
        destino_id = int(payload.get("destino_id") or 0)
    except (ValueError, TypeError):
        destino_id = 0
    contenido = (payload.get("contenido") or "").strip()[:1000]

    if destino_rol not in {"usuario", "personal"} or destino_id <= 0 or not contenido:
        return jsonify({"error": "Escribe un mensaje válido."}), 400

    obj_destino = db.session.get(Personal if destino_rol == "personal" else Usuario, destino_id)
    if not obj_destino or (destino_rol == "personal" and not obj_destino.activo):
        return jsonify({"error": "El destinatario no existe."}), 404

    msg = MensajePerfil(
        remitente_rol=rol_act,
        remitente_id=id_act,
        destinatario_rol=destino_rol,
        destinatario_id=destino_id,
        contenido=contenido,
        leido=False,
    )
    db.session.add(msg)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "No se pudo enviar el mensaje."}), 500

    return jsonify({"ok": True, "id": msg.id, "contenido": msg.contenido, "mio": True})


@auth_bp.route("/cerrar-sesion", methods=["GET", "POST"])
def cerrar_sesion():
    session.clear()
    flash("Has cerrado sesión.", "success")
    return redirect("/")