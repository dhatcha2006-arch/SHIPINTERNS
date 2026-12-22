import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


class BaseConfig:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'shipinterns-dev-secret-key-2026')
    TOKEN_SALT = os.environ.get('TOKEN_SALT', 'shipinterns-api-token-salt')
    TOKEN_MAX_AGE = int(os.environ.get('TOKEN_MAX_AGE', 86400))

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_SORT_KEYS = False
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB upload limit
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'instance', 'uploads')

    # Integration credentials (never exposed to frontend)
    ZOOM_ACCOUNT_ID = os.environ.get('ZOOM_ACCOUNT_ID', '')
    ZOOM_CLIENT_ID = os.environ.get('ZOOM_CLIENT_ID', '')
    ZOOM_CLIENT_SECRET = os.environ.get('ZOOM_CLIENT_SECRET', '')

    GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID', '')
    GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET', '')
    GOOGLE_REFRESH_TOKEN = os.environ.get('GOOGLE_REFRESH_TOKEN', '')

    GITHUB_TOKEN = os.environ.get('GITHUB_TOKEN', '')
    GITHUB_ORG = os.environ.get('GITHUB_ORG', 'shipinterns')


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DEV_DATABASE_URL',
        f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'shipinterns_dev.db')}",
    )


class TestingConfig(BaseConfig):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


class ProductionConfig(BaseConfig):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'mysql+pymysql://root:password@localhost:3306/shipinterns_db',
    )


CONFIG_MAP = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
}
