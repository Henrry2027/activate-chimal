import os
from flask import Flask, flash, redirect, request, url_for
from flask_wtf.csrf import CSRFError
from app.config import Config
from app.extensions import csrf, db, migrate


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Asegurar carpetas base para archivos subidos
    os.makedirs(os.path.join(app.static_folder, "img", "personal"), exist_ok=True)
    os.makedirs(os.path.join(app.static_folder, "uploads", "personal"), exist_ok=True)
    os.makedirs(os.path.join(app.static_folder, "uploads", "novedades", "imagenes"), exist_ok=True)
    os.makedirs(os.path.join(app.static_folder, "uploads", "novedades", "pdfs"), exist_ok=True)

    # Inicializar extensiones
    db.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app, db)

    # Evitar pantalla blanca en errores de token CSRF
    @app.errorhandler(CSRFError)
    def manejar_error_csrf(error):
        flash("Tu sesión de seguridad expiró o faltaba el token. Vuelve a enviar el formulario.", "error")
        return redirect(request.referrer or url_for("usuarios.index"))

    # Importar modelos para que SQLAlchemy / Flask-Migrate registren las tablas
    from app import models  # noqa: F401

    # Registrar blueprints
    from app.auth.auth import auth_bp
    from app.usuarios.routes import usuarios_bp
    from app.novedades.routes import novedades_bp
    from app.novedades.chat_routes import chat_bp
    from app.personal.routes import personal_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(novedades_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(personal_bp)

    # Respaldo para entornos locales sin migraciones aplicadas aún
    if os.environ.get("AUTO_CREATE_DB", "1").lower() in ("1", "true", "yes"):
        with app.app_context():
            db.create_all()

    return app