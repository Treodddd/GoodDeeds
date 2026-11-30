import os
from pathlib import Path
from flask import Flask, send_from_directory, jsonify
from flask_login import current_user
from extensions import db, login_manager, migrate, csrf
from config import Config
from extensions import db, login_manager, migrate
from models import User
from core.routes import core
from accounts.routes import accounts
from initiatives.routes import initiatives
from admin import init_admin


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    login_manager.login_view = "accounts.login"
    login_manager.login_message = "Увійдіть, щоб продовжити."
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(User, int(user_id))
        except (TypeError, ValueError):
            return None

    app.register_blueprint(core)
    app.register_blueprint(accounts)
    app.register_blueprint(initiatives, url_prefix="/initiatives")

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    init_admin(app)

    @app.route("/media/<path:filename>")
    def media(filename):
        media_root = Path(app.config["UPLOAD_FOLDER"]).parent
        return send_from_directory(media_root, filename)

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({"error": "Недостатньо прав доступу"}), 403

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Сторінку не знайдено"}), 404

    @app.errorhandler(413)
    def too_large(error):
        return jsonify({"error": "Файл завеликий. Максимум 5 МБ"}), 413

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", 5000)),
        debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true",
    )
