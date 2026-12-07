from datetime import datetime, time, timedelta, timezone
from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for
from ..auth.auth import _parsear_numero_opcional, procesar_acceso_usuario
from ..extensions import db
from ..models import Actividad, Usuario

usuarios_bp = Blueprint("usuarios", __name__, url_prefix="/usuarios")


def _calcular_racha_y_progreso(actividades: list[Actividad]) -> dict:
    dias_activos = set()
    total_minutos = 0.0
    total_km = 0.0

    for act in actividades:
        if act.duracion_min:
            total_minutos += float(act.duracion_min)
        if act.distancia_km:
            total_km += float(act.distancia_km)
        if act.fecha_registro:
            dias_activos.add(act.fecha_registro.date())

    hoy = datetime.now(timezone.utc).date()
    racha_actual = 0
    cursor = hoy if hoy in dias_activos else hoy - timedelta(days=1)
    while cursor in dias_activos:
        racha_actual += 1
        cursor -= timedelta(days=1)

    misiones = [
        {
            "titulo": "Primer paso en la pista",
            "descripcion": "Registra al menos 1 actividad deportiva en Deportivo El Tepalcate.",
            "progreso_texto": f"{min(len(actividades), 1)} / 1 actividad",
            "completada": len(actividades) >= 1,
        },
        {
            "titulo": "Constancia de 3 días",
            "descripcion": "Acumula 3 días distintos con actividad registrada.",
            "progreso_texto": f"{min(len(dias_activos), 3)} / 3 días",
            "completada": len(dias_activos) >= 3,
        },
        {
            "titulo": "60 minutos activos",
            "descripcion": "Suma al menos 60 minutos totales de actividad.",
            "progreso_texto": f"{min(round(total_minutos, 1), 60.0)} / 60.0 min",
            "completada": total_minutos >= 60.0,
        },
    ]

    return {
        "racha_actual": racha_actual,
        "dias_activos": len(dias_activos),
        "total_actividades": len(actividades),
        "total_minutos": round(total_minutos, 1),
        "total_km": round(total_km, 2),
        "misiones": misiones,
        "logros_desbloqueados": sum(1 for m in misiones if m["completada"]),
    }


def _obtener_actividades_y_resumen(usuario_id: int) -> tuple[list[Actividad], dict]:
    actividades = (
        Actividad.query.filter_by(usuario_id=usuario_id)
        .order_by(Actividad.fecha_registro.desc(), Actividad.id.desc())
        .limit(50)
        .all()
    )
    return actividades, _calcular_racha_y_progreso(actividades)


@usuarios_bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        return procesar_acceso_usuario(request.form, destino_error="auth.inicio")

    usuario_actual = None
    actividades = []
    resumen = _calcular_racha_y_progreso([])

    if session.get("usuario_autenticado") and session.get("rol_activo") == "usuario":
        usuario_actual = db.session.get(Usuario, session.get("usuario_id"))
        if usuario_actual:
            actividades, resumen = _obtener_actividades_y_resumen(usuario_actual.id)

    return render_template(
        "usuarios/index.html",
        usuario_actual=usuario_actual,
        actividades=actividades,
        resumen=resumen,
    )


@usuarios_bp.post("/informacion-fisica")
def actualizar_informacion_fisica():
    if not session.get("usuario_autenticado") or session.get("rol_activo") != "usuario":
        flash("Debes iniciar sesión como usuario para editar tu información física.", "error")
        return redirect(url_for("auth.inicio"))

    usuario_obj = db.session.get(Usuario, session.get("usuario_id"))
    if not usuario_obj:
        flash("Usuario no encontrado.", "error")
        return redirect(url_for("auth.inicio"))

    peso_ok, peso_val = _parsear_numero_opcional(request.form.get("peso"), 20.0, 350.0)
    estatura_ok, estatura_val = _parsear_numero_opcional(request.form.get("estatura"), 80.0, 260.0)
    objetivo_val = (request.form.get("objetivo") or "").strip()[:150] or None

    if not peso_ok:
        flash("Ingresa un peso válido en kg (entre 20 y 350 kg) o déjalo vacío.", "error")
        return redirect(url_for("usuarios.index"))

    if not estatura_ok:
        flash("Ingresa una estatura válida en cm (entre 80 y 260 cm) o déjala vacía.", "error")
        return redirect(url_for("usuarios.index"))

    usuario_obj.peso = peso_val
    usuario_obj.estatura = estatura_val
    usuario_obj.objetivo = objetivo_val

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash("No se pudo guardar tu información física.", "error")
        return redirect(url_for("usuarios.index"))

    flash("Tu información física privada se actualizó correctamente.", "success")
    return redirect(url_for("usuarios.index"))


@usuarios_bp.get("/actividades")
def listar_actividades():
    if not session.get("usuario_autenticado") or session.get("rol_activo") != "usuario":
        return jsonify({"error": "Debes iniciar sesión como usuario."}), 401

    usuario_id = session.get("usuario_id")
    actividades, resumen = _obtener_actividades_y_resumen(usuario_id)
    return jsonify(
        {
            "resumen": resumen,
            "actividades": [
                {
                    "id": act.id,
                    "disciplina": act.disciplina,
                    "duracion_min": act.duracion_min,
                    "distancia_km": act.distancia_km,
                    "calorias_estimadas": act.calorias_estimadas,
                    "notas": act.notas or "",
                    "fecha_registro": act.fecha_registro.isoformat() if act.fecha_registro else "",
                }
                for act in actividades
            ],
        }
    )


@usuarios_bp.post("/actividades")
def registrar_actividad():
    es_json = request.is_json
    if not session.get("usuario_autenticado") or session.get("rol_activo") != "usuario":
        if es_json:
            return jsonify({"error": "Debes iniciar sesión como usuario."}), 401
        flash("Debes iniciar sesión como usuario para registrar actividades.", "error")
        return redirect(url_for("auth.inicio"))

    usuario_obj = db.session.get(Usuario, session.get("usuario_id"))
    if not usuario_obj:
        if es_json:
            return jsonify({"error": "Usuario no encontrado."}), 404
        flash("Usuario no encontrado.", "error")
        return redirect(url_for("auth.inicio"))

    payload = request.get_json(silent=True) or request.form
    disciplina = (payload.get("disciplina") or "").strip()[:120]
    notas = (payload.get("notas") or "").strip()[:1000]
    fecha_str = (payload.get("fecha") or "").strip()

    if not disciplina:
        if es_json:
            return jsonify({"error": "Selecciona o escribe una disciplina."}), 400
        flash("Selecciona o escribe una disciplina.", "error")
        return redirect(url_for("usuarios.index"))

    try:
        duracion_raw = payload.get("duracion_min")
        duracion_min = float(duracion_raw) if duracion_raw not in (None, "") else None
        if duracion_min is not None and (duracion_min <= 0 or duracion_min > 600):
            raise ValueError("Duración fuera de rango")
    except (ValueError, TypeError):
        if es_json:
            return jsonify({"error": "Ingresa una duración válida en minutos (1 a 600)."}), 400
        flash("Ingresa una duración válida en minutos (1 a 600).", "error")
        return redirect(url_for("usuarios.index"))

    try:
        distancia_raw = payload.get("distancia_km")
        distancia_km = float(distancia_raw) if distancia_raw not in (None, "") else None
        if distancia_km is not None and (distancia_km < 0 or distancia_km > 200):
            raise ValueError("Distancia fuera de rango")
    except (ValueError, TypeError):
        if es_json:
            return jsonify({"error": "Distancia inválida."}), 400
        flash("Distancia inválida.", "error")
        return redirect(url_for("usuarios.index"))

    fecha_registro = datetime.now(timezone.utc)
    if fecha_str:
        try:
            fecha_parseada = datetime.strptime(fecha_str, "%Y-%m-%d").date()
            if fecha_parseada > fecha_registro.date():
                if es_json:
                    return jsonify({"error": "La fecha de actividad no puede ser futura."}), 400
                flash("La fecha de actividad no puede ser futura.", "error")
                return redirect(url_for("usuarios.index"))
            fecha_registro = datetime.combine(fecha_parseada, time(12, 0), tzinfo=timezone.utc)
        except ValueError:
            if es_json:
                return jsonify({"error": "Fecha inválida."}), 400
            flash("Fecha inválida.", "error")
            return redirect(url_for("usuarios.index"))

    peso_ref = usuario_obj.peso if (usuario_obj.peso and usuario_obj.peso > 0) else 70.0
    calorias_estimadas = (
        round(5.0 * peso_ref * (duracion_min / 60.0), 1)
        if duracion_min and duracion_min > 0
        else None
    )

    nueva_act = Actividad(
        usuario_id=usuario_obj.id,
        disciplina=disciplina,
        duracion_min=duracion_min,
        distancia_km=distancia_km,
        calorias_estimadas=calorias_estimadas,
        notas=notas or None,
        fecha_registro=fecha_registro,
    )
    db.session.add(nueva_act)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        if es_json:
            return jsonify({"error": "No se pudo guardar la actividad."}), 500
        flash("No se pudo guardar la actividad.", "error")
        return redirect(url_for("usuarios.index"))

    if not es_json:
        flash("¡Actividad registrada! Se actualizaron tu racha, progreso y misiones.", "success")
        return redirect(url_for("usuarios.index"))

    _, resumen = _obtener_actividades_y_resumen(usuario_obj.id)
    return jsonify(
        {
            "ok": True,
            "resumen": resumen,
            "actividad": {
                "id": nueva_act.id,
                "disciplina": nueva_act.disciplina,
                "duracion_min": nueva_act.duracion_min,
                "distancia_km": nueva_act.distancia_km,
                "calorias_estimadas": nueva_act.calorias_estimadas,
                "notas": nueva_act.notas or "",
                "fecha_registro": nueva_act.fecha_registro.strftime("%Y-%m-%d") if nueva_act.fecha_registro else "",
            },
        }
    )


