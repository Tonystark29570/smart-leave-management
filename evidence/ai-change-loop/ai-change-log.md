# AI Feature Change Loop Log — 3-Day Casual Leave Cap

## 1. Feature Request
**Requirement**: Employees cannot apply for more than 3 consecutive Casual Leave days.
**Context**: New policy update introduced after initial Smart Leave System implementation.

---

## 2. Initial Analysis & Architecture Impact
* **Target Layer**: Domain Validation Service (`app/services/leave_service.py`).
* **Validation Point**: Inside `validate_leave_request(employee_id, leave_type, start_date, end_date, reason)`.
* **Logic**: Check `if leave_type == 'Casual Leave' and total_days > 3: return False, "Employees cannot apply for more than 3 consecutive Casual Leave days.", 0`.
* **Scope**: Restricts **only** Casual Leave. Sick Leave and Earned Leave remain uncapped up to available user balance.

---

## 3. Files Modified & Tests Added
1. `app/services/leave_service.py`: Added 3-day Casual Leave cap validation rule.
2. `tests/test_leave_application.py`: Added 3 new dedicated test cases:
   - `test_casual_leave_exceeds_three_days_fails`
   - `test_casual_leave_three_days_succeeds`
   - `test_sick_leave_exceeds_three_days_succeeds`

---

## 4. Test Execution #1 & Regression Discovery
* **Command**: `python -m pytest`
* **Result**: 25 passed, 1 failed.
* **Failing Test**: `tests/test_leave_application.py::test_apply_leave_overlapping_requests`
* **Actual Error Message**:
  ```text
  FAILED tests/test_leave_application.py::test_apply_leave_overlapping_requests
  E       assert b"already have an active or pending leave request" in response.data
  ```
* **Root Cause Analysis**:
  In `test_apply_leave_overlapping_requests`, the setup fixture submitted a 4-day Casual Leave request (`start_date` = today+5, `end_date` = today+8). Because of the new 3-day rule, the setup request failed validation silently and was never created in the database. Consequently, when the second request was posted, no overlapping request existed in the database, causing the overlap assertion to fail.

---

## 5. Diagnosis & Remediation
* **Fix Applied**: Updated `test_apply_leave_overlapping_requests` fixture to submit a valid 3-day Casual Leave request (`start_date` = today+5, `end_date` = today+7).

---

## 6. Test Execution #2 (Final Verification)
* **Command**: `python -m pytest`
* **Result**: **26 passed, 0 failed** in 21.45s.
* **Number of Attempts**: 2.
* **Manual Intervention Required**: None. Fully diagnosed and resolved autonomously.

---

## 7. Empirical Final Summary Output
```text
============================= test session starts =============================
platform win32 -- Python 3.11.4, pytest-9.1.1, pluggy-1.6.0
rootdir: C:\Users\SIVA\Desktop\PROJECTS\Smart leave
configfile: pytest.ini
testpaths: tests
collected 26 items

tests\test_auth.py .....                                                 [ 19%]
tests\test_authorization.py ....                                         [ 34%]
tests\test_e2e_playwright.py .                                           [ 38%]
tests\test_edge_cases.py ...                                             [ 50%]
tests\test_leave_application.py ..........                               [ 88%]
tests\test_leave_approval.py ...                                         [100%]

======================= 26 passed, 1 warning in 21.45s ========================
```
