import pytest
from app import app


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


def test_api_health(client):
    response = client.get('/api/v1/health')
    assert response.status_code == 200
    assert response.get_json()['status'] == 'healthy'


def test_home_page(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'ShipInterns' in response.data


def test_public_pages(client):
    for route in ['/about', '/programs', '/contact', '/careers', '/internships']:
        response = client.get(route)
        assert response.status_code == 200
        assert b'ShipInterns' in response.data


def test_auth_pages(client):
    for route in ['/auth/login', '/auth/register', '/auth/forgot-password']:
        response = client.get(route)
        assert response.status_code == 200
        assert b'ShipInterns' in response.data


def test_student_pages(client):
    routes = [
        '/student/dashboard',
        '/student/profile',
        '/student/apply',
        '/student/application-status',
        '/student/courses',
        '/student/courses/101',
        '/student/roadmap',
        '/student/lesson',
        '/student/assignments',
        '/student/assignments/402/submit',
        '/student/coding-assessment',
        '/student/quiz',
        '/student/attendance',
        '/student/daily-report',
        '/student/evaluations',
        '/student/analytics',
    ]
    for route in routes:
        assert client.get(route).status_code == 200


def test_mentor_admin_hr_pages(client):
    for route in ['/mentor/dashboard', '/mentor/allocations', '/mentor/feedback', '/admin/dashboard', '/employee/portal']:
        assert client.get(route).status_code == 200


def test_projects_and_certificates(client):
    routes = [
        '/projects/dashboard',
        '/projects/tasks',
        '/projects/github-submit',
        '/projects/zoom-meet',
        '/projects/google-meet',
        '/certificates/view/SF-2026-88412',
        '/certificates/verify',
        '/certificates/verify/SF-2026-88412',
    ]
    for route in routes:
        assert client.get(route).status_code == 200


def test_auth_login_and_logout(client):
    res = client.post('/api/v1/auth/login', json={'email': 'sarah@mentor.shipinterns.edu', 'password': 'test'})
    assert res.status_code == 200
    data = res.get_json()
    assert data['success'] is True
    assert data['user']['role'] == 'mentor'
    assert 'token' in data

    out = client.post('/api/v1/auth/logout')
    assert out.status_code == 200
    assert out.get_json()['success'] is True