@usuarios_bp.post("/actividades/<int:actividad_id>/editar")
def editar_actividad(actividad_id: int):
    if not session.get("usuario_autenticado") or session.get("rol_activo") != "usuario":
        flash("Debes iniciar sesión como usuario.", "error")
        return redirect(url_for("auth.inicio"))

    usuario_obj = db.session.get(Usuario, session.get("usuario_id"))
    if not usuario_obj:
        flash("Usuario no encontrado.", "error")
        return redirect(url_for("auth.inicio"))

    act = Actividad.query.filter_by(id=actividad_id, usuario_id=usuario_obj.id).first()
    if not act:
        flash("Actividad no encontrada.", "error")
        return redirect(url_for("usuarios.index"))

    disciplina = (request.form.get("disciplina") or "").strip()[:120]
    notas = (request.form.get("notas") or "").strip()[:1000]
    fecha_str = (request.form.get("fecha") or "").strip()

    if not disciplina:
        flash("La disciplina no puede quedar vacía.", "error")
        return redirect(url_for("usuarios.index"))

    try:
        duracion_raw = request.form.get("duracion_min")
        duracion_min = float(duracion_raw) if duracion_raw not in (None, "") else None
        if duracion_min is not None and (duracion_min <= 0 or duracion_min > 600):
            raise ValueError("Duración fuera de rango")
    except (ValueError, TypeError):
        flash("Ingresa una duración válida en minutos (1 a 600).", "error")
        return redirect(url_for("usuarios.index"))

    try:
        distancia_raw = request.form.get("distancia_km")
        distancia_km = float(distancia_raw) if distancia_raw not in (None, "") else None
        if distancia_km is not None and (distancia_km < 0 or distancia_km > 200):
            raise ValueError("Distancia fuera de rango")
    except (ValueError, TypeError):
        flash("Distancia inválida.", "error")
        return redirect(url_for("usuarios.index"))

    if fecha_str:
        try:
            fecha_parseada = datetime.strptime(fecha_str, "%Y-%m-%d").date()
            if fecha_parseada > datetime.now(timezone.utc).date():
                flash("La fecha de actividad no puede ser futura.", "error")
                return redirect(url_for("usuarios.index"))
            act.fecha_registro = datetime.combine(fecha_parseada, time(12, 0), tzinfo=timezone.utc)
        except ValueError:
            flash("Fecha inválida.", "error")
            return redirect(url_for("usuarios.index"))

    peso_ref = usuario_obj.peso if (usuario_obj.peso and usuario_obj.peso > 0) else 70.0
    act.disciplina = disciplina
    act.duracion_min = duracion_min
    act.distancia_km = distancia_km
    act.calorias_estimadas = (
        round(5.0 * peso_ref * (duracion_min / 60.0), 1)
        if duracion_min and duracion_min > 0
        else None
    )
    act.notas = notas or None

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash("No se pudieron guardar los cambios de la actividad.", "error")
        return redirect(url_for("usuarios.index"))

    flash("Actividad actualizada. Se recalcularon tu racha, progreso y misiones.", "success")
    return redirect(url_for("usuarios.index"))


@usuarios_bp.post("/actividades/<int:actividad_id>/eliminar")
def eliminar_actividad(actividad_id: int):
    if not session.get("usuario_autenticado") or session.get("rol_activo") != "usuario":
        flash("Debes iniciar sesión como usuario.", "error")
        return redirect(url_for("auth.inicio"))

    act = Actividad.query.filter_by(id=actividad_id, usuario_id=session.get("usuario_id")).first()
    if not act:
        flash("Actividad no encontrada.", "error")
        return redirect(url_for("usuarios.index"))

    db.session.delete(act)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash("No se pudo eliminar la actividad.", "error")
        return redirect(url_for("usuarios.index"))

    flash("Actividad eliminada de tu historial.", "success")
    return redirect(url_for("usuarios.index"))


@usuarios_bp.route("/cerrar-sesion", methods=["GET", "POST"])
def cerrar_sesion():
    session.clear()
    flash("Has cerrado sesión.", "success")
    return redirect("/")