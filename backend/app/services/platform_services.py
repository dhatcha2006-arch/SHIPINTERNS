import uuid
from ..extensions import db
from ..models import (
    AssessmentAttempt,
    Attendance,
    Certificate,
    DailyReport,
    Evaluation,
    GitHubSubmission,
    LessonProgress,
    Mentor,
    MentorAllocation,
)


def allocate_best_mentor(student):
    """Pick an available mentor with the highest skill overlap and lowest load."""
    mentors = Mentor.query.filter_by(is_available=True).all()
    if not mentors:
        return None

    student_skills = {s.lower() for s in (student.skills or [])}
    best_mentor = None
    best_score = -1.0

    for mentor in mentors:
        if mentor.current_load >= mentor.max_capacity:
            continue
        expertise = {e.lower() for e in (mentor.expertise or [])}
        overlap = len(student_skills & expertise)
        capacity_bonus = (mentor.max_capacity - mentor.current_load) / max(mentor.max_capacity, 1)
        score = overlap * 20.0 + capacity_bonus * 10.0
        if score > best_score:
            best_score = score
            best_mentor = mentor

    if not best_mentor:
        return None

    allocation = MentorAllocation(
        mentor_id=best_mentor.id,
        student_id=student.id,
        match_score=round(min(100.0, 75.0 + best_score), 1),
    )
    best_mentor.current_load += 1
    db.session.add(allocation)
    db.session.commit()
    return allocation


def build_skill_passport(student, target_skills=None):
    """Compile verified skills, evaluations, PRs, and skill gaps for a student."""
    evals = Evaluation.query.filter_by(student_id=student.id).all()
    prs = GitHubSubmission.query.filter_by(student_id=student.id).all()
    attempts = AssessmentAttempt.query.filter_by(student_id=student.id).all()
    completed_lessons = LessonProgress.query.filter_by(student_id=student.id, completed=True).count()

    avg_score = round(sum(e.total_score for e in evals) / len(evals), 1) if evals else 0.0
    required = target_skills or ['Python', 'Flask', 'PostgreSQL', 'Docker', 'Pytest']
    current = set(student.skills or [])
    gaps = [skill for skill in required if skill not in current]

    return {
        'student': student.to_dict(),
        'average_score': avg_score,
        'completed_lessons': completed_lessons,
        'verified_prs': [p.to_dict() for p in prs],
        'assessments_passed': sum(1 for a in attempts if a.passed),
        'skill_gaps': gaps,
    }


def build_student_analytics(student):
    reports = DailyReport.query.filter_by(student_id=student.id).all()
    attendance_rows = Attendance.query.filter_by(student_id=student.id).all()
    evals = Evaluation.query.filter_by(student_id=student.id).all()

    total_hours = round(sum(r.hours_logged for r in reports), 1)
    present_days = sum(1 for a in attendance_rows if a.status == 'present')
    attendance_rate = round((present_days / len(attendance_rows)) * 100, 1) if attendance_rows else 100.0
    avg_grade = round(sum(e.total_score for e in evals) / len(evals), 1) if evals else 0.0

    return {
        'total_hours_logged': total_hours,
        'reports_submitted': len(reports),
        'attendance_rate': attendance_rate,
        'average_grade': avg_grade,
    }


def issue_certificate(student, track, final_score):
    code = f"SF-2026-{uuid.uuid4().hex[:5].upper()}"
    cert = Certificate(
        cert_code=code,
        student_id=student.id,
        track=track,
        final_score=final_score,
        is_valid=True,
    )
    db.session.add(cert)
    db.session.commit()
    return cert
