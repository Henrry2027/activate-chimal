from datetime import datetime, timezone
from .extensions import db


class Usuario(db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    apellido = db.Column(db.String(120), nullable=False, default="")
    fecha_nacimiento = db.Column(db.String(20), nullable=False, default="")
    edad = db.Column(db.Integer, nullable=True)
    peso = db.Column(db.Float, nullable=True)
    estatura = db.Column(db.Float, nullable=True)
    objetivo = db.Column(db.String(150), nullable=True)
    correo = db.Column(db.String(120), unique=True, nullable=True)
    numero = db.Column(db.String(30), unique=True, nullable=True)
    rol = db.Column(db.String(50), default="usuario")

    cecyto_skin = db.Column(db.String(255), nullable=True)
    cecyto_inferior = db.Column(db.String(255), nullable=True)
    cecyto_superior = db.Column(db.String(255), nullable=True)
    cecyto_cara = db.Column(db.String(255), nullable=True)
    cecyto_cuello = db.Column(db.String(255), nullable=True)
    cecyto_sombrero = db.Column(db.String(255), nullable=True)

    actividades = db.relationship("Actividad", backref="usuario", lazy=True)


class Novedad(db.Model):
    __tablename__ = "novedades"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(150), nullable=False, default="Aviso / Novedad")
    contenido = db.Column(db.Text, nullable=False)
    imagen_nombre = db.Column(db.String(255), nullable=True)
    archivo_pdf_nombre = db.Column(db.String(255), nullable=True)
    autor_nombre = db.Column(db.String(150), nullable=True)
    fecha_creacion = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Personal(db.Model):
    __tablename__ = "personal"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    apellido = db.Column(db.String(120), nullable=False, default="")
    fecha_nacimiento = db.Column(db.String(20), nullable=False, default="")
    correo = db.Column(db.String(120), unique=True, nullable=False)
    numero = db.Column(db.String(30), nullable=False, default="")
    password_hash = db.Column(db.String(255), nullable=False, default="")
    foto_nombre = db.Column(db.String(255), nullable=True)
    cargo = db.Column(db.String(100), nullable=False, default="Personal Operativo")
    activo = db.Column(db.Boolean, default=True)


class Actividad(db.Model):
    __tablename__ = "actividades"

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    disciplina = db.Column(db.String(120), nullable=False)
    duracion_min = db.Column(db.Float, nullable=True)
    distancia_km = db.Column(db.Float, nullable=True)
    calorias_estimadas = db.Column(db.Float, nullable=True)
    notas = db.Column(db.Text, nullable=True)
    fecha_registro = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class SolicitudPerfil(db.Model):
    __tablename__ = "solicitudes_perfil"

    id = db.Column(db.Integer, primary_key=True)
    origen_rol = db.Column(db.String(20), nullable=False, default="usuario")
    origen_id = db.Column(db.Integer, nullable=False)
    destino_rol = db.Column(db.String(20), nullable=False, default="usuario")
    destino_id = db.Column(db.Integer, nullable=False)
    estado = db.Column(db.String(30), default="pendiente")
    fecha_creacion = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class MensajePerfil(db.Model):
    __tablename__ = "mensajes_perfil"

    id = db.Column(db.Integer, primary_key=True)
    remitente_rol = db.Column(db.String(20), nullable=False, default="usuario")
    remitente_id = db.Column(db.Integer, nullable=False)
    destinatario_rol = db.Column(db.String(20), nullable=False, default="usuario")
    destinatario_id = db.Column(db.Integer, nullable=False)
    contenido = db.Column(db.Text, nullable=False)
    leido = db.Column(db.Boolean, default=False)
    fecha_creacion = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))