from ..extensions import db
from .users import utcnow


class Attendance(db.Model):
    __tablename__ = 'attendance'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(32), default='present')  # present, leave, absent
    check_in_at = db.Column(db.DateTime(timezone=True), default=utcnow)
    reason = db.Column(db.String(255), default='')

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'date': self.date.isoformat(),
            'status': self.status,
            'check_in_at': self.check_in_at.isoformat() if self.check_in_at else None,
            'reason': self.reason,
        }


class DailyReport(db.Model):
    __tablename__ = 'daily_reports'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    report_date = db.Column(db.Date, nullable=False)
    hours_logged = db.Column(db.Float, default=6.5)
    accomplished = db.Column(db.Text, nullable=False)
    planned = db.Column(db.Text, default='')
    blockers = db.Column(db.Text, default='None')
    pr_url = db.Column(db.String(255), default='')
    approved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'report_date': self.report_date.isoformat(),
            'hours_logged': self.hours_logged,
            'accomplished': self.accomplished,
            'planned': self.planned,
            'blockers': self.blockers,
            'pr_url': self.pr_url,
            'approved': self.approved,
        }


class Evaluation(db.Model):
    __tablename__ = 'evaluations'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    mentor_id = db.Column(db.Integer, db.ForeignKey('mentors.id'), nullable=False)
    deliverable = db.Column(db.String(160), nullable=False)
    code_quality = db.Column(db.Integer, default=38)
    architecture = db.Column(db.Integer, default=28)
    reporting = db.Column(db.Integer, default=19)
    collaboration = db.Column(db.Integer, default=9)
    total_score = db.Column(db.Float, default=94.0)
    comments = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'mentor_id': self.mentor_id,
            'deliverable': self.deliverable,
            'total_score': self.total_score,
            'comments': self.comments,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class Feedback(db.Model):
    __tablename__ = 'feedback'

    id = db.Column(db.Integer, primary_key=True)
    from_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    to_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, default=5)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow)


class Certificate(db.Model):
    __tablename__ = 'certificates'

    id = db.Column(db.Integer, primary_key=True)
    cert_code = db.Column(db.String(40), unique=True, nullable=False, index=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    track = db.Column(db.String(160), nullable=False)
    final_score = db.Column(db.Float, default=95.0)
    issued_at = db.Column(db.DateTime(timezone=True), default=utcnow)
    is_valid = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            'id': self.id,
            'cert_code': self.cert_code,
            'student_id': self.student_id,
            'track': self.track,
            'final_score': self.final_score,
            'issued_at': self.issued_at.isoformat() if self.issued_at else None,
            'is_valid': self.is_valid,
        }


class Notification(db.Model):
    __tablename__ = 'notifications'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(160), nullable=False)
    body = db.Column(db.Text, default='')
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'body': self.body,
            'is_read': self.is_read,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class AuditLog(db.Model):
    __tablename__ = 'audit_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(120), nullable=False)
    resource = db.Column(db.String(120), default='')
    ip_address = db.Column(db.String(64), default='')
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'action': self.action,
            'resource': self.resource,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
