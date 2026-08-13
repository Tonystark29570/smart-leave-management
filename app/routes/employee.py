from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.services.auth_service import login_required, role_required
from app.models import LeaveBalance, LeaveRequest
from app.services.leave_service import create_leave_request, cancel_leave_request

employee_bp = Blueprint('employee', __name__)

@employee_bp.route('/dashboard')
@login_required
@role_required('employee')
def dashboard():
    user_id = session['user_id']
    balance = LeaveBalance.query.filter_by(user_id=user_id).first()
    recent_requests = LeaveRequest.query.filter_by(employee_id=user_id).order_by(LeaveRequest.created_at.desc()).limit(5).all()
    
    return render_template('employee/dashboard.html', balance=balance, recent_requests=recent_requests)

@employee_bp.route('/leave/apply', methods=['GET', 'POST'])
@login_required
@role_required('employee')
def apply_leave():
    user_id = session['user_id']
    balance = LeaveBalance.query.filter_by(user_id=user_id).first()

    if request.method == 'POST':
        leave_type = request.form.get('leave_type')
        start_date_str = request.form.get('start_date')
        end_date_str = request.form.get('end_date')
        reason = request.form.get('reason')

        # Basic format checks
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date() if start_date_str else None
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date() if end_date_str else None
        except ValueError:
            flash("Invalid date format. Use YYYY-MM-DD.", "danger")
            return render_template('employee/apply_leave.html', balance=balance)

        if not start_date or not end_date:
            flash("Start date and end date are required.", "danger")
            return render_template('employee/apply_leave.html', balance=balance)

        success, message, req = create_leave_request(user_id, leave_type, start_date, end_date, reason)
        if success:
            flash(message, "success")
            return redirect(url_for('employee.leave_history'))
        else:
            flash(message, "danger")

    return render_template('employee/apply_leave.html', balance=balance)

@employee_bp.route('/leave/history')
@login_required
@role_required('employee')
def leave_history():
    user_id = session['user_id']
    requests = LeaveRequest.query.filter_by(employee_id=user_id).order_by(LeaveRequest.created_at.desc()).all()
    return render_template('employee/leave_history.html', requests=requests)

@employee_bp.route('/leave/<int:request_id>')
@login_required
def request_details(request_id):
    user_id = session['user_id']
    user_role = session.get('user_role')
    
    req = LeaveRequest.query.get_or_404(request_id)
    
    # Data access authorization check
    if user_role == 'employee' and req.employee_id != user_id:
        flash("Unauthorized access to requested leave details.", "danger")
        return redirect(url_for('employee.dashboard'))

    return render_template('employee/request_details.html', req=req)

@employee_bp.route('/leave/<int:request_id>/cancel', methods=['POST'])
@login_required
@role_required('employee')
def cancel_request(request_id):
    user_id = session['user_id']
    success, message = cancel_leave_request(request_id, user_id)
    if success:
        flash(message, "success")
    else:
        flash(message, "danger")
    return redirect(url_for('employee.leave_history'))
