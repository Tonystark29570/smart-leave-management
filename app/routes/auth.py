from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.services.auth_service import register_user, authenticate_user, login_required

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        if session.get('user_role') == 'manager':
            return redirect(url_for('manager.dashboard'))
        return redirect(url_for('employee.dashboard'))

    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role', 'employee')

        success, message = register_user(name, email, password, role)
        if success:
            flash(message, "success")
            return redirect(url_for('auth.login'))
        else:
            flash(message, "danger")

    return render_template('auth/register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        if session.get('user_role') == 'manager':
            return redirect(url_for('manager.dashboard'))
        return redirect(url_for('employee.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user, message = authenticate_user(email, password)
        if user:
            session['user_id'] = user.id
            session['user_name'] = user.name
            session['user_email'] = user.email
            session['user_role'] = user.role
            flash(f"Welcome back, {user.name}!", "success")

            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)

            if user.role == 'manager':
                return redirect(url_for('manager.dashboard'))
            return redirect(url_for('employee.dashboard'))
        else:
            flash(message, "danger")

    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for('auth.login'))
