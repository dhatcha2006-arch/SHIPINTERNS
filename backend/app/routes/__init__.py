from .assessments import assessments_bp
from .auth import auth_bp
from .internships import internships_bp
from .learning import learning_bp
from .operations import operations_bp
from .projects import projects_bp


def register_blueprints(app):
    for bp in (auth_bp, internships_bp, learning_bp, assessments_bp, projects_bp, operations_bp):
        app.register_blueprint(bp)
