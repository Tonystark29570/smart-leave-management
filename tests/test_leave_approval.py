import pytest
from datetime import date, timedelta
from app import create_app
from app.database import db
from app.models import User, LeaveBalance, LeaveRequest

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

@pytest.fixture
def setup_users_and_request(client, app):
    # Register Employee
    client.post('/register', data={'name': 'Emp', 'email': 'emp@tactive.com', 'password': 'Pass', 'role': 'employee'})
    # Register Manager
    client.post('/register', data={'name': 'Mgr', 'email': 'mgr@tactive.com', 'password': 'Pass', 'role': 'manager'})

    # Employee submits leave request (Casual Leave, 3 days)
    today = date.today()
    start_str = (today + timedelta(days=2)).strftime('%Y-%m-%d')
    end_str = (today + timedelta(days=4)).strftime('%Y-%m-%d')

    client.post('/login', data={'email': 'emp@tactive.com', 'password': 'Pass'})
    client.post('/leave/apply', data={
        'leave_type': 'Casual Leave',
        'start_date': start_str,
        'end_date': end_str,
        'reason': 'Vacation trip'
    })
    client.get('/logout')

    with app.app_context():
        req = LeaveRequest.query.first()
        return req.id

def test_manager_approve_leave(client, setup_users_and_request, app):
    req_id = setup_users_and_request

    # Login as Manager
    client.post('/login', data={'email': 'mgr@tactive.com', 'password': 'Pass'})

    response = client.post(f'/manager/request/{req_id}/approve', data={
        'manager_comment': 'Approved! Have a great trip.'
    }, follow_redirects=True)

    assert b"approved successfully" in response.data

    with app.app_context():
        req = db.session.get(LeaveRequest, req_id)
        assert req.status == 'APPROVED'
        assert req.manager_comment == 'Approved! Have a great trip.'

        # Check balance reduced (Initial Casual Leave 12 - 3 = 9)
        balance = LeaveBalance.query.filter_by(user_id=req.employee_id).first()
        assert balance.casual_leave == 9

def test_manager_reject_leave_without_reason_fails(client, setup_users_and_request, app):
    req_id = setup_users_and_request
    client.post('/login', data={'email': 'mgr@tactive.com', 'password': 'Pass'})

    response = client.post(f'/manager/request/{req_id}/reject', data={
        'manager_comment': '   '
    }, follow_redirects=True)

    assert b"Rejection reason is mandatory" in response.data

    with app.app_context():
        req = db.session.get(LeaveRequest, req_id)
        assert req.status == 'PENDING'

def test_manager_reject_leave_success(client, setup_users_and_request, app):
    req_id = setup_users_and_request
    client.post('/login', data={'email': 'mgr@tactive.com', 'password': 'Pass'})

    response = client.post(f'/manager/request/{req_id}/reject', data={
        'manager_comment': 'Project deadline approaching, cannot grant leave.'
    }, follow_redirects=True)

    assert b"rejected successfully" in response.data

    with app.app_context():
        req = db.session.get(LeaveRequest, req_id)
        assert req.status == 'REJECTED'
        assert req.manager_comment == 'Project deadline approaching, cannot grant leave.'

        # Check balance NOT reduced (Initial Casual Leave 12 remains 12)
        balance = LeaveBalance.query.filter_by(user_id=req.employee_id).first()
        assert balance.casual_leave == 12
