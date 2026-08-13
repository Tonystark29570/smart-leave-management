# Deliberate RED Test Report — Smart Leave System

## Executive Summary
To demonstrate robust QA automation and test integrity, a controlled bug was intentionally injected into the application backend. The test suite detected the regression, produced an explicit assertion failure, and confirmed that automated test coverage prevents unauthorized or invalid state transitions.

---

## 1. Intentionally Broken Code
In `app/services/leave_service.py`, inside the `approve_leave_request` function, the automatic balance deduction call was commented out:

```python
# INTENTIONAL DELIBERATE RED BUG: Balance deduction commented out
# balance.deduct_balance(req.leave_type, req.total_days)
```

## 2. Test Detection & Failure Details
* **Failing Test**: `tests/test_leave_approval.py::test_manager_approve_leave`
* **Failure Type**: `AssertionError: assert 12 == 9`
* **Root Cause**: An employee applied for 3 days of Casual Leave (initial balance 12 days). Upon manager approval, the status changed to `APPROVED`, but the leave balance remained unchanged at `12` instead of deducting 3 days to become `9`.

## 3. Empirical Failure Log
```text
FAILED tests/test_leave_approval.py::test_manager_approve_leave - assert 12 == 9
+  where 12 = <LeaveBalance 2>.casual_leave

tests/test_leave_approval.py:68: AssertionError
```

## 4. Fix & Remediation
The balance deduction line was restored in `app/services/leave_service.py`:

```python
# Deduct balance on approval
balance.deduct_balance(req.leave_type, req.total_days)
```

Upon restoration, 100% of test suite cases passed cleanly.
