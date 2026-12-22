import pytest
from app import create_app
from app.extensions import db
from app.models import Course, InternshipProgram, Student


@pytest.fixture
def client():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def register_and_login(client, name, email, role='student', **extra):
    res = client.post('/api/v1/auth/register', json={
        'name': name,
        'email': email,
        'password': 'Password123!',
        'role': role,
        **extra,
    })
    assert res.status_code == 201
    return res.get_json()['token'], res.get_json()['user']


def test_health_and_auth_rbac(client):
    assert client.get('/api/v1/health').status_code == 200

    student_tok, _ = register_and_login(client, 'Alice', 'alice@edu.test', 'student', skills=['Python', 'Flask'])
    mentor_tok, _ = register_and_login(client, 'Sarah', 'sarah@mentor.test', 'mentor', expertise=['Python', 'Flask'])
    admin_tok, _ = register_and_login(client, 'Admin', 'admin@ship.test', 'admin')

    # Student cannot create program
    r_forbidden = client.post(
        '/api/v1/programs',
        json={'title': 'Cloud SRE'},
        headers={'Authorization': f'Bearer {student_tok}'},
    )
    assert r_forbidden.status_code == 403

    # Admin can create program
    r_prog = client.post(
        '/api/v1/programs',
        json={'title': 'Cloud SRE', 'domain': 'cloud'},
        headers={'Authorization': f'Bearer {admin_tok}'},
    )
    assert r_prog.status_code == 201
    prog_id = r_prog.get_json()['program']['id']

    # Student applies
    r_app = client.post(
        '/api/v1/applications',
        json={'program_id': prog_id, 'statement': 'Ready to ship!'},
        headers={'Authorization': f'Bearer {student_tok}'},
    )
    assert r_app.status_code == 201

    # Mentor allocates student
    student_id = Student.query.first().id
    r_alloc = client.post(
        '/api/v1/mentors/allocate',
        json={'student_id': student_id},
        headers={'Authorization': f'Bearer {mentor_tok}'},
    )
    assert r_alloc.status_code == 201


def test_end_to_end_learning_and_certificate(client):
    student_tok, _ = register_and_login(client, 'Bob', 'bob@edu.test', 'student', skills=['Python'])
    mentor_tok, _ = register_and_login(client, 'Sarah', 'sarah@mentor.test', 'mentor')
    hr_tok, _ = register_and_login(client, 'HR', 'hr@corp.test', 'employee')

    # Course + PR + Attendance + Daily Report
    r_course = client.post(
        '/api/v1/courses',
        json={'code': 'CS-401', 'title': 'Microservices'},
        headers={'Authorization': f'Bearer {mentor_tok}'},
    )
    assert r_course.status_code == 201

    r_pr = client.post(
        '/api/v1/github/submit',
        json={'repository': 'shipinterns/order-service', 'branch': 'feat/pool', 'pr_number': 42},
        headers={'Authorization': f'Bearer {student_tok}'},
    )
    assert r_pr.status_code == 201

    r_att = client.post('/api/v1/attendance', json={}, headers={'Authorization': f'Bearer {student_tok}'})
    assert r_att.status_code == 201

    r_dwr = client.post(
        '/api/v1/daily-reports',
        json={'hours_logged': 7.0, 'accomplished': 'Built connection pool'},
        headers={'Authorization': f'Bearer {student_tok}'},
    )
    assert r_dwr.status_code == 201

    student_id = Student.query.first().id
    r_eval = client.post(
        '/api/v1/evaluations',
        json={'student_id': student_id, 'deliverable': 'PR #42', 'comments': 'Clean code'},
        headers={'Authorization': f'Bearer {mentor_tok}'},
    )
    assert r_eval.status_code == 201

    r_cert = client.post(
        '/api/v1/certificates',
        json={'student_id': student_id, 'final_score': 96.0},
        headers={'Authorization': f'Bearer {mentor_tok}'},
    )
    assert r_cert.status_code == 201
    cert_code = r_cert.get_json()['certificate']['cert_code']

    # Public verification
    r_verify = client.get(f'/api/v1/certificates/verify/{cert_code}')
    assert r_verify.status_code == 200
    assert r_verify.get_json()['valid'] is True

    # HR candidate listing
    r_hr = client.get('/api/v1/hr/candidates', headers={'Authorization': f'Bearer {hr_tok}'})
    assert r_hr.status_code == 200
    assert len(r_hr.get_json()['candidates']) == 1
