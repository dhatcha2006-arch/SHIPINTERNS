from ..extensions import db
from .users import utcnow


class Course(db.Model):
    __tablename__ = 'courses'

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(32), unique=True, nullable=False)
    title = db.Column(db.String(160), nullable=False)
    track = db.Column(db.String(80), nullable=False)
    level = db.Column(db.String(40), default='Core')
    total_hours = db.Column(db.Integer, default=24)
    description = db.Column(db.Text, default='')

    modules = db.relationship('CourseModule', back_populates='course', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'title': self.title,
            'track': self.track,
            'level': self.level,
            'total_hours': self.total_hours,
            'description': self.description,
        }


class CourseModule(db.Model):
    __tablename__ = 'course_modules'

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    order_index = db.Column(db.Integer, default=1)
    title = db.Column(db.String(160), nullable=False)

    course = db.relationship('Course', back_populates='modules')
    lessons = db.relationship('Lesson', back_populates='module', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'course_id': self.course_id,
            'order_index': self.order_index,
            'title': self.title,
        }


class Lesson(db.Model):
    __tablename__ = 'lessons'

    id = db.Column(db.Integer, primary_key=True)
    module_id = db.Column(db.Integer, db.ForeignKey('course_modules.id'), nullable=False)
    order_index = db.Column(db.Integer, default=1)
    title = db.Column(db.String(160), nullable=False)
    duration_minutes = db.Column(db.Integer, default=20)
    content = db.Column(db.Text, default='')
    starter_code = db.Column(db.Text, default='')

    module = db.relationship('CourseModule', back_populates='lessons')

    def to_dict(self):
        return {
            'id': self.id,
            'module_id': self.module_id,
            'order_index': self.order_index,
            'title': self.title,
            'duration_minutes': self.duration_minutes,
            'content': self.content,
            'starter_code': self.starter_code,
        }


class LessonProgress(db.Model):
    __tablename__ = 'lesson_progress'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    lesson_id = db.Column(db.Integer, db.ForeignKey('lessons.id'), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime(timezone=True))

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'lesson_id': self.lesson_id,
            'completed': self.completed,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
        }


class LearningPath(db.Model):
    __tablename__ = 'learning_paths'

    id = db.Column(db.Integer, primary_key=True)
    track = db.Column(db.String(80), nullable=False)
    sprint_number = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, default='')
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'))

    def to_dict(self):
        return {
            'id': self.id,
            'track': self.track,
            'sprint_number': self.sprint_number,
            'title': self.title,
            'description': self.description,
            'course_id': self.course_id,
        }
