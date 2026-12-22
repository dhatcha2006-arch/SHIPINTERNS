from datetime import datetime, timezone
from flask import Blueprint, g, jsonify, request

from ..extensions import db
from ..models import Course, CourseModule, LearningPath, Lesson, LessonProgress, Student
from ..utils.security import require_auth, require_roles

learning_bp = Blueprint('learning', __name__, url_prefix='/api/v1')


@learning_bp.route('/courses', methods=['GET'])
def list_courses():
    courses = Course.query.all()
    return jsonify({'success': True, 'courses': [c.to_dict() for c in courses]})


@learning_bp.route('/courses', methods=['POST'])
@require_roles('admin', 'mentor')
def create_course():
    data = request.get_json(silent=True) or {}
    course = Course(
        code=data['code'],
        title=data['title'],
        track=data.get('track', 'Full-Stack Python'),
        level=data.get('level', 'Core'),
        total_hours=int(data.get('total_hours', 24)),
        description=data.get('description', ''),
    )
    db.session.add(course)
    db.session.commit()
    return jsonify({'success': True, 'course': course.to_dict()}), 201


@learning_bp.route('/courses/<int:course_id>/modules', methods=['GET'])
def list_modules(course_id):
    modules = CourseModule.query.filter_by(course_id=course_id).order_by(CourseModule.order_index).all()
    result = []
    for mod in modules:
        item = mod.to_dict()
        item['lessons'] = [l.to_dict() for l in sorted(mod.lessons, key=lambda x: x.order_index)]
        result.append(item)
    return jsonify({'success': True, 'modules': result})


@learning_bp.route('/lessons/<int:lesson_id>/progress', methods=['POST'])
@require_roles('student')
def mark_lesson_progress(lesson_id):
    student = Student.query.filter_by(user_id=g.current_user.id).first()
    if not student:
        return jsonify({'success': False, 'error': 'Student profile not found'}), 404

    progress = LessonProgress.query.filter_by(student_id=student.id, lesson_id=lesson_id).first()
    if not progress:
        progress = LessonProgress(student_id=student.id, lesson_id=lesson_id)
        db.session.add(progress)

    progress.completed = True
    progress.completed_at = datetime.now(timezone.utc)
    db.session.commit()
    return jsonify({'success': True, 'progress': progress.to_dict()})


@learning_bp.route('/roadmap', methods=['GET'])
@require_auth
def get_roadmap():
    track = request.args.get('track', 'Full-Stack Python')
    nodes = LearningPath.query.filter_by(track=track).order_by(LearningPath.sprint_number).all()
    return jsonify({'success': True, 'roadmap': [n.to_dict() for n in nodes]})
