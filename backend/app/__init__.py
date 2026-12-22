import os
from flask import Flask, jsonify

from .config import CONFIG_MAP
from .extensions import db, migrate


def create_app(config_name=None):
    env = config_name or os.environ.get('FLASK_ENV', 'development')
    cfg = CONFIG_MAP.get(env, CONFIG_MAP['development'])

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(cfg)

    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)

    # Register models so Flask-Migrate discovers all 31 tables
    from . import models  # noqa: F401
    from .routes import register_blueprints

    register_blueprints(app)

    @app.errorhandler(404)
    def not_found(_err):
        return jsonify({'success': False, 'error': 'Resource not found'}), 404

    @app.errorhandler(500)
    def server_error(_err):
        return jsonify({'success': False, 'error': 'Internal server error'}), 500

    return app
