import json
import os
from datetime import date
from werkzeug.utils import secure_filename
from flask import Flask, jsonify, redirect, render_template, request, send_from_directory, session, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, 'instance', 'shipinterns_data.json')

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'frontend', 'templates'),
    static_folder=os.path.join(BASE_DIR, 'frontend', 'static'),
    static_url_path='/static',
)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'shipinterns-dev-secret-key-2026')
app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'instance', 'uploads')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


def _load_store():
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError):
            pass
    return {'users': {}, 'progress': {}}


def _save_store(store):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(store, f, indent=2)


def _default_progress(is_new=True):
    if is_new:
        return {
            'active_sprint': 1,
            'assignments_done': 0,
            'attendance_days': 0,
            'checked_in_dates': [],
            'reports': [],
            'linkedin': '',
            'portfolio': '',
        }
    return {
        'active_sprint': 4,
        'assignments_done': 14,
        'attendance_days': 30,
        'checked_in_dates': [],
        'reports': [
            {
                'date': '2026-03-30',
                'hours': 6.5,
                'accomplished': 'Tuned PostgreSQL pool settings in SQLAlchemy with PgBouncer.',
                'status': 'Approved',
            }
        ],
        'linkedin': '',
        'portfolio': '',
    }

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

REGISTERED_USERS = {}

DEMO_EMAILS = {
    'dhatcha2006@shipinterns.edu',
    'sarah.jenkins@mentor.shipinterns.edu',
    'admin@shipinterns.edu',
    'hr.partner@shipinterns.edu',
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
    email = (user.get('email') or '').lower()

    store = _load_store()
    is_new = email in store.get('users', {})
    prog = store.get('progress', {}).get(email) or _default_progress(is_new=is_new)

    sprints_done = max(0, prog.get('active_sprint', 1) - 1)
    course_pct = round((sprints_done / 8) * 100, 1)
    att_days = prog.get('attendance_days', 0)
    att_rate = round(min(100.0, (att_days / max(att_days, 1)) * 100.0), 1) if att_days > 0 else 0.0

    pending_users = [
        {k: v for k, v in u.items() if k != 'password'}
        for u in store.get('users', {}).values()
        if u.get('status') == 'pending'
    ]

    return {
        'current_user': user,
        'is_logged_in': bool(session_user),
        'dashboard_endpoint': ROLE_DASHBOARD.get(role, 'student_dashboard'),
        'pending_users': pending_users,
        'user_progress': {
            **prog,
            'course_pct': course_pct,
            'att_rate': att_rate,
        },
    }


@app.before_request
def enforce_role_routes():
    session_user = session.get('user')
    if not session_user:
        return None
    role = session_user.get('role', 'student')
    path = request.path

    if path.startswith('/student/') and role != 'student':
        # Mentors/HR can still view a student's Skill Passport
        if path == '/student/profile' and role in ('mentor', 'employee', 'admin'):
            return None
        return redirect(url_for(ROLE_DASHBOARD.get(role, 'student_dashboard')))
    if path.startswith('/mentor/') and role not in ('mentor', 'admin'):
        return redirect(url_for(ROLE_DASHBOARD.get(role, 'student_dashboard')))
    if path.startswith('/admin/') and role != 'admin':
        return redirect(url_for(ROLE_DASHBOARD.get(role, 'student_dashboard')))
    if path.startswith('/employee/') and role not in ('employee', 'admin'):
        return redirect(url_for(ROLE_DASHBOARD.get(role, 'student_dashboard')))
    return None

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
    email = (data.get('email') or '').strip().lower()
    name = (data.get('name') or '').strip()
    password = data.get('password') or ''

    store = _load_store()
    registered = store.get('users', {}).get(email)
    if registered:
        if registered.get('password') and password and registered['password'] != password:
            return jsonify({'success': False, 'message': 'Invalid password'}), 401
        if registered.get('status') == 'pending':
            return jsonify({'success': False, 'message': 'Account pending admin approval.'}), 403
        if registered.get('status') == 'rejected':
            return jsonify({'success': False, 'message': 'Account was not approved.'}), 403
        user_info = {
            **DEFAULT_USER,
            'id': registered['id'],
            'name': registered['name'],
            'email': registered['email'],
            'role': registered['role'],
            'track': registered.get('track', 'Full-Stack Python'),
        }
    else:
        if email not in DEMO_EMAILS:
            return jsonify({'success': False, 'message': 'Account not found. Please register first.'}), 401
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


@app.route('/api/v1/uploads/<path:filename>')
def api_uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


@app.route('/api/v1/auth/register', methods=['POST'])
def api_register():
    if request.content_type and 'multipart/form-data' in request.content_type:
        data = request.form
        file_obj = request.files.get('document')
    else:
        data = request.get_json(silent=True) or {}
        file_obj = None

    email = (data.get('email') or '').strip().lower()
    name = (data.get('name') or '').strip()
    password = data.get('password') or ''
    if not email or not name:
        return jsonify({'success': False, 'message': 'Name and email are required'}), 400

    doc_name = ''
    doc_url = ''
    if file_obj and file_obj.filename:
        safe_name = f"{os.urandom(4).hex()}_{secure_filename(file_obj.filename)}"
        file_obj.save(os.path.join(app.config['UPLOAD_FOLDER'], safe_name))
        doc_name = file_obj.filename
        doc_url = f"/api/v1/uploads/{safe_name}"

    store = _load_store()
    role, _ = resolve_role(email)
    store['users'][email] = {
        'id': 200 + len(store['users']) + 1,
        'name': name,
        'email': email,
        'role': data.get('role') or role,
        'track': data.get('track', 'Full-Stack Python'),
        'password': password,
        'document_name': doc_name,
        'document_url': doc_url,
        'status': 'pending',
    }
    store['progress'][email] = _default_progress(is_new=True)
    _save_store(store)

    return jsonify({
        'success': True,
        'message': 'Registration submitted. Waiting for admin approval.',
        'user': {k: v for k, v in store['users'][email].items() if k not in ('password',)},
    })


@app.route('/api/v1/admin/users/approve', methods=['POST'])
def api_admin_approve_user():
    data = request.get_json(silent=True) or {}
    email = (data.get('email') or '').strip().lower()
    action = data.get('action', 'approve')
    store = _load_store()
    user = store.get('users', {}).get(email)
    if not user:
        return jsonify({'success': False, 'message': 'User not found'}), 404
    user['status'] = 'approved' if action == 'approve' else 'rejected'
    _save_store(store)
    return jsonify({'success': True, 'status': user['status']})


@app.route('/api/v1/student/checkin', methods=['POST'])
def api_student_checkin():
    user = session.get('user') or DEFAULT_USER
    email = (user.get('email') or '').lower()
    today_str = date.today().isoformat()

    store = _load_store()
    prog = store['progress'].setdefault(email, _default_progress(is_new=email in store['users']))
    if today_str not in prog['checked_in_dates']:
        prog['checked_in_dates'].append(today_str)
        prog['attendance_days'] += 1
        _save_store(store)
    return jsonify({'success': True, 'attendance_days': prog['attendance_days']})


@app.route('/api/v1/student/daily-report', methods=['POST'])
def api_student_daily_report():
    user = session.get('user') or DEFAULT_USER
    email = (user.get('email') or '').lower()
    data = request.get_json(silent=True) or {}

    store = _load_store()
    prog = store['progress'].setdefault(email, _default_progress(is_new=email in store['users']))
    prog['reports'].insert(0, {
        'date': data.get('date') or date.today().isoformat(),
        'hours': data.get('hours') or 0,
        'accomplished': data.get('accomplished') or '',
        'status': 'Submitted',
    })
    _save_store(store)
    return jsonify({'success': True, 'reports': prog['reports']})


@app.route('/api/v1/student/profile-links', methods=['POST'])
def api_student_profile_links():
    user = session.get('user') or DEFAULT_USER
    email = (user.get('email') or '').lower()
    data = request.get_json(silent=True) or {}

    store = _load_store()
    prog = store['progress'].setdefault(email, _default_progress(is_new=email in store['users']))
    prog['linkedin'] = data.get('linkedin', '')
    prog['portfolio'] = data.get('portfolio', '')
    _save_store(store)
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
