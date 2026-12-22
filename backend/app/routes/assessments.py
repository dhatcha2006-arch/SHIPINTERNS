from flask import Blueprint, g, jsonify, request

from ..extensions import db
from ..models import Assessment, AssessmentAttempt, Assignment, AssignmentSubmission, Question, Student
from ..utils.security import log_audit, require_auth, require_roles

assessments_bp = Blueprint('assessments', __name__, url_prefix='/api/v1')


@assessments_bp.route('/assignments', methods=['GET'])
@require_auth
def list_assignments():
    rows = Assignment.query.all()
    return jsonify({'success': True, 'assignments': [r.to_dict() for r in rows]})


@assessments_bp.route('/assignments', methods=['POST'])
@require_roles('admin', 'mentor')
def create_assignment():
    data = request.get_json(silent=True) or {}
    assignment = Assignment(
        course_id=int(data['course_id']),
        title=data['title'],
        description=data.get('description', ''),
        max_points=int(data.get('max_points', 100)),
    )
    db.session.add(assignment)
    db.session.commit()
    return jsonify({'success': True, 'assignment': assignment.to_dict()}), 201


@assessments_bp.route('/assignments/<int:assignment_id>/submit', methods=['POST'])
@require_roles('student')
def submit_assignment(assignment_id):
    data = request.get_json(silent=True) or {}
    student = Student.query.filter_by(user_id=g.current_user.id).first()
    if not student:
        return jsonify({'success': False, 'error': 'Student profile not found'}), 404

    sub = AssignmentSubmission(
        assignment_id=assignment_id,
        student_id=student.id,
        pr_url=data.get('pr_url', ''),
        notes=data.get('notes', ''),
        status='submitted',
    )
    db.session.add(sub)
    db.session.commit()
    log_audit('assignment.submit', f'submission:{sub.id}', user_id=g.current_user.id)
    return jsonify({'success': True, 'submission': sub.to_dict()}), 201


@assessments_bp.route('/assessments', methods=['GET'])
@require_auth
def list_assessments():
    rows = Assessment.query.all()
    return jsonify({'success': True, 'assessments': [r.to_dict() for r in rows]})


@assessments_bp.route('/assessments/<int:assessment_id>/submit', methods=['POST'])
@require_roles('student')
def submit_assessment(assessment_id):
    data = request.get_json(silent=True) or {}
    student = Student.query.filter_by(user_id=g.current_user.id).first()
    assessment = db.session.get(Assessment, assessment_id)
    if not student or not assessment:
        return jsonify({'success': False, 'error': 'Assessment or student not found'}), 404

    score = 0.0
    if assessment.kind == 'quiz':
        answers = data.get('answers') or {}
        questions = Question.query.filter_by(assessment_id=assessment_id).all()
        for q in questions:
            if str(q.id) in answers and int(answers[str(q.id)]) == q.correct_index:
                score += q.points
    else:
        code = (data.get('code') or '').strip()
        score = 100.0 if len(code) > 20 else 0.0

    attempt = AssessmentAttempt(
        assessment_id=assessment_id,
        student_id=student.id,
        language=data.get('language', 'python'),
        submitted_code=data.get('code', ''),
        answers=data.get('answers', {}),
        score=score,
        passed=score >= 60.0,
    )
    db.session.add(attempt)
    db.session.commit()
    return jsonify({'success': True, 'attempt': attempt.to_dict()}), 201
