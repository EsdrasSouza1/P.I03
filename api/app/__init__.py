import os

from flask import Flask, jsonify
from mongoengine.connection import get_db
from werkzeug.security import generate_password_hash
from config import Config
from app.extensions import register_extensions, db
from app.src.models import Usuario
from app.src.routes import register_routes


def _seed_local_admin_if_enabled(app: Flask) -> None:
    if os.environ.get("AUTO_SEED_LOCAL_ADMIN", "").strip().lower() not in ("1", "true", "yes"):
        return
    if Usuario.objects.count() > 0:
        return
    email = os.environ.get("LOCAL_ADMIN_EMAIL", "admin@bartarin.com.br")
    usuario_nome = os.environ.get("LOCAL_ADMIN_USER", "admin")
    nome = os.environ.get("LOCAL_ADMIN_NAME", "Administrador Local")
    senha = os.environ.get("LOCAL_ADMIN_PASSWORD", "admin1234")
    Usuario(
        nome=nome,
        email=email,
        usuario=usuario_nome,
        senha=generate_password_hash(senha),
    ).save()
    app.logger.info("Usuário administrador local criado: %s", email)


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Inicializa as extensões (estabelece a conexão com o MongoDB)
    register_extensions(app)
    _seed_local_admin_if_enabled(app)

    # Registra os blueprints de rotas da aplicação
    register_routes(app)

    @app.get('/api/health')
    def health_check():
        try:
            get_db().command('ping')
            return jsonify({"status": "ok", "mongodb": "conectado"}), 200
        except Exception as error:
            app.logger.error("Falha na conexão com o MongoDB: %s", error)
            return jsonify({"status": "erro", "mongodb": "indisponível"}), 503

    return app
