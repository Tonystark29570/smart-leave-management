from datetime import date, datetime
from app.database import db
from app.models import LeaveRequest, LeaveBalance

VALID_LEAVE_TYPES = ['Casual Leave', 'Sick Leave', 'Earned Leave']

def calculate_leave_days(start_date: date, end_date: date) -> int:
    """Calculate inclusive calendar days between start_date and end_date."""
    if start_date > end_date:
        return 0
    return (end_date - start_date).days + 1

def validate_leave_request(employee_id: int, leave_type: str, start_date: date, end_date: date, reason: str):
    """
    Validates leave request according to business rules.
    Returns (is_valid: bool, error_message: str, total_days: int)
    """
    if not leave_type or leave_type not in VALID_LEAVE_TYPES:
        return False, "Invalid leave type.", 0

    if not reason or not reason.strip():
        return False, "Reason is mandatory.", 0

    if start_date > end_date:
        return False, "Start date cannot be after end date.", 0

    today = date.today()
    if start_date < today:
        return False, "Leave cannot be requested for a past date.", 0

    total_days = calculate_leave_days(start_date, end_date)
    if total_days <= 0:
        return False, "Invalid leave date range.", 0

    # Rule: Employees cannot apply for more than 3 consecutive Casual Leave days
    if leave_type == 'Casual Leave' and total_days > 3:
        return False, "Employees cannot apply for more than 3 consecutive Casual Leave days.", 0

    # Balance check
    balance = LeaveBalance.query.filter_by(user_id=employee_id).first()
    if not balance:
        return False, "Leave balance record not found for employee.", 0

    available = balance.get_balance(leave_type)
    if total_days > available:
        return False, f"Insufficient balance for {leave_type}. Requested: {total_days}, Available: {available}.", 0

    # Overlap check (PENDING or APPROVED)
    overlapping = LeaveRequest.query.filter(
        LeaveRequest.employee_id == employee_id,
        LeaveRequest.status.in_(['PENDING', 'APPROVED']),
        LeaveRequest.start_date <= end_date,
        LeaveRequest.end_date >= start_date
    ).first()

    if overlapping:
        return False, "You already have an active or pending leave request for the specified dates.", 0

    return True, "", total_days

def create_leave_request(employee_id: int, leave_type: str, start_date: date, end_date: date, reason: str):
    is_valid, error, total_days = validate_leave_request(employee_id, leave_type, start_date, end_date, reason)
    if not is_valid:
        return False, error, None

    request = LeaveRequest(
        employee_id=employee_id,
        leave_type=leave_type,
        start_date=start_date,
        end_date=end_date,
        total_days=total_days,
        reason=reason.strip(),
        status='PENDING'
    )
    db.session.add(request)
    db.session.commit()
    return True, "Leave request submitted successfully.", request

def cancel_leave_request(request_id: int, employee_id: int):
    req = LeaveRequest.query.filter_by(id=request_id, employee_id=employee_id).first()
    if not req:
        return False, "Leave request not found or unauthorized."

    if req.status != 'PENDING':
        return False, "Only pending leave requests can be cancelled."

    req.status = 'CANCELLED'
    db.session.commit()
    return True, "Leave request cancelled successfully."

def approve_leave_request(request_id: int, manager_comment: str = None):
    req = db.session.get(LeaveRequest, request_id)
    if not req:
        return False, "Leave request not found."

    if req.status != 'PENDING':
        return False, f"Cannot approve request with status '{req.status}'."

    balance = LeaveBalance.query.filter_by(user_id=req.employee_id).first()
    if not balance:
        return False, "Employee balance record not found."

    available = balance.get_balance(req.leave_type)
    if req.total_days > available:
        return False, f"Cannot approve: Employee balance is insufficient ({available} days available, {req.total_days} requested)."

    # Deduct balance on approval
    balance.deduct_balance(req.leave_type, req.total_days)

    req.status = 'APPROVED'
    if manager_comment:
        req.manager_comment = manager_comment.strip()
    db.session.commit()
    return True, "Leave request approved successfully."

def reject_leave_request(request_id: int, manager_comment: str):
    if not manager_comment or not manager_comment.strip():
        return False, "Rejection reason is mandatory."

    req = db.session.get(LeaveRequest, request_id)
    if not req:
        return False, "Leave request not found."

    if req.status != 'PENDING':
        return False, f"Cannot reject request with status '{req.status}'."

    req.status = 'REJECTED'
    req.manager_comment = manager_comment.strip()
    db.session.commit()
    return True, "Leave request rejected successfully."
