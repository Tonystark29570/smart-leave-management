import os
import time
import pytest
import threading
from playwright.sync_api import sync_playwright
from app import create_app
from app.database import db

PORT = 5001
BASE_URL = f"http://127.0.0.1:{PORT}"

@pytest.fixture(scope="module")
def server():
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'SECRET_KEY': 'e2e-secret-key'
    })
    
    server_thread = threading.Thread(target=app.run, kwargs={'host': '127.0.0.1', 'port': PORT, 'use_reloader': False})
    server_thread.daemon = True
    server_thread.start()
    time.sleep(1.5)  # Wait for server to start
    yield app

def test_playwright_full_e2e_flow(server):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.on("dialog", lambda dialog: dialog.accept())

        # 1. Login with Default Seeded Manager to verify app startup
        page.goto(f"{BASE_URL}/login")
        assert "Login" in page.title()

        page.fill("#email", "manager@tactive.com")
        page.fill("#password", "Manager@123")
        page.click("button[type='submit']")

        page.wait_for_selector("text=Manager Approval Dashboard")
        assert "Manager Approval Dashboard" in page.content()

        # Logout Manager
        page.click("text=Logout")
        page.wait_for_selector("text=Welcome Back")

        # 2. Register New Employee
        page.click("text=Register here")
        page.wait_for_selector("text=Create Account")

        page.fill("#name", "Playwright User")
        page.fill("#email", "pw_user@tactive.com")
        page.fill("#password", "PwUser@123")
        page.select_option("#role", "employee")
        page.click("button[type='submit']")

        page.wait_for_selector("text=Registration successful")

        # 3. Login as New Employee
        page.fill("#email", "pw_user@tactive.com")
        page.fill("#password", "PwUser@123")
        page.click("button[type='submit']")

        page.wait_for_selector("text=Employee Dashboard")
        assert "Casual Leave" in page.content()

        # 4. Apply for Leave
        page.click("text=Apply for Leave")
        page.wait_for_selector("text=Fill in the details")

        page.select_option("#leave_type", "Casual Leave")
        
        # Fill dates (tomorrow and day after tomorrow)
        page.fill("#start_date", "2026-08-15")
        page.fill("#end_date", "2026-08-17")
        page.fill("#reason", "Playwright automated test leave application")

        page.click("button[type='submit']")

        page.wait_for_selector("text=submitted successfully")
        assert "Casual Leave" in page.content()
        assert "PENDING" in page.content()

        # Logout Employee
        page.click("text=Logout")

        # 5. Login as Manager to Approve Leave
        page.fill("#email", "manager@tactive.com")
        page.fill("#password", "Manager@123")
        page.click("button[type='submit']")

        page.wait_for_selector("text=Playwright User")
        assert "Playwright automated test leave application" in page.content()

        # Click Approve
        page.click("button:has-text('Approve')")
        page.wait_for_selector("text=approved successfully")

        # Logout Manager
        page.click("text=Logout")

        # 6. Login back as Employee to verify updated balance and status
        page.fill("#email", "pw_user@tactive.com")
        page.fill("#password", "PwUser@123")
        page.click("button[type='submit']")

        page.wait_for_selector("text=Employee Dashboard")
        # Initial Casual Leave balance was 12. Requested 3 days (15, 16, 17). Balance should now be 9!
        assert "9" in page.content()

        browser.close()
