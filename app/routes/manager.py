from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.services.auth_service import login_required, role_required
from app.models import LeaveRequest, User
from app.services.leave_service import approve_leave_request, reject_leave_request

manager_bp = Blueprint('manager', __name__)

@manager_bp.route('/manager/dashboard')
@login_required
@role_required('manager')
def dashboard():
    pending_requests = LeaveRequest.query.filter_by(status='PENDING').order_by(LeaveRequest.created_at.asc()).all()
    all_requests = LeaveRequest.query.order_by(LeaveRequest.created_at.desc()).all()
    
    return render_template('manager/dashboard.html', pending_requests=pending_requests, all_requests=all_requests)

@manager_bp.route('/manager/request/<int:request_id>/approve', methods=['POST'])
@login_required
@role_required('manager')
def approve_request(request_id):
    comment = request.form.get('manager_comment', '')
    success, message = approve_leave_request(request_id, comment)
    if success:
        flash(message, "success")
    else:
        flash(message, "danger")
    return redirect(url_for('manager.dashboard'))

@manager_bp.route('/manager/request/<int:request_id>/reject', methods=['POST'])
@login_required
@role_required('manager')
def reject_request(request_id):
    comment = request.form.get('manager_comment', '')
    success, message = reject_leave_request(request_id, comment)
    if success:
        flash(message, "success")
    else:
        flash(message, "danger")
    return redirect(url_for('manager.dashboard'))
