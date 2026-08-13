import pytest
from datetime import date, timedelta
from app import create_app
from app.database import db
from app.models import User, LeaveRequest

@pytest.fixture
def app():
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'SECRET_KEY': 'test-secret-key'
    })
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_unauthenticated_access_redirects(client):
    res1 = client.get('/dashboard')
    assert res1.status_code == 302
    assert '/login' in res1.location

    res2 = client.get('/manager/dashboard')
    assert res2.status_code == 302
    assert '/login' in res2.location

def test_employee_cannot_access_manager_dashboard(client):
    client.post('/register', data={'name': 'Emp', 'email': 'emp@tactive.com', 'password': 'Pass', 'role': 'employee'})
    client.post('/login', data={'email': 'emp@tactive.com', 'password': 'Pass'})

    res = client.get('/manager/dashboard', follow_redirects=True)
    assert b"Unauthorized access" in res.data

def test_employee_cannot_approve_leave(client, app):
    # Setup employee 1, employee 2, manager
    client.post('/register', data={'name': 'Emp1', 'email': 'e1@tactive.com', 'password': 'Pass', 'role': 'employee'})
    client.post('/register', data={'name': 'Emp2', 'email': 'e2@tactive.com', 'password': 'Pass', 'role': 'employee'})

    # Emp1 submits leave request
    client.post('/login', data={'email': 'e1@tactive.com', 'password': 'Pass'})
    today = date.today()
    client.post('/leave/apply', data={
        'leave_type': 'Casual Leave',
        'start_date': (today + timedelta(days=1)).strftime('%Y-%m-%d'),
        'end_date': (today + timedelta(days=2)).strftime('%Y-%m-%d'),
        'reason': 'Test'
    })
    client.get('/logout')

    with app.app_context():
        req = LeaveRequest.query.first()
        req_id = req.id

    # Emp2 logs in and tries to approve Emp1's leave request
    client.post('/login', data={'email': 'e2@tactive.com', 'password': 'Pass'})
    res = client.post(f'/manager/request/{req_id}/approve', follow_redirects=True)

    assert b"Unauthorized access" in res.data

    with app.app_context():
        req = db.session.get(LeaveRequest, req_id)
        assert req.status == 'PENDING'

def test_employee_data_isolation(client, app):
    client.post('/register', data={'name': 'Emp1', 'email': 'e1@tactive.com', 'password': 'Pass', 'role': 'employee'})
    client.post('/register', data={'name': 'Emp2', 'email': 'e2@tactive.com', 'password': 'Pass', 'role': 'employee'})

    # Emp1 submits leave request
    client.post('/login', data={'email': 'e1@tactive.com', 'password': 'Pass'})
    today = date.today()
    client.post('/leave/apply', data={
        'leave_type': 'Casual Leave',
        'start_date': (today + timedelta(days=1)).strftime('%Y-%m-%d'),
        'end_date': (today + timedelta(days=2)).strftime('%Y-%m-%d'),
        'reason': 'Private personal medical reason'
    })
    client.get('/logout')

    with app.app_context():
        req = LeaveRequest.query.first()
        req_id = req.id

    # Emp2 logs in and tries to access Emp1's request details directly via URL
    client.post('/login', data={'email': 'e2@tactive.com', 'password': 'Pass'})
    res = client.get(f'/leave/{req_id}', follow_redirects=True)

    assert b"Unauthorized access to requested leave details" in res.data
