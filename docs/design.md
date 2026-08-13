# Technical Design Document — Smart Leave Management System

## 1. Database Schema & Entity Relationship Diagram

```mermaid
erDiagram
    users ||--o| leave_balances : "has"
    users ||--o{ leave_requests : "submits"

    users {
        int id PK
        string name
        string email UK
        string password_hash
        string role
        datetime created_at
    }

    leave_balances {
        int id PK
        int user_id FK
        int casual_leave
        int sick_leave
        int earned_leave
    }

    leave_requests {
        int id PK
        int employee_id FK
        string leave_type
        date start_date
        date end_date
        int total_days
        text reason
        string status
        text manager_comment
        datetime created_at
        datetime updated_at
    }
```

### Table Definitions

#### `users`
* `id` (INTEGER, Primary Key, Auto Increment)
* `name` (VARCHAR(100), NOT NULL)
* `email` (VARCHAR(120), UNIQUE, NOT NULL)
* `password_hash` (VARCHAR(255), NOT NULL)
* `role` (VARCHAR(20), DEFAULT 'employee')
* `created_at` (DATETIME, DEFAULT CURRENT_TIMESTAMP)

#### `leave_balances`
* `id` (INTEGER, Primary Key, Auto Increment)
* `user_id` (INTEGER, Foreign Key -> `users.id`, UNIQUE, NOT NULL)
* `casual_leave` (INTEGER, DEFAULT 12)
* `sick_leave` (INTEGER, DEFAULT 10)
* `earned_leave` (INTEGER, DEFAULT 15)

#### `leave_requests`
* `id` (INTEGER, Primary Key, Auto Increment)
* `employee_id` (INTEGER, Foreign Key -> `users.id`, NOT NULL)
* `leave_type` (VARCHAR(30), NOT NULL)
* `start_date` (DATE, NOT NULL)
* `end_date` (DATE, NOT NULL)
* `total_days` (INTEGER, NOT NULL)
* `reason` (TEXT, NOT NULL)
* `status` (VARCHAR(20), DEFAULT 'PENDING') — Options: `PENDING`, `APPROVED`, `REJECTED`, `CANCELLED`
* `manager_comment` (TEXT, NULLABLE)
* `created_at` (DATETIME, DEFAULT CURRENT_TIMESTAMP)
* `updated_at` (DATETIME, DEFAULT CURRENT_TIMESTAMP)

---

## 2. Route & Endpoints Specification

| Route | HTTP Method | Access Level | Description |
|---|---|---|---|
| `/` | GET | Public | Index redirect to role-specific dashboard or login. |
| `/register` | GET, POST | Public | User registration endpoint. Initializes balances for employees. |
| `/login` | GET, POST | Public | User authentication endpoint. Sets session variables. |
| `/logout` | GET | Authenticated | Clears user session and redirects to login. |
| `/dashboard` | GET | Employee | Employee dashboard showing leave balances and recent requests. |
| `/leave/apply` | GET, POST | Employee | Form and handler for submitting new leave requests. |
| `/leave/history` | GET | Employee | View full leave application history with cancel option. |
| `/leave/<id>` | GET | Authenticated | Detailed view of a specific request (enforces data ownership). |
| `/leave/<id>/cancel` | POST | Employee | Cancels a PENDING leave request. |
| `/manager/dashboard` | GET | Manager | Manager portal displaying pending requests & overall audit log. |
| `/manager/request/<id>/approve` | POST | Manager | Approves pending request and deducts employee leave balance. |
| `/manager/request/<id>/reject` | POST | Manager | Rejects pending request (requires mandatory rejection reason). |

---

## 3. Business Rule Validation Grid

| # | Business Rule | Validation Implementation | Error Message |
|---|---|---|---|
| 1 | Date Hierarchy | `start_date <= end_date` | `"Start date cannot be after end date."` |
| 2 | Future Date | `start_date >= date.today()` | `"Leave cannot be requested for a past date."` |
| 3 | Mandatory Reason | `reason and reason.strip()` | `"Reason is mandatory."` |
| 4 | Day Calculation | `(end_date - start_date).days + 1` | `"Invalid leave date range."` |
| 5 | Balance Check | `total_days <= user_balance` | `"Insufficient balance for {type}."` |
| 6 | Overlap Check | Check active `PENDING`/`APPROVED` | `"You already have an active or pending leave request..."` |
| 7 | Casual Leave Cap | `leave_type == 'Casual' and days <= 3` | `"Employees cannot apply for more than 3 consecutive Casual Leave days."` |
| 8 | Rejection Reason | `comment and comment.strip()` | `"Rejection reason is mandatory."` |

---

## 4. State Transition Matrix

```mermaid
stateDiagram-v2
    [*] --> PENDING: Employee Submits Request
    PENDING --> APPROVED: Manager Approves (Deducts Balance)
    PENDING --> REJECTED: Manager Rejects (Requires Comment, Balance Intact)
    PENDING --> CANCELLED: Employee Cancels (Balance Intact)
    APPROVED --> [*]
    REJECTED --> [*]
    CANCELLED --> [*]
```
