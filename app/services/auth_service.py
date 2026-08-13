from functools import wraps
from flask import session, redirect, url_for, flash, request
from app.models import User, LeaveBalance
from app.database import db

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash("Please log in to access this page.", "warning")
                return redirect(url_for('auth.login'))
            if session.get('user_role') != role:
                flash("Unauthorized access. You do not have permission to view this page.", "danger")
                if session.get('user_role') == 'manager':
                    return redirect(url_for('manager.dashboard'))
                return redirect(url_for('employee.dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def register_user(name, email, password, role='employee'):
    if not name or not email or not password:
        return False, "All fields are required."
    
    existing_user = User.query.filter_by(email=email.strip().lower()).first()
    if existing_user:
        return False, "Email address is already registered."

    user = User(
        name=name.strip(),
        email=email.strip().lower(),
        role=role if role in ['employee', 'manager'] else 'employee'
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    # Initialize leave balance for employees
    if user.role == 'employee':
        balance = LeaveBalance(user_id=user.id, casual_leave=12, sick_leave=10, earned_leave=15)
        db.session.add(balance)
        db.session.commit()

    return True, "Registration successful. Please log in."

def authenticate_user(email, password):
    if not email or not password:
        return None, "Email and password are required."
    
    user = User.query.filter_by(email=email.strip().lower()).first()
    if not user or not user.check_password(password):
        return None, "Invalid email or password."

    return user, "Login successful."
