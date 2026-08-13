# System Architecture — Smart Leave Management System

## Executive Overview
The **Smart Leave Management System** is a lightweight, high-reliability enterprise web application built using Python (Flask), SQLite, Jinja2, modern CSS glassmorphism styling, and Playwright automated testing. The architecture emphasizes modular separation of concerns, robust server-side business validation, role-based security isolation, and developer-friendly maintainability.

---

## High-Level System Architecture

```mermaid
graph TD
    UserClient[Web Browser / Playwright Automation] -->|HTTP GET / POST| WebServer[Flask WSGI Application]
    
    subgraph Presentation & Routing Layer
        WebServer --> MainBP[Main Blueprint]
        WebServer --> AuthBP[Auth Blueprint]
        WebServer --> EmpBP[Employee Blueprint]
        WebServer --> MgrBP[Manager Blueprint]
    end

    subgraph Security & Access Control
        AuthBP --> AuthDecorators["@login_required & @role_required"]
        EmpBP --> AuthDecorators
        MgrBP --> AuthDecorators
    end

    subgraph Domain & Business Logic Layer
        EmpBP --> LeaveService[Leave Validation & Request Service]
        MgrBP --> LeaveService
        AuthBP --> AuthService[User & Hash Authentication Service]
    end

    subgraph Data Layer
        LeaveService --> ORM[Flask-SQLAlchemy ORM]
        AuthService --> ORM
        ORM --> DB[(SQLite Database / smart_leave.db)]
    end
```

---

## Component Architecture

### 1. Presentation Layer (`app/templates/` & `app/static/`)
- **Jinja2 Templates**: Modular base template (`base.html`) providing common navigation, security context, flash message toast alerts, and responsive glassmorphism UI containers.
- **CSS Design System**: Built with modern CSS custom properties, Outfit & Plus Jakarta Sans typography, flex/grid layouts, and interactive micro-animations without external framework overhead.
- **Client UX Enhancements**: Vanilla JavaScript for real-time leave duration calculation, minimum date constraints, auto-dismissing flash alerts, and rejection reason modal triggers.

### 2. Controller & Routing Layer (`app/routes/`)
- **`auth.py`**: Authentication lifecycle (`/register`, `/login`, `/logout`).
- **`employee.py`**: Employee workflows (`/dashboard`, `/leave/apply`, `/leave/history`, `/leave/<id>`, `/leave/<id>/cancel`).
- **`manager.py`**: Manager workflow (`/manager/dashboard`, `/manager/request/<id>/approve`, `/manager/request/<id>/reject`).
- **`main.py`**: Entry point redirect routing and custom HTTP 404/500 error handlers.

### 3. Business Service Layer (`app/services/`)
- **`leave_service.py`**: Centralized domain logic enforcing all business rules: date ordering, past-date prohibition, mandatory reason check, balance verification, overlap check, status transitions, balance deduction, and the 3-day Casual Leave limit.
- **`auth_service.py`**: Role-based access control (RBAC), password hashing/verification using Werkzeug `scrypt/pbkdf2`, and session management decorators.

### 4. Data Access Layer (`app/models.py` & `app/database.py`)
- **SQLAlchemy ORM**: Relational models mapped to SQLite tables (`users`, `leave_balances`, `leave_requests`).
- Parameterized SQL execution ensuring full immunity against SQL injection vulnerabilities.

---

## Data Flow Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Employee
    participant Client Browser
    participant Flask Route
    participant Leave Service
    participant SQLite DB

    Employee->>Client Browser: Submit Leave Application Form
    Client Browser->>Flask Route: POST /leave/apply (Form Data)
    Flask Route->>Leave Service: validate_leave_request(emp_id, leave_type, dates, reason)
    Leave Service->>SQLite DB: Query Active Overlapping Requests & Leave Balance
    SQLite DB-->>Leave Service: Balance & Request Records
    
    alt Validation Failure (e.g. Overlapping / Insufficient Balance / >3 Days Casual)
        Leave Service-->>Flask Route: (False, "Error Message", 0)
        Flask Route-->>Client Browser: Flash Danger Message & Render Form
    else Validation Success
        Leave Service->>SQLite DB: INSERT INTO leave_requests (status='PENDING')
        SQLite DB-->>Leave Service: Request Created
        Leave Service-->>Flask Route: (True, "Submitted successfully", req)
        Flask Route-->>Client Browser: Redirect /leave/history with Success Flash
    end
```

---

## Technology Choice Rationale

| Technology | Selection Rationale |
|---|---|
| **Python 3.11** | High developer productivity, expressive syntax, robust standard library. |
| **Flask 3.x** | Minimalist micro-framework ideal for modular architecture without hidden magic. |
| **Flask-SQLAlchemy** | Industrial ORM standard offering auto-parameterized queries and foreign key constraints. |
| **SQLite** | Zero-configuration relational database ideal for single-node deployments and fast unit testing. |
| **pytest** | High-performance test framework supporting fixtures, test discovery, and clean assertions. |
| **Playwright** | Modern E2E browser automation for reliable multi-role UI interaction testing. |

---

## Security Architecture

1. **Password Hashing**: Passwords stored as Werkzeug secure hashes (`generate_password_hash` / `check_password_hash`).
2. **Session Security**: Server-side session storage with cryptographically signed session cookies (`SECRET_KEY`).
3. **Role Authorization**: Decorators (`@login_required` and `@role_required('manager')`) guard every route.
4. **Data Isolation**: Route parameters strictly verify that employees can only view or cancel their own leave requests.
5. **SQL Injection Protection**: All database queries executed via SQLAlchemy ORM parameterized statements.
6. **Input Sanitization**: HTML escaping enabled by default in Jinja2 template rendering.
