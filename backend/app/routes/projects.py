from datetime import datetime, timezone
from flask import Blueprint, g, jsonify, request

from ..extensions import db
from ..integrations.external import create_google_meet_event, create_zoom_meeting, verify_github_pr
from ..models import GitHubSubmission, Meeting, Mentor, Project, Student
from ..services.platform_services import allocate_best_mentor
from ..utils.security import log_audit, require_auth, require_roles

projects_bp = Blueprint('projects', __name__, url_prefix='/api/v1')


@projects_bp.route('/mentors', methods=['GET'])
@require_auth
def list_mentors():
    mentors = Mentor.query.all()
    return jsonify({'success': True, 'mentors': [m.to_dict() for m in mentors]})


@projects_bp.route('/mentors/allocate', methods=['POST'])
@require_roles('admin', 'mentor')
def allocate_mentor():
    data = request.get_json(silent=True) or {}
    student = db.session.get(Student, int(data['student_id']))
    if not student:
        return jsonify({'success': False, 'error': 'Student not found'}), 404

    allocation = allocate_best_mentor(student)
    if not allocation:
        return jsonify({'success': False, 'error': 'No available mentor with capacity'}), 409

    log_audit('mentor.allocate', f'allocation:{allocation.id}', user_id=g.current_user.id)
    return jsonify({'success': True, 'allocation': allocation.to_dict()}), 201


@projects_bp.route('/projects', methods=['GET'])
@require_auth
def list_projects():
    rows = Project.query.all()
    return jsonify({'success': True, 'projects': [r.to_dict() for r in rows]})


@projects_bp.route('/github/submit', methods=['POST'])
@require_roles('student')
def submit_github_pr():
    data = request.get_json(silent=True) or {}
    student = Student.query.filter_by(user_id=g.current_user.id).first()
    if not student:
        return jsonify({'success': False, 'error': 'Student profile not found'}), 404

    repo = data.get('repository', 'shipinterns/order-service')
    pr_number = int(data.get('pr_number', 1))
    gh_check = verify_github_pr(repo, pr_number)

    submission = GitHubSubmission(
        student_id=student.id,
        project_id=data.get('project_id'),
        repository=repo,
        branch=data.get('branch', 'main'),
        pr_number=pr_number,
        pr_url=data.get('pr_url', f'https://github.com/{repo}/pull/{pr_number}'),
        ci_status=gh_check['ci_status'],
        notes=data.get('notes', ''),
    )
    db.session.add(submission)
    db.session.commit()
    log_audit('github.submit', f'pr:{submission.id}', user_id=g.current_user.id)
    return jsonify({'success': True, 'submission': submission.to_dict()}), 201


@projects_bp.route('/meetings', methods=['POST'])
@require_auth
def schedule_meeting():
    data = request.get_json(silent=True) or {}
    provider = data.get('provider', 'google_meet')
    topic = data.get('topic', 'Sprint Review')
    start_iso = data.get('scheduled_for', datetime.now(timezone.utc).isoformat())

    ext = create_zoom_meeting(topic, start_iso) if provider == 'zoom' else create_google_meet_event(topic, start_iso)
    meeting = Meeting(
        provider=ext['provider'],
        topic=topic,
        host_user_id=g.current_user.id,
        scheduled_for=datetime.fromisoformat(start_iso.replace('Z', '+00:00')),
        join_url=ext['join_url'],
        external_id=ext['external_id'],
    )
    db.session.add(meeting)
    db.session.commit()
    return jsonify({'success': True, 'meeting': meeting.to_dict(), 'integration_mode': ext['mode']}), 201
