from ..extensions import db
from .users import utcnow


class InternshipProgram(db.Model):
    __tablename__ = 'internship_programs'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    domain = db.Column(db.String(80), nullable=False)
    workplace_mode = db.Column(db.String(40), default='remote')
    duration_weeks = db.Column(db.Integer, default=16)
    stipend_usd = db.Column(db.Integer, default=1000)
    skills_required = db.Column(db.JSON, default=list)
    is_open = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'domain': self.domain,
            'workplace_mode': self.workplace_mode,
            'duration_weeks': self.duration_weeks,
            'stipend_usd': self.stipend_usd,
            'skills_required': self.skills_required or [],
            'is_open': self.is_open,
        }


class InternshipBatch(db.Model):
    __tablename__ = 'internship_batches'

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(40), unique=True, nullable=False)
    program_id = db.Column(db.Integer, db.ForeignKey('internship_programs.id'), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    current_sprint = db.Column(db.Integer, default=1)
    capacity = db.Column(db.Integer, default=40)

    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'program_id': self.program_id,
            'name': self.name,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'current_sprint': self.current_sprint,
            'capacity': self.capacity,
        }


class InternshipApplication(db.Model):
    __tablename__ = 'internship_applications'

    id = db.Column(db.Integer, primary_key=True)
    reference_code = db.Column(db.String(40), unique=True, nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    program_id = db.Column(db.Integer, db.ForeignKey('internship_programs.id'), nullable=False)
    status = db.Column(db.String(40), default='received')  # received, screening, assessment, interview, accepted, rejected
    statement = db.Column(db.Text, default='')
    resume_path = db.Column(db.String(255), default='')
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'reference_code': self.reference_code,
            'student_id': self.student_id,
            'program_id': self.program_id,
            'status': self.status,
            'statement': self.statement,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class Enrollment(db.Model):
    __tablename__ = 'enrollments'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    batch_id = db.Column(db.Integer, db.ForeignKey('internship_batches.id'), nullable=False)
    status = db.Column(db.String(40), default='active')
    enrolled_at = db.Column(db.DateTime(timezone=True), default=utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'batch_id': self.batch_id,
            'status': self.status,
            'enrolled_at': self.enrolled_at.isoformat() if self.enrolled_at else None,
        }
