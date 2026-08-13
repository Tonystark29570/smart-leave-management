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
def auth_employee(client):
    client.post('/register', data={
        'name': 'Emp One',
        'email': 'emp1@tactive.com',
        'password': 'Password123',
        'role': 'employee'
    })
    client.post('/login', data={'email': 'emp1@tactive.com', 'password': 'Password123'})

def test_apply_valid_leave(client, auth_employee):
    today = date.today()
    start_str = (today + timedelta(days=2)).strftime('%Y-%m-%d')
    end_str = (today + timedelta(days=4)).strftime('%Y-%m-%d')

    response = client.post('/leave/apply', data={
        'leave_type': 'Casual Leave',
        'start_date': start_str,
        'end_date': end_str,
        'reason': 'Family function attendance'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"submitted successfully" in response.data

    with client.application.app_context():
        user = User.query.filter_by(email='emp1@tactive.com').first()
        req = LeaveRequest.query.filter_by(employee_id=user.id).first()
        assert req is not None
        assert req.leave_type == 'Casual Leave'
        assert req.total_days == 3
        assert req.status == 'PENDING'

def test_apply_leave_past_date(client, auth_employee):
    past_date_str = (date.today() - timedelta(days=5)).strftime('%Y-%m-%d')
    end_str = (date.today() - timedelta(days=2)).strftime('%Y-%m-%d')

    response = client.post('/leave/apply', data={
        'leave_type': 'Sick Leave',
        'start_date': past_date_str,
        'end_date': end_str,
        'reason': 'Fever'
    }, follow_redirects=True)

    assert b"Leave cannot be requested for a past date" in response.data

def test_apply_leave_invalid_date_range(client, auth_employee):
    today = date.today()
    start_str = (today + timedelta(days=5)).strftime('%Y-%m-%d')
    end_str = (today + timedelta(days=2)).strftime('%Y-%m-%d')

    response = client.post('/leave/apply', data={
        'leave_type': 'Sick Leave',
        'start_date': start_str,
        'end_date': end_str,
        'reason': 'Invalid range test'
    }, follow_redirects=True)

    assert b"Start date cannot be after end date" in response.data

def test_apply_leave_missing_reason(client, auth_employee):
    today = date.today()
    start_str = (today + timedelta(days=2)).strftime('%Y-%m-%d')
    end_str = (today + timedelta(days=3)).strftime('%Y-%m-%d')

    response = client.post('/leave/apply', data={
        'leave_type': 'Casual Leave',
        'start_date': start_str,
        'end_date': end_str,
        'reason': '   '
    }, follow_redirects=True)

    assert b"Reason is mandatory" in response.data

def test_apply_leave_insufficient_balance(client, auth_employee):
    today = date.today()
    start_str = (today + timedelta(days=1)).strftime('%Y-%m-%d')
    # Sick leave initial balance is 10, requesting 15 days
    end_str = (today + timedelta(days=15)).strftime('%Y-%m-%d')

    response = client.post('/leave/apply', data={
        'leave_type': 'Sick Leave',
        'start_date': start_str,
        'end_date': end_str,
        'reason': 'Long medical treatment'
    }, follow_redirects=True)

    assert b"Insufficient balance" in response.data

def test_apply_leave_overlapping_requests(client, auth_employee):
    today = date.today()
    start1 = (today + timedelta(days=5)).strftime('%Y-%m-%d')
    end1 = (today + timedelta(days=7)).strftime('%Y-%m-%d')  # 3 days Casual Leave

    # First request
    client.post('/leave/apply', data={
        'leave_type': 'Casual Leave',
        'start_date': start1,
        'end_date': end1,
        'reason': 'Vacation'
    })

    # Overlapping request (days 6 to 8)
    start2 = (today + timedelta(days=6)).strftime('%Y-%m-%d')
    end2 = (today + timedelta(days=8)).strftime('%Y-%m-%d')

    response = client.post('/leave/apply', data={
        'leave_type': 'Earned Leave',
        'start_date': start2,
        'end_date': end2,
        'reason': 'Overlapping trip'
    }, follow_redirects=True)

    assert b"already have an active or pending leave request" in response.data

def test_cancel_pending_leave(client, auth_employee):
    today = date.today()
    start_str = (today + timedelta(days=3)).strftime('%Y-%m-%d')
    end_str = (today + timedelta(days=4)).strftime('%Y-%m-%d')

    client.post('/leave/apply', data={
        'leave_type': 'Earned Leave',
        'start_date': start_str,
        'end_date': end_str,
        'reason': 'Personal work'
    })

    with client.application.app_context():
        req = LeaveRequest.query.first()
        req_id = req.id

    response = client.post(f'/leave/{req_id}/cancel', follow_redirects=True)
    assert b"cancelled successfully" in response.data

    with client.application.app_context():
        req = db.session.get(LeaveRequest, req_id)
        assert req.status == 'CANCELLED'

def test_casual_leave_exceeds_three_days_fails(client, auth_employee):
    today = date.today()
    start_str = (today + timedelta(days=2)).strftime('%Y-%m-%d')
    end_str = (today + timedelta(days=5)).strftime('%Y-%m-%d')  # 4 days

    response = client.post('/leave/apply', data={
        'leave_type': 'Casual Leave',
        'start_date': start_str,
        'end_date': end_str,
        'reason': 'Extended personal trip'
    }, follow_redirects=True)

    assert b"Employees cannot apply for more than 3 consecutive Casual Leave days" in response.data

def test_casual_leave_three_days_succeeds(client, auth_employee):
    today = date.today()
    start_str = (today + timedelta(days=2)).strftime('%Y-%m-%d')
    end_str = (today + timedelta(days=4)).strftime('%Y-%m-%d')  # 3 days

    response = client.post('/leave/apply', data={
        'leave_type': 'Casual Leave',
        'start_date': start_str,
        'end_date': end_str,
        'reason': '3-day trip'
    }, follow_redirects=True)

    assert b"submitted successfully" in response.data

def test_sick_leave_exceeds_three_days_succeeds(client, auth_employee):
    today = date.today()
    start_str = (today + timedelta(days=2)).strftime('%Y-%m-%d')
    end_str = (today + timedelta(days=6)).strftime('%Y-%m-%d')  # 5 days Sick Leave

    response = client.post('/leave/apply', data={
        'leave_type': 'Sick Leave',
        'start_date': start_str,
        'end_date': end_str,
        'reason': 'Medical recovery'
    }, follow_redirects=True)

    assert b"submitted successfully" in response.data
