from ..extensions import db
from .users import utcnow


class Assignment(db.Model):
    __tablename__ = 'assignments'

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, default='')
    max_points = db.Column(db.Integer, default=100)
    due_date = db.Column(db.DateTime(timezone=True))

    def to_dict(self):
        return {
            'id': self.id,
            'course_id': self.course_id,
            'title': self.title,
            'description': self.description,
            'max_points': self.max_points,
            'due_date': self.due_date.isoformat() if self.due_date else None,
        }


class AssignmentSubmission(db.Model):
    __tablename__ = 'assignment_submissions'

    id = db.Column(db.Integer, primary_key=True)
    assignment_id = db.Column(db.Integer, db.ForeignKey('assignments.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    pr_url = db.Column(db.String(255), default='')
    archive_path = db.Column(db.String(255), default='')
    notes = db.Column(db.Text, default='')
    status = db.Column(db.String(40), default='submitted')  # submitted, in_review, graded
    score = db.Column(db.Float)
    submitted_at = db.Column(db.DateTime(timezone=True), default=utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'assignment_id': self.assignment_id,
            'student_id': self.student_id,
            'pr_url': self.pr_url,
            'notes': self.notes,
            'status': self.status,
            'score': self.score,
            'submitted_at': self.submitted_at.isoformat() if self.submitted_at else None,
        }


class Assessment(db.Model):
    __tablename__ = 'assessments'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    kind = db.Column(db.String(32), default='coding')  # coding | quiz
    difficulty = db.Column(db.String(32), default='Medium')
    time_limit_minutes = db.Column(db.Integer, default=60)
    prompt = db.Column(db.Text, default='')
    starter_code = db.Column(db.Text, default='')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'kind': self.kind,
            'difficulty': self.difficulty,
            'time_limit_minutes': self.time_limit_minutes,
            'prompt': self.prompt,
            'starter_code': self.starter_code,
        }


class Question(db.Model):
    __tablename__ = 'questions'

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessments.id'), nullable=False)
    prompt = db.Column(db.Text, nullable=False)
    options = db.Column(db.JSON, default=list)
    correct_index = db.Column(db.Integer, default=0)
    points = db.Column(db.Integer, default=20)

    def to_dict(self, include_answer=False):
        data = {
            'id': self.id,
            'assessment_id': self.assessment_id,
            'prompt': self.prompt,
            'options': self.options or [],
            'points': self.points,
        }
        if include_answer:
            data['correct_index'] = self.correct_index
        return data


class AssessmentAttempt(db.Model):
    __tablename__ = 'assessment_attempts'

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessments.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    language = db.Column(db.String(32), default='python')
    submitted_code = db.Column(db.Text, default='')
    answers = db.Column(db.JSON, default=dict)
    score = db.Column(db.Float, default=0.0)
    passed = db.Column(db.Boolean, default=False)
    submitted_at = db.Column(db.DateTime(timezone=True), default=utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'assessment_id': self.assessment_id,
            'student_id': self.student_id,
            'language': self.language,
            'score': self.score,
            'passed': self.passed,
            'submitted_at': self.submitted_at.isoformat() if self.submitted_at else None,
        }
