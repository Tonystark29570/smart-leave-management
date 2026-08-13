import os
from flask import Flask
from app.database import db

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)

    # App configuration
    app.config.from_mapping(
        SECRET_KEY=os.environ.get('SECRET_KEY', 'tactive-smart-leave-secret-key-2026'),
        SQLALCHEMY_DATABASE_URI=os.environ.get('DATABASE_URL', f"sqlite:///{os.path.join(app.instance_path, 'smart_leave.db')}"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config is not None:
        app.config.update(test_config)

    # Ensure instance directory exists
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError:
        pass

    # Init database
    db.init_app(app)

    # Register blueprints
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.employee import employee_bp
    from app.routes.manager import manager_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(employee_bp)
    app.register_blueprint(manager_bp)

    # Seed default data on start
    with app.app_context():
        db.create_all()
        seed_initial_data()

    return app

def seed_initial_data():
    from app.models import User, LeaveBalance
    from app.services.auth_service import register_user

    # Seed Default Manager
    if not User.query.filter_by(email='manager@tactive.com').first():
        register_user("Default Manager", "manager@tactive.com", "Manager@123", role="manager")

    # Seed Default Employee
    if not User.query.filter_by(email='employee@tactive.com').first():
        register_user("Default Employee", "employee@tactive.com", "Employee@123", role="employee")
