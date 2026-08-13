# ⚡ Smart Leave Management System

A production-grade, secure, modular **Smart Leave Management & Approval System** built using Python (Flask), SQLite, Jinja2, modern glassmorphism styling, and automated Playwright E2E browser testing. Created for the **Tactive AI-Powered QA Automation Assessment**.

---

## 📋 Table of Contents
- [Problem Statement](#-problem-statement)
- [Key Features](#-key-features)
- [Technology Stack](#-technology-stack)
- [System Architecture](#-system-architecture)
- [Project Structure](#-project-structure)
- [Installation & Setup](#-installation--setup)
- [Running the Application](#-running-the-application)
- [Running Automated Tests](#-running-automated-tests)
- [Demo Credentials](#-demo-credentials)
- [Deliberate RED Test & AI Change Loop](#-deliberate-red-test--ai-change-loop)
- [Security Architecture](#-security-architecture)
- [Known Limitations](#-known-limitations)

---

## 🎯 Problem Statement
Manual employee leave management processes lead to misplaced applications, double-booked schedules, unauthorized balance deductions, and lack of transparency. **Smart Leave Management System** automates the entire leave lifecycle—from validation and balance tracking to manager approvals and audit logging—ensuring 100% server-enforced business compliance.

---

## ✨ Key Features

### 👤 Employee Role
- **Account Registration & Authentication**: Secure account creation with Werkzeug password hashing.
- **Dynamic Leave Balances**: Real-time tracking of Casual Leave (12), Sick Leave (10), and Earned Leave (15).
- **Interactive Leave Application**: Automatic calculation of leave duration with start and end date controls.
- **Server Validation**: Automatic check for past dates, start > end date errors, mandatory reasons, balance sufficiency, overlapping requests, and the 3-day Casual Leave limit.
- **Leave History & Details**: Filterable audit trail of past requests.
- **Pending Request Cancellation**: One-click cancellation of pending requests without affecting balance.

### 👔 Manager Role
- **Approval Portal**: Centralized dashboard listing all pending employee applications.
- **Employee Context**: View applicant email, requested date range, total days, reason, and remaining balance.
- **One-Click Approval**: Automatic approval with instant employee balance deduction.
- **Mandatory Comment Rejection**: Rejection workflow requiring explicit manager feedback modal.
- **Complete Audit Trail**: Log of all historically processed requests across the organization.

---

## 🛠️ Technology Stack
- **Core**: Python 3.11, Flask 3.x
- **ORM & Database**: Flask-SQLAlchemy, SQLite (`smart_leave.db`)
- **Security**: Werkzeug (`scrypt` password hashing), Flask session management
- **Frontend**: HTML5, Vanilla CSS (Glassmorphism & Dynamic Tokens), Vanilla JavaScript
- **Test Automation**: `pytest`, `pytest-cov`, `playwright` (Python E2E Browser Testing)

---

## 🏗️ System Architecture

```text
[ Browser / Playwright Tests ]
           │
           ▼ (HTTP GET / POST)
┌────────────────────────────────────────────────────────┐
│               Flask Web Application                    │
├──────────────────┬──────────────────┬──────────────────┤
│ Auth Blueprint   │ Employee Blueprt │ Manager Blueprt  │
└────────┬─────────┴────────┬─────────┴────────┬─────────┘
         │                  │                  │
         ▼                  ▼                  ▼
┌────────────────────────────────────────────────────────┐
│     Domain Services (leave_service, auth_service)      │
└───────────────────────────┬────────────────────────────┘
                            │ (SQLAlchemy ORM)
                            ▼
               ┌────────────────────────┐
               │  SQLite Database File  │
               └────────────────────────┘
```

---

## 📁 Project Structure

```text
smart-leave-management/
├── app/
│   ├── __init__.py           # Application Factory & Seeding
│   ├── database.py           # SQLAlchemy database instance
│   ├── models.py             # User, LeaveBalance, LeaveRequest models
│   ├── routes/
│   │   ├── auth.py           # Registration, login, logout
│   │   ├── employee.py       # Employee dashboard & leave application
│   │   ├── manager.py        # Manager approval & rejection portal
│   │   └── main.py           # Index & error handlers (404, 500)
│   ├── services/
│   │   ├── auth_service.py   # RBAC decorators & password auth logic
│   │   └── leave_service.py  # Domain validation rules & transaction engine
│   ├── static/
│   │   └── css/style.css     # Glassmorphism aesthetic stylesheet
│   └── templates/            # Jinja2 HTML views
├── tests/
│   ├── test_auth.py          # Registration, login, hashing tests
│   ├── test_leave_application.py # Validation, overlap, cancel tests
│   ├── test_leave_approval.py # Manager approve/reject & balance tests
│   ├── test_authorization.py # RBAC & data isolation tests
│   ├── test_edge_cases.py    # XSS, SQLi, date edge case tests
│   └── test_e2e_playwright.py # Playwright browser automation suite
├── docs/                     # System documentation & guides
├── evidence/                 # QA execution evidence & AI Change logs
├── requirements.txt          # Python dependencies
├── pytest.ini                # Pytest configuration
├── run.py                    # Server launch entry point
└── README.md                 # Project documentation
```

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.10+
- Git

### 1. Clone & Enter Repository
```bash
git clone https://github.com/your-username/smart-leave-management.git
cd smart-leave-management
```

### 2. Create & Activate Virtual Environment
```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
python -m playwright install chromium
```

---

## 🚀 Running the Application

Start the Flask application server:
```bash
python run.py
```
Open your browser and navigate to `http://127.0.0.1:5000`.

---

## 🧪 Running Automated Tests

Run the complete test suite (Unit, Integration, and E2E Playwright tests):

```bash
python -m pytest
```

To run a specific test file:
```bash
python -m pytest tests/test_e2e_playwright.py
```

---

## 🔑 Demo Credentials

On startup, the system automatically seeds the database with demo accounts:

| Role | Email | Password |
|---|---|---|
| **Manager** | `manager@tactive.com` | `Manager@123` |
| **Employee** | `employee@tactive.com` | `Employee@123` |

---

## 🔴 Deliberate RED Test & AI Change Loop

- **RED Test Evidence**: In `evidence/red-run/red_test_report.md` & `red_test_output.txt`. Demonstrates test suite catching intentional approval logic failure.
- **AI Change Loop**: In `evidence/ai-change-loop/ai-change-log.md`. Documents implementing the **3-consecutive-day Casual Leave limit** requirement and 100% test recovery.

---

## 🔒 Security Architecture
1. **Password Protection**: Passwords hashed using Werkzeug scrypt algorithms.
2. **Role-Based Access Control**: `@login_required` and `@role_required` guard endpoints.
3. **SQL Injection Immunity**: Parameterized ORM queries via SQLAlchemy.
4. **Data Isolation**: Employees can only view or cancel their own private request records.

---

## ⚠️ Known Limitations
1. Single database instance (SQLite) intended for single-server development and demo workloads.
2. Public holiday calendar integration is not included in the basic duration calculation.
