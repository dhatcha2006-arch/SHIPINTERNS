from datetime import date
from flask import Blueprint, g, jsonify, request

from ..extensions import db
from ..models import (
    Attendance,
    AuditLog,
    Certificate,
    DailyReport,
    Evaluation,
    InternshipBatch,
    Mentor,
    Notification,
    Student,
)
from ..services.platform_services import build_skill_passport, build_student_analytics, issue_certificate
from ..utils.security import log_audit, require_auth, require_roles

operations_bp = Blueprint('operations', __name__, url_prefix='/api/v1')


@operations_bp.route('/attendance', methods=['POST'])
@require_roles('student')
def check_in():
    data = request.get_json(silent=True) or {}
    student = Student.query.filter_by(user_id=g.current_user.id).first()
    if not student:
        return jsonify({'success': False, 'error': 'Student profile not found'}), 404

    record = Attendance(
        student_id=student.id,
        date=date.fromisoformat(data.get('date', date.today().isoformat())),
        status=data.get('status', 'present'),
        reason=data.get('reason', ''),
    )
    db.session.add(record)
    db.session.commit()
    return jsonify({'success': True, 'attendance': record.to_dict()}), 201


@operations_bp.route('/daily-reports', methods=['POST'])
@require_roles('student')
def submit_daily_report():
    data = request.get_json(silent=True) or {}
    student = Student.query.filter_by(user_id=g.current_user.id).first()
    if not student:
        return jsonify({'success': False, 'error': 'Student profile not found'}), 404

    report = DailyReport(
        student_id=student.id,
        report_date=date.fromisoformat(data.get('report_date', date.today().isoformat())),
        hours_logged=float(data.get('hours_logged', 6.5)),
        accomplished=data.get('accomplished', ''),
        planned=data.get('planned', ''),
        blockers=data.get('blockers', 'None'),
        pr_url=data.get('pr_url', ''),
    )
    db.session.add(report)
    db.session.commit()
    return jsonify({'success': True, 'report': report.to_dict()}), 201


@operations_bp.route('/evaluations', methods=['POST'])
@require_roles('mentor', 'admin')
def create_evaluation():
    data = request.get_json(silent=True) or {}
    mentor = Mentor.query.filter_by(user_id=g.current_user.id).first()
    if not mentor:
        return jsonify({'success': False, 'error': 'Mentor profile not found'}), 404

    c = int(data.get('code_quality', 38))
    a = int(data.get('architecture', 28))
    r = int(data.get('reporting', 19))
    col = int(data.get('collaboration', 9))

    ev = Evaluation(
        student_id=int(data['student_id']),
        mentor_id=mentor.id,
        deliverable=data.get('deliverable', 'Sprint Deliverable'),
        code_quality=c,
        architecture=a,
        reporting=r,
        collaboration=col,
        total_score=float(c + a + r + col),
        comments=data.get('comments', ''),
    )
    db.session.add(ev)
    db.session.commit()
    log_audit('evaluation.create', f'evaluation:{ev.id}', user_id=g.current_user.id)
    return jsonify({'success': True, 'evaluation': ev.to_dict()}), 201


@operations_bp.route('/certificates', methods=['POST'])
@require_roles('admin', 'mentor')
def generate_certificate():
    data = request.get_json(silent=True) or {}
    student = db.session.get(Student, int(data['student_id']))
    if not student:
        return jsonify({'success': False, 'error': 'Student not found'}), 404

    cert = issue_certificate(
        student,
        track=data.get('track', student.track),
        final_score=float(data.get('final_score', 95.0)),
    )
    log_audit('certificate.issue', f'cert:{cert.cert_code}', user_id=g.current_user.id)
    return jsonify({'success': True, 'certificate': cert.to_dict()}), 201


@operations_bp.route('/certificates/verify/<cert_code>', methods=['GET'])
def verify_certificate(cert_code):
    cert = Certificate.query.filter_by(cert_code=cert_code).first()
    if not cert or not cert.is_valid:
        return jsonify({'success': False, 'valid': False, 'error': 'Certificate not found or revoked'}), 404
    return jsonify({'success': True, 'valid': True, 'certificate': cert.to_dict()})


@operations_bp.route('/students/<int:student_id>/passport', methods=['GET'])
@require_auth
def student_passport(student_id):
    student = db.session.get(Student, student_id)
    if not student:
        return jsonify({'success': False, 'error': 'Student not found'}), 404
    return jsonify({'success': True, 'passport': build_skill_passport(student)})


@operations_bp.route('/students/<int:student_id>/analytics', methods=['GET'])
@require_auth
def student_analytics(student_id):
    student = db.session.get(Student, student_id)
    if not student:
        return jsonify({'success': False, 'error': 'Student not found'}), 404
    return jsonify({'success': True, 'analytics': build_student_analytics(student)})


@operations_bp.route('/admin/overview', methods=['GET'])
@require_roles('admin')
def admin_overview():
    return jsonify({
        'success': True,
        'overview': {
            'students': Student.query.count(),
            'mentors': Mentor.query.count(),
            'batches': InternshipBatch.query.count(),
            'certificates': Certificate.query.count(),
        },
    })


@operations_bp.route('/hr/candidates', methods=['GET'])
@require_roles('employee', 'admin')
def hr_candidates():
    students = Student.query.all()
    return jsonify({'success': True, 'candidates': [s.to_dict() for s in students]})


@operations_bp.route('/notifications', methods=['GET'])
@require_auth
def list_notifications():
    rows = Notification.query.filter_by(user_id=g.current_user.id).all()
    return jsonify({'success': True, 'notifications': [r.to_dict() for r in rows]})


@operations_bp.route('/audit-logs', methods=['GET'])
@require_roles('admin')
def list_audit_logs():
    rows = AuditLog.query.order_by(AuditLog.id.desc()).limit(50).all()
    return jsonify({'success': True, 'logs': [r.to_dict() for r in rows]})
