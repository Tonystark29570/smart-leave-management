import pytest
from app import create_app
from app.database import db
from app.models import User, LeaveBalance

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

def test_user_registration(client):
    response = client.post('/register', data={
        'name': 'Test Alice',
        'email': 'alice@tactive.com',
        'password': 'Password123',
        'role': 'employee'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Registration successful" in response.data

    with client.application.app_context():
        user = User.query.filter_by(email='alice@tactive.com').first()
        assert user is not None
        assert user.name == 'Test Alice'
        assert user.role == 'employee'
        assert user.password_hash != 'Password123'  # Verify password hashing

        # Check balance initialized
        balance = LeaveBalance.query.filter_by(user_id=user.id).first()
        assert balance is not None
        assert balance.casual_leave == 12
        assert balance.sick_leave == 10
        assert balance.earned_leave == 15

def test_duplicate_registration_fails(client):
    client.post('/register', data={
        'name': 'Bob',
        'email': 'bob@tactive.com',
        'password': 'Password123',
        'role': 'employee'
    })

    response = client.post('/register', data={
        'name': 'Bob Duplicate',
        'email': 'bob@tactive.com',
        'password': 'Password456',
        'role': 'employee'
    }, follow_redirects=True)
    assert b"Email address is already registered" in response.data

def test_successful_login(client):
    client.post('/register', data={
        'name': 'Charlie',
        'email': 'charlie@tactive.com',
        'password': 'Password123',
        'role': 'employee'
    })

    response = client.post('/login', data={
        'email': 'charlie@tactive.com',
        'password': 'Password123'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Welcome back, Charlie!" in response.data

def test_login_invalid_password(client):
    client.post('/register', data={
        'name': 'David',
        'email': 'david@tactive.com',
        'password': 'Password123',
        'role': 'employee'
    })

    response = client.post('/login', data={
        'email': 'david@tactive.com',
        'password': 'WrongPassword'
    }, follow_redirects=True)

    assert b"Invalid email or password" in response.data

def test_logout(client):
    client.post('/register', data={
        'name': 'Eve',
        'email': 'eve@tactive.com',
        'password': 'Password123',
        'role': 'employee'
    })
    client.post('/login', data={'email': 'eve@tactive.com', 'password': 'Password123'})

    response = client.get('/logout', follow_redirects=True)
    assert b"logged out successfully" in response.data
