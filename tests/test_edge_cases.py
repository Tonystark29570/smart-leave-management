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
def setup_user(client):
    client.post('/register', data={'name': 'Edge User', 'email': 'edge@tactive.com', 'password': 'Pass', 'role': 'employee'})
    client.post('/login', data={'email': 'edge@tactive.com', 'password': 'Pass'})

def test_single_day_leave_calculation(client, setup_user, app):
    today = date.today()
    target_date = (today + timedelta(days=2)).strftime('%Y-%m-%d')

    response = client.post('/leave/apply', data={
        'leave_type': 'Casual Leave',
        'start_date': target_date,
        'end_date': target_date,
        'reason': 'One day leave'
    }, follow_redirects=True)

    assert b"submitted successfully" in response.data

    with app.app_context():
        req = LeaveRequest.query.first()
        assert req.total_days == 1

def test_exact_balance_consumption(client, setup_user, app):
    # Employee has 10 days Sick Leave
    today = date.today()
    start_str = (today + timedelta(days=1)).strftime('%Y-%m-%d')
    end_str = (today + timedelta(days=10)).strftime('%Y-%m-%d')  # Exactly 10 days

    response = client.post('/leave/apply', data={
        'leave_type': 'Sick Leave',
        'start_date': start_str,
        'end_date': end_str,
        'reason': 'Recovery period'
    }, follow_redirects=True)

    assert b"submitted successfully" in response.data
    with app.app_context():
        req = LeaveRequest.query.first()
        assert req.total_days == 10

def test_xss_and_sql_injection_resilience(client, setup_user, app):
    today = date.today()
    start_str = (today + timedelta(days=1)).strftime('%Y-%m-%d')
    end_str = (today + timedelta(days=2)).strftime('%Y-%m-%d')

    malicious_reason = "<script>alert('xss')</script> ' OR '1'='1"

    response = client.post('/leave/apply', data={
        'leave_type': 'Casual Leave',
        'start_date': start_str,
        'end_date': end_str,
        'reason': malicious_reason
    }, follow_redirects=True)

    assert b"submitted successfully" in response.data

    with app.app_context():
        req = LeaveRequest.query.first()
        assert req.reason == malicious_reason
        # Ensure SQL injection failed to corrupt or elevate anything
        user = User.query.filter_by(email='edge@tactive.com').first()
        assert user is not None
