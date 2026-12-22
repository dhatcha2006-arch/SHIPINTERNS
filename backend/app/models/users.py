from datetime import datetime, timezone
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class Role(db.Model):
    __tablename__ = 'roles'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(40), unique=True, nullable=False)
    description = db.Column(db.String(200), default='')

    users = db.relationship('User', back_populates='role', lazy='dynamic')


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    role = db.relationship('Role', back_populates='users')
    student_profile = db.relationship('Student', back_populates='user', uselist=False)
    mentor_profile = db.relationship('Mentor', back_populates='user', uselist=False)
    employee_profile = db.relationship('Employee', back_populates='user', uselist=False)

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role.name if self.role else 'student',
            'is_active': self.is_active,
        }


class Student(db.Model):
    __tablename__ = 'students'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    student_uid = db.Column(db.String(40), unique=True, nullable=False)
    university = db.Column(db.String(160), default='')
    graduation_year = db.Column(db.Integer, default=2026)
    track = db.Column(db.String(120), default='Full-Stack Python')
    github_url = db.Column(db.String(255), default='')
    linkedin_url = db.Column(db.String(255), default='')
    portfolio_url = db.Column(db.String(255), default='')
    skills = db.Column(db.JSON, default=list)

    user = db.relationship('User', back_populates='student_profile')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'student_uid': self.student_uid,
            'name': self.user.name if self.user else '',
            'email': self.user.email if self.user else '',
            'university': self.university,
            'graduation_year': self.graduation_year,
            'track': self.track,
            'github_url': self.github_url,
            'linkedin_url': self.linkedin_url,
            'portfolio_url': self.portfolio_url,
            'skills': self.skills or [],
        }


class Mentor(db.Model):
    __tablename__ = 'mentors'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    title = db.Column(db.String(120), default='Senior Engineer')
    expertise = db.Column(db.JSON, default=list)
    max_capacity = db.Column(db.Integer, default=10)
    current_load = db.Column(db.Integer, default=0)
    is_available = db.Column(db.Boolean, default=True)
    office_hours = db.Column(db.String(120), default='Tue & Thu 4:00 - 6:00 PM')

    user = db.relationship('User', back_populates='mentor_profile')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.user.name if self.user else '',
            'email': self.user.email if self.user else '',
            'title': self.title,
            'expertise': self.expertise or [],
            'max_capacity': self.max_capacity,
            'current_load': self.current_load,
            'is_available': self.is_available,
            'office_hours': self.office_hours,
        }


class Employee(db.Model):
    __tablename__ = 'employees'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    company = db.Column(db.String(160), default='Partner Corp')
    department = db.Column(db.String(120), default='Talent Acquisition')

    user = db.relationship('User', back_populates='employee_profile')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.user.name if self.user else '',
            'company': self.company,
            'department': self.department,
        }
