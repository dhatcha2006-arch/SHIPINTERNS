import os
from flask import Flask, jsonify, render_template, request, session

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'frontend', 'templates'),
    static_folder=os.path.join(BASE_DIR, 'frontend', 'static'),
    static_url_path='/static',
)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'shipinterns-dev-secret-key-2026')

DEFAULT_USER = {
    'id': 101,
    'name': 'Dhatchanamoorthi Anbazhagan',
    'email': 'dhatcha2006@shipinterns.edu',
    'role': 'student',
    'cohort': 'Spring 2026 Full Stack Cohort',
}

ROLE_DEFAULTS = (
    ('mentor', 'mentor', 'Sarah Jenkins'),
    ('admin', 'admin', 'System Admin'),
    ('hr', 'employee', 'Enterprise Talent Partner'),
    ('emp', 'employee', 'Enterprise Talent Partner'),
)


ROLE_DASHBOARD = {
    'mentor': 'mentor_dashboard',
    'admin': 'admin_dashboard',
    'employee': 'employee_portal',
    'student': 'student_dashboard',
}


def resolve_role(email):
    lowered = email.lower()
    for keyword, role, default_name in ROLE_DEFAULTS:
        if keyword in lowered:
            return role, default_name
    return 'student', DEFAULT_USER['name']


@app.context_processor
def inject_user():
    session_user = session.get('user')
    user = session_user or DEFAULT_USER
    role = user.get('role', 'student')
    return {
        'current_user': user,
        'is_logged_in': bool(session_user),
        'dashboard_endpoint': ROLE_DASHBOARD.get(role, 'student_dashboard'),
    }

# --- PUBLIC ROUTES ---
@app.route('/')
def home():
    return render_template('public/index.html')

@app.route('/about')
def about():
    return render_template('public/about.html')

@app.route('/programs')
def programs():
    return render_template('public/programs.html')

@app.route('/internships')
def internships():
    return render_template('public/internships.html')

@app.route('/contact')
def contact():
    return render_template('public/contact.html')

@app.route('/careers')
def careers():
    return render_template('public/careers.html')

# --- AUTH ROUTES ---
@app.route('/auth/login')
def login():
    return render_template('auth/login.html')

@app.route('/auth/register')
def register():
    return render_template('auth/register.html')

@app.route('/auth/forgot-password')
def forgot_password():
    return render_template('auth/forgot_password.html')

# --- STUDENT ROUTES ---
@app.route('/student/dashboard')
def student_dashboard():
    return render_template('student/dashboard.html')

@app.route('/student/profile')
def student_profile():
    return render_template('student/profile.html')

@app.route('/student/apply')
def student_apply():
    return render_template('student/apply.html')

@app.route('/student/application-status')
def student_application_status():
    return render_template('student/application_status.html')

@app.route('/student/courses')
def student_courses():
    return render_template('student/courses.html')

@app.route('/student/courses/<int:course_id>')
def student_course_details(course_id):
    return render_template('student/course_details.html', course_id=course_id)

@app.route('/student/roadmap')
def student_roadmap():
    return render_template('student/roadmap.html')

@app.route('/student/lesson')
def student_lesson():
    return render_template('student/lesson.html')

@app.route('/student/progress')
def student_progress():
    return render_template('student/progress.html')

@app.route('/student/assignments')
def student_assignments():
    return render_template('student/assignments.html')

@app.route('/student/assignments/<int:assignment_id>/submit')
def student_assignment_submit(assignment_id):
    return render_template('student/assignment_submit.html', assignment_id=assignment_id)

@app.route('/student/coding-assessment')
def student_coding_assessment():
    return render_template('student/coding_assessment.html')

@app.route('/student/quiz')
def student_quiz():
    return render_template('student/quiz.html')

@app.route('/student/attendance')
def student_attendance():
    return render_template('student/attendance.html')

@app.route('/student/daily-report')
def student_daily_report():
    return render_template('student/daily_report.html')

@app.route('/student/evaluations')
def student_evaluations():
    return render_template('student/evaluations.html')

@app.route('/student/analytics')
def student_analytics():
    return render_template('student/analytics.html')

# --- MENTOR ROUTES ---
@app.route('/mentor/dashboard')
def mentor_dashboard():
    return render_template('mentor/dashboard.html')

@app.route('/mentor/allocations')
def mentor_allocations():
    return render_template('mentor/allocations.html')

@app.route('/mentor/feedback')
def mentor_feedback():
    return render_template('mentor/feedback.html')

# --- PROJECTS & COLLABORATION ROUTES ---
@app.route('/projects/dashboard')
def project_dashboard():
    return render_template('projects/dashboard.html')

@app.route('/projects/tasks')
def project_tasks():
    return render_template('projects/tasks.html')

@app.route('/projects/github-submit')
def github_submit():
    return render_template('projects/github_submit.html')

@app.route('/projects/zoom-meet')
def zoom_meet():
    return render_template('projects/zoom_meet.html')

@app.route('/projects/google-meet')
def google_meet():
    return render_template('projects/google_meet.html')

# --- CERTIFICATES ---
@app.route('/certificates/view/<cert_id>')
def certificate_view(cert_id):
    return render_template('certificates/view.html', cert_id=cert_id)

@app.route('/certificates/verify')
@app.route('/certificates/verify/<cert_id>')
def certificate_verify(cert_id=None):
    return render_template('certificates/verify.html', cert_id=cert_id)

# --- ADMIN & HR PORTALS ---
@app.route('/admin/dashboard')
def admin_dashboard():
    return render_template('admin/dashboard.html')

@app.route('/employee/portal')
def employee_portal():
    return render_template('employee/portal.html')

# API endpoints
@app.route('/api/v1/health')
def api_health():
    return jsonify({
        'status': 'healthy',
        'service': 'ShipInterns API',
        'version': '1.0.0',
    })


@app.route('/api/v1/auth/login', methods=['POST'])
def api_login():
    data = request.get_json(silent=True) or {}
    email = (data.get('email') or '').strip()
    name = (data.get('name') or '').strip()

    role, default_name = resolve_role(email)
    user_info = {
        **DEFAULT_USER,
        'name': name or default_name,
        'email': email or DEFAULT_USER['email'],
        'role': role,
    }
    session['user'] = user_info

    return jsonify({
        'success': True,
        'token': f'sf_token_{os.urandom(12).hex()}',
        'user': user_info,
    })


@app.route('/api/v1/auth/logout', methods=['POST'])
def api_logout():
    session.pop('user', None)
    return jsonify({'success': True})


@app.route('/api/v1/auth/register', methods=['POST'])
def api_register():
    data = request.get_json(silent=True) or {}
    return jsonify({
        'success': True,
        'message': 'Account created.',
        'user': data,
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
