from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from app.database import db

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='employee')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    balance = db.relationship('LeaveBalance', backref='user', uselist=False, cascade="all, delete-orphan")
    requests = db.relationship('LeaveRequest', backref='employee', lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role
        }

class LeaveBalance(db.Model):
    __tablename__ = 'leave_balances'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    casual_leave = db.Column(db.Integer, nullable=False, default=12)
    sick_leave = db.Column(db.Integer, nullable=False, default=10)
    earned_leave = db.Column(db.Integer, nullable=False, default=15)

    def get_balance(self, leave_type):
        if leave_type == 'Casual Leave':
            return self.casual_leave
        elif leave_type == 'Sick Leave':
            return self.sick_leave
        elif leave_type == 'Earned Leave':
            return self.earned_leave
        return 0

    def deduct_balance(self, leave_type, days):
        if leave_type == 'Casual Leave':
            self.casual_leave -= days
        elif leave_type == 'Sick Leave':
            self.sick_leave -= days
        elif leave_type == 'Earned Leave':
            self.earned_leave -= days

class LeaveRequest(db.Model):
    __tablename__ = 'leave_requests'

    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    leave_type = db.Column(db.String(30), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    total_days = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='PENDING')
    manager_comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
