from ..extensions import db
from .users import utcnow


class Project(db.Model):
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, default='')
    repo_url = db.Column(db.String(255), default='')
    batch_id = db.Column(db.Integer, db.ForeignKey('internship_batches.id'))
    mentor_id = db.Column(db.Integer, db.ForeignKey('mentors.id'))
    status = db.Column(db.String(40), default='active')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'repo_url': self.repo_url,
            'batch_id': self.batch_id,
            'mentor_id': self.mentor_id,
            'status': self.status,
        }


class ProjectMember(db.Model):
    __tablename__ = 'project_members'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    role_in_team = db.Column(db.String(80), default='Contributor')
    joined_at = db.Column(db.DateTime(timezone=True), default=utcnow)


class MentorAllocation(db.Model):
    __tablename__ = 'mentor_allocations'

    id = db.Column(db.Integer, primary_key=True)
    mentor_id = db.Column(db.Integer, db.ForeignKey('mentors.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    match_score = db.Column(db.Float, default=100.0)
    allocated_at = db.Column(db.DateTime(timezone=True), default=utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'mentor_id': self.mentor_id,
            'student_id': self.student_id,
            'match_score': self.match_score,
            'allocated_at': self.allocated_at.isoformat() if self.allocated_at else None,
        }


class GitHubSubmission(db.Model):
    __tablename__ = 'github_submissions'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'))
    repository = db.Column(db.String(160), nullable=False)
    branch = db.Column(db.String(120), nullable=False)
    pr_number = db.Column(db.Integer, nullable=False)
    pr_url = db.Column(db.String(255), nullable=False)
    ci_status = db.Column(db.String(40), default='passing')
    notes = db.Column(db.Text, default='')
    submitted_at = db.Column(db.DateTime(timezone=True), default=utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'project_id': self.project_id,
            'repository': self.repository,
            'branch': self.branch,
            'pr_number': self.pr_number,
            'pr_url': self.pr_url,
            'ci_status': self.ci_status,
            'notes': self.notes,
            'submitted_at': self.submitted_at.isoformat() if self.submitted_at else None,
        }


class Meeting(db.Model):
    __tablename__ = 'meetings'

    id = db.Column(db.Integer, primary_key=True)
    provider = db.Column(db.String(32), default='google_meet')  # google_meet | zoom
    topic = db.Column(db.String(160), nullable=False)
    host_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    scheduled_for = db.Column(db.DateTime(timezone=True), nullable=False)
    join_url = db.Column(db.String(255), nullable=False)
    external_id = db.Column(db.String(120), default='')
    status = db.Column(db.String(32), default='scheduled')

    def to_dict(self):
        return {
            'id': self.id,
            'provider': self.provider,
            'topic': self.topic,
            'host_user_id': self.host_user_id,
            'scheduled_for': self.scheduled_for.isoformat() if self.scheduled_for else None,
            'join_url': self.join_url,
            'status': self.status,
        }
