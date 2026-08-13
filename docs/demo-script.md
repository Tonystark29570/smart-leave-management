# ⏱️ 5-Minute Demonstration Script — Smart Leave System

## Section 1: Overview & Architecture (Minutes 0:00 – 2:00)

### Minute 0:00 - 1:00: Problem & Solution
> *"Hello everyone. Today I'm presenting the **Smart Leave Management System**, built for the Tactive AI Assessment. Traditional leave tracking often suffers from improper balance deductions, overlapping leave bookings, and security flaws where unauthorized users view peer data. Our system solves this with a clean modular Python/Flask architecture backed by SQLite and 100% server-enforced business validation."*

### Minute 1:00 - 2:00: Architecture & Technology Stack
> *"The tech stack includes Python 3.11, Flask, SQLAlchemy, SQLite, custom glassmorphism CSS, and Playwright for E2E browser automation. Architecturally, we enforce a strict separation of concerns: Blueprints handle web requests, `auth_service` handles RBAC and password hashing, while `leave_service` houses pure domain logic like date validation, overlap prevention, and the 3-day Casual Leave limit."*

---

## Section 2: Live Feature & Workflow Walkthrough (Minutes 2:00 – 5:00)

### Minute 2:00 - 2:45: Employee Workflow & Validation
> *"Now let's look at the live application.
> 1. We log in as the employee `employee@tactive.com`.
> 2. On the **Employee Dashboard**, we immediately see our available balances: Casual Leave (12), Sick Leave (10), and Earned Leave (15).
> 3. Click **Apply for Leave**. If we attempt to pick a past date or enter a Casual Leave duration of 4 days, the server rejects it with a clear message: 'Employees cannot apply for more than 3 consecutive Casual Leave days.'
> 4. We now submit a valid 2-day Casual Leave request. The status appears as 🟡 **PENDING** in our Leave History."*

### Minute 2:45 - 3:30: Manager Approval & Balance Deduction
> *"Next, we log out and log in as the manager `manager@tactive.com`.
> 1. On the **Manager Dashboard**, the new pending request is displayed with employee details and current available balance.
> 2. The manager clicks **Approve**. 
> 3. When we log back in as the employee, we see the status is now 🟢 **APPROVED**, and our Casual Leave balance has automatically decreased from 12 to 10 days."*

### Minute 3:30 - 4:15: Manager Rejection Workflow
> *"If the manager clicks **Reject**, a pop-up modal enforces a mandatory rejection comment. Rejection transitions status to 🔴 **REJECTED** without deducting any leave balance."*

### Minute 4:15 - 5:00: Automated QA, Deliberate RED Test & AI Change Loop
> *"Finally, let's look at our QA and AI evidence:
> 1. **Automated Suite**: Running `python -m pytest` executes 26 unit, integration, and Playwright E2E browser tests—all passing in ~21 seconds.
> 2. **Deliberate RED Test**: In `evidence/red-run/red_test_report.md`, we documented commenting out the balance deduction logic, which immediately triggered `assert 12 == 9` in `test_leave_approval.py`. Restoring the code recovered 100% pass rates.
> 3. **AI Change Loop**: In `evidence/ai-change-loop/ai-change-log.md`, we tracked adding the 3-day Casual Leave restriction. When the new rule broke an existing test fixture that used 4 days, our autonomous agent diagnosed the root cause, updated the fixture, and verified full test suite green status. Thank you!"*
