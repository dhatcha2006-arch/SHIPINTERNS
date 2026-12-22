import uuid
from flask import Blueprint, g, jsonify, request

from ..extensions import db
from ..models import Employee, Mentor, Role, Student, User
from ..utils.security import issue_token, log_audit, rate_limit, require_auth

auth_bp = Blueprint('auth', __name__, url_prefix='/api/v1')


@auth_bp.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'service': 'ShipInterns Backend API', 'version': '1.0.0'})


@auth_bp.route('/auth/register', methods=['POST'])
@rate_limit(max_requests=20, window_seconds=60)
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''
    role_name = (data.get('role') or 'student').strip().lower()

    if not name or not email or len(password) < 6:
        return jsonify({'success': False, 'error': 'Name, valid email, and password (6+ chars) are required'}), 400

    if role_name not in {'student', 'mentor', 'admin', 'employee'}:
        return jsonify({'success': False, 'error': 'Invalid role'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'error': 'Email already registered'}), 409

    role = Role.query.filter_by(name=role_name).first()
    if not role:
        role = Role(name=role_name, description=f'{role_name.title()} role')
        db.session.add(role)
        db.session.flush()

    user = User(name=name, email=email, role_id=role.id)
    user.set_password(password)
    db.session.add(user)
    db.session.flush()

    if role_name == 'student':
        db.session.add(Student(
            user_id=user.id,
            student_uid=f'SF-2026-{uuid.uuid4().hex[:5].upper()}',
            track=data.get('track', 'Full-Stack Python'),
            university=data.get('university', ''),
            skills=data.get('skills', []),
        ))
    elif role_name == 'mentor':
        db.session.add(Mentor(
            user_id=user.id,
            title=data.get('title', 'Senior Engineer'),
            expertise=data.get('expertise', ['Python', 'Flask']),
        ))
    elif role_name == 'employee':
        db.session.add(Employee(
            user_id=user.id,
            company=data.get('company', 'Partner Corp'),
        ))

    db.session.commit()
    log_audit('user.register', f'user:{user.id}', user_id=user.id)

    return jsonify({'success': True, 'user': user.to_dict(), 'token': issue_token(user)}), 201


@auth_bp.route('/auth/login', methods=['POST'])
@rate_limit(max_requests=30, window_seconds=60)
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({'success': False, 'error': 'Invalid email or password'}), 401

    log_audit('user.login', f'user:{user.id}', user_id=user.id)
    return jsonify({'success': True, 'token': issue_token(user), 'user': user.to_dict()})


@auth_bp.route('/auth/me', methods=['GET'])
@require_auth
def me():
    return jsonify({'success': True, 'user': g.current_user.to_dict()})
