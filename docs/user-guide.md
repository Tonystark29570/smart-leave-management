# User Guide — Smart Leave Management System

Welcome to the **Smart Leave Management System**. This guide provides step-by-step instructions for employees and managers.

---

## Default Demo Credentials

| Role | Email | Password | Initial Balances |
|---|---|---|---|
| **Manager** | `manager@tactive.com` | `Manager@123` | N/A (Manager Role) |
| **Employee** | `employee@tactive.com` | `Employee@123` | Casual: 12, Sick: 10, Earned: 15 |

---

## 1. Getting Started

### Registration
1. Open the application URL in your web browser (`http://127.0.0.1:5000`).
2. Click **Register** in the top navigation bar.
3. Fill in your **Full Name**, **Email Address**, **Password**, and select your **Role** (`Employee` or `Manager`).
4. Click **Register Account**. Upon success, you will be redirected to the login page.

### Login
1. Enter your registered **Email Address** and **Password**.
2. Click **Sign In**.
3. Employees are taken to the **Employee Dashboard**, while Managers are taken to the **Manager Dashboard**.

---

## 2. Employee User Workflow

### Viewing Leave Balances
* Your dashboard displays interactive cards for your available **Casual Leave**, **Sick Leave**, and **Earned Leave** balances.

### Applying for Leave
1. Click **Apply for Leave** on the navigation bar or dashboard.
2. Select your desired **Leave Type** (`Casual Leave`, `Sick Leave`, or `Earned Leave`).
3. Pick your **Start Date** and **End Date**.
   > **Note**: Start dates cannot be in the past. Casual Leave cannot exceed 3 consecutive days.
4. The system automatically calculates your total leave duration in days.
5. Enter a clear **Reason for Leave**.
6. Click **Submit Leave Request**.

### Tracking Request Status & History
1. Click **Leave History** to view all your historical and current applications.
2. Status indicators:
   - 🟡 **PENDING**: Awaiting manager review.
   - 🟢 **APPROVED**: Approved by manager (leave balance deducted).
   - 🔴 **REJECTED**: Rejected by manager (rejection reason visible).
   - ⚪ **CANCELLED**: Cancelled by employee.

### Cancelling a Request
* You can cancel any **PENDING** request by clicking the red **Cancel** button on the history page or details view. Approved or rejected requests cannot be cancelled.

---

## 3. Manager User Workflow

### Reviewing Pending Requests
1. Log in with your Manager account.
2. The **Manager Dashboard** displays all pending leave requests submitted by employees.
3. You can see the applicant's name, leave type, date range, total days, reason, and current available balance.

### Approving a Leave Request
1. Click the green **Approve** button on the pending request row.
2. Confirm the prompt. The request status updates to **APPROVED**, and the employee's leave balance is automatically deducted.

### Rejecting a Leave Request
1. Click the red **Reject** button on the pending request row.
2. A pop-up modal will open. Enter a **Mandatory Rejection Reason** explaining why the leave cannot be granted.
3. Click **Confirm Rejection**. The employee's leave balance will remain unchanged.

---

## 4. Logging Out
* Click the **Logout** button in the upper-right corner of the navigation bar at any time to secure your session.
