import uuid
from datetime import date
from flask import Blueprint, g, jsonify, request

from ..extensions import db
from ..models import Enrollment, InternshipApplication, InternshipBatch, InternshipProgram, Student
from ..utils.security import log_audit, require_auth, require_roles

internships_bp = Blueprint('internships', __name__, url_prefix='/api/v1')


@internships_bp.route('/programs', methods=['GET'])
def list_programs():
    programs = InternshipProgram.query.all()
    return jsonify({'success': True, 'programs': [p.to_dict() for p in programs]})


@internships_bp.route('/programs', methods=['POST'])
@require_roles('admin')
def create_program():
    data = request.get_json(silent=True) or {}
    title = (data.get('title') or '').strip()
    domain = (data.get('domain') or 'fullstack').strip()
    if not title:
        return jsonify({'success': False, 'error': 'Program title is required'}), 400

    program = InternshipProgram(
        title=title,
        domain=domain,
        workplace_mode=data.get('workplace_mode', 'remote'),
        duration_weeks=int(data.get('duration_weeks', 16)),
        stipend_usd=int(data.get('stipend_usd', 1000)),
        skills_required=data.get('skills_required', []),
    )
    db.session.add(program)
    db.session.commit()
    log_audit('program.create', f'program:{program.id}', user_id=g.current_user.id)
    return jsonify({'success': True, 'program': program.to_dict()}), 201


@internships_bp.route('/batches', methods=['GET'])
@require_auth
def list_batches():
    batches = InternshipBatch.query.all()
    return jsonify({'success': True, 'batches': [b.to_dict() for b in batches]})


@internships_bp.route('/batches', methods=['POST'])
@require_roles('admin')
def create_batch():
    data = request.get_json(silent=True) or {}
    batch = InternshipBatch(
        code=data.get('code') or f'2026-{uuid.uuid4().hex[:3].upper()}',
        program_id=int(data['program_id']),
        name=data['name'],
        start_date=date.fromisoformat(data.get('start_date', date.today().isoformat())),
        end_date=date.fromisoformat(data.get('end_date', date.today().isoformat())),
        capacity=int(data.get('capacity', 40)),
    )
    db.session.add(batch)
    db.session.commit()
    return jsonify({'success': True, 'batch': batch.to_dict()}), 201


@internships_bp.route('/applications', methods=['POST'])
@require_roles('student')
def apply_internship():
    data = request.get_json(silent=True) or {}
    student = Student.query.filter_by(user_id=g.current_user.id).first()
    if not student:
        return jsonify({'success': False, 'error': 'Student profile not found'}), 404

    app_record = InternshipApplication(
        reference_code=f'APP-2026-{uuid.uuid4().hex[:5].upper()}',
        student_id=student.id,
        program_id=int(data['program_id']),
        statement=data.get('statement', ''),
    )
    db.session.add(app_record)
    db.session.commit()
    log_audit('application.submit', f'application:{app_record.id}', user_id=g.current_user.id)
    return jsonify({'success': True, 'application': app_record.to_dict()}), 201


@internships_bp.route('/applications', methods=['GET'])
@require_auth
def list_applications():
    role = g.current_user.role.name if g.current_user.role else 'student'
    if role == 'student':
        student = Student.query.filter_by(user_id=g.current_user.id).first()
        rows = InternshipApplication.query.filter_by(student_id=student.id).all() if student else []
    else:
        rows = InternshipApplication.query.all()
    return jsonify({'success': True, 'applications': [r.to_dict() for r in rows]})


@internships_bp.route('/enrollments', methods=['POST'])
@require_roles('admin')
def enroll_student():
    data = request.get_json(silent=True) or {}
    enrollment = Enrollment(
        student_id=int(data['student_id']),
        batch_id=int(data['batch_id']),
    )
    db.session.add(enrollment)
    db.session.commit()
    return jsonify({'success': True, 'enrollment': enrollment.to_dict()}), 201
