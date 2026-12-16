import os
import sys
import django
from pathlib import Path

# Setup Django environment
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.test import Client
from accounts.models import User, Department


def run_auth_tests():
    print("========== RUNNING PHASE 3: AUTH & RBAC VERIFICATION ==========")
    client = Client()

    # 1. Test Login for all 4 roles
    roles_credentials = [
        ('student1', 'Student@123', '/student/dashboard/', 'Student'),
        ('faculty1', 'Faculty@123', '/student/dashboard/', 'Faculty'),
        ('staff_elec', 'Staff@123', '/maintenance/dashboard/', 'Maintenance Staff'),
        ('admin', 'Admin@123', '/admin-dashboard/', 'Administrator'),
    ]

    for username, password, expected_dashboard, role_label in roles_credentials:
        c = Client()
        response = c.post('/login/', {'username': username, 'password': password}, follow=True)
        assert response.status_code == 200, f"Login failed for {username}: {response.status_code}"
        last_url = response.redirect_chain[-1][0] if response.redirect_chain else response.request['PATH_INFO']
        print(f"✔ Login verified for {role_label} ({username}) -> Routed to: {last_url}")
        assert expected_dashboard in last_url, f"Expected {expected_dashboard} in {last_url}"

    # 2. Test Invalid Credentials
    c = Client()
    bad_resp = c.post('/login/', {'username': 'student1', 'password': 'WrongPassword123'})
    assert "Invalid username/email or password" in bad_resp.content.decode(), "Bad login was not rejected!"
    print("✔ Invalid credential rejection verified.")

    # 3. Test Student Self-Registration
    dept = Department.objects.first()
    reg_client = Client()
    student_data = {
        'account_type': 'student',
        'student-username': 'test_student_new',
        'student-first_name': 'New',
        'student-last_name': 'Student',
        'student-email': 'new_student@campus.edu',
        'student-roll_or_staff_id': '1RV22AI099',
        'student-department': dept.id if dept else '',
        'student-phone_number': '+91-9123456789',
        'student-password': 'NewPassword@123',
        'student-confirm_password': 'NewPassword@123',
    }
    reg_resp = reg_client.post('/register/', student_data, follow=True)
    assert reg_resp.status_code == 200
    new_user = User.objects.filter(username='test_student_new').first()
    assert new_user is not None, "New student user was not persisted in database!"
    assert new_user.role == User.ROLE_STUDENT, f"Expected role STUDENT, got {new_user.role}"
    print(f"✔ Self-service student registration verified: Created {new_user.username} with role {new_user.role}")

    # 4. Test Role-Based Access Control (RBAC) Protection
    # Student client attempting to access maintenance dashboard & admin dashboard
    student_client = Client()
    student_client.login(username='student1', password='Student@123')

    # Try admin dashboard
    admin_attempt = student_client.get('/admin-dashboard/', follow=True)
    last_url = admin_attempt.redirect_chain[-1][0] if admin_attempt.redirect_chain else admin_attempt.request['PATH_INFO']
    assert '/admin-dashboard/' not in last_url, "RBAC leak: Student was allowed into admin dashboard!"
    print(f"✔ RBAC Protection: Student blocked from /admin-dashboard/, redirected to: {last_url}")

    # Try maintenance dashboard
    maint_attempt = student_client.get('/maintenance/dashboard/', follow=True)
    last_url = maint_attempt.redirect_chain[-1][0] if maint_attempt.redirect_chain else maint_attempt.request['PATH_INFO']
    assert '/maintenance/dashboard/' not in last_url, "RBAC leak: Student was allowed into maintenance dashboard!"
    print(f"✔ RBAC Protection: Student blocked from /maintenance/dashboard/, redirected to: {last_url}")

    # 5. Test Logout
    logout_resp = student_client.get('/logout/', follow=True)
    assert logout_resp.status_code == 200
    assert not student_client.session.get('_auth_user_id'), "Session was not terminated upon logout!"
    print("✔ Secure logout verified: Session terminated.")

    print("\nALL PHASE 3 AUTH & ROLE MANAGEMENT CHECKS PASSED SUCCESSFULLY! (100% PASS)")


if __name__ == '__main__':
    run_auth_tests()
