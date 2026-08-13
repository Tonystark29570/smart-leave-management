# 📊 Presentation Outline — Smart Leave Management System

## Slide 1: Title Slide
- **Title**: Smart Leave Management & Approval System
- **Subtitle**: Tactive AI-Powered QA Automation, Documentation & Software Engineering Assessment
- **Presenter**: Software Engineering & QA Candidate
- **Tech Stack**: Python (Flask), SQLite, Jinja2, pytest, Playwright

---

## Slide 2: Problem Statement
- **Challenges in Traditional Leave Systems**:
  - Manual tracking causes error-prone leave balance recordkeeping.
  - Absence of strict server-side validation leads to past-date and overlapping leave approvals.
  - Lack of authorization isolation allows employees to access peer records.
  - Poor auditability during manager approval or rejection.

---

## Slide 3: The Solution
- **Smart Leave Management System**:
  - Fully automated, role-based employee leave portal and manager dashboard.
  - 100% server-enforced business validation rules.
  - Automated balance deduction on manager approval.
  - Full audit logging with mandatory rejection reasons.

---

## Slide 4: Core Key Features
- **Employee Capabilities**: Registration, login, balance tracking, date range leave application, pending cancellation.
- **Manager Capabilities**: Pending request dashboard, employee info review, one-click approval, mandatory comment rejection.
- **Leave Types**: Casual Leave (12), Sick Leave (10), Earned Leave (15).

---

## Slide 5: Modular System Architecture
- **Layered Design**: Clean separation between Presentation (Jinja2/CSS), Control (Blueprints), Business Domain (`leave_service`), and Data (`Flask-SQLAlchemy`).
- **State Machine**: Clear status lifecycle (`PENDING` -> `APPROVED` / `REJECTED` / `CANCELLED`).

---

## Slide 6: Database & Data Modeling
- **Relational Schema**: `users`, `leave_balances`, and `leave_requests`.
- **Integrity Constraints**: Foreign keys, unique email index, non-null mandatory fields.
- **Security**: Zero plain-text passwords (scrypt password hashing).

---

## Slide 7: QA Automation & Deliberate RED Test
- **Testing Strategy**: Multi-tiered coverage using `pytest` unit/integration tests and `Playwright` E2E browser automation.
- **Deliberate RED Test Evidence**: Commented out balance deduction logic on manager approval, triggering `assert 12 == 9` failure in `test_leave_approval.py`. Proved test suite catches regressions.

---

## Slide 8: AI Feature Change Loop
- **New Requirement**: Restricted employees from applying for >3 consecutive Casual Leave days.
- **AI Iteration**:
  - Implemented rule in `leave_service.py`.
  - Discovered regression in `test_apply_leave_overlapping_requests` fixture.
  - Diagnosed root cause autonomously, updated test fixture, and achieved 100% test recovery (26 passed).

---

## Slide 9: Security Architecture
- **Security Principles**:
  - Password hashing with Werkzeug scrypt.
  - Role-Based Access Control (`@login_required`, `@role_required`).
  - Parameterized ORM queries (impenetrable to SQL Injection).
  - Strict employee data access isolation.

---

## Slide 10: Results & Future Improvements
- **Results**: Fully functional web application with 26 passing automated tests and clean documentation.
- **Future Improvements**:
  - Integration with corporate SSO (OAuth / SAML).
  - Public holiday calendar awareness.
  - Email / Slack notification webhooks on leave approval.
