import os
import sys
import io
import django
from PIL import Image
from pathlib import Path

# Setup Django environment
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.test import Client
from django.core.files.uploadedfile import SimpleUploadedFile
from accounts.models import User, Department
from issues.models import IssueTicket, Building, CampusLocation, IssueImage, IssueStatusHistory
from maintenance.models import ResolutionVerification


def create_dummy_image(color=(255, 0, 0), name="test_evidence.jpg"):
    img = Image.new('RGB', (100, 100), color=color)
    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    return SimpleUploadedFile(name, buf.getvalue(), content_type='image/jpeg')


def run_student_and_ticket_tests():
    print("========== RUNNING PHASE 5 & 6: STUDENT PORTAL & TICKET LIFECYCLE ==========")
    client = Client()

    # 1. Login as Student
    login_success = client.login(username='student1', password='Student@123')
    assert login_success, "Student login failed!"
    print("✔ Student logged in successfully.")

    # 2. Get building
    building = Building.objects.first()
    assert building is not None, "No buildings seeded in database!"

    # 3. Report a new issue with photographic evidence
    test_img = create_dummy_image(color=(0, 100, 255), name="water_leak.jpg")
    post_data = {
        'title': 'Severe Water Pipeline Leak in 2nd Floor Corridor',
        'description': 'Continuous high-pressure water leaking from overhead supply pipe near Restroom 2B.',
        'building': building.id,
        'floor': 2,
        'room_or_area': 'Near Restroom 2B Corridor',
        'asset_id': 'AST-PLUMB-202',
        'category': 'Water Leakage',
        'image': test_img,
    }

    report_resp = client.post('/issues/report/', post_data, follow=True)
    assert report_resp.status_code == 200, f"Report submission failed: {report_resp.status_code}"

    # 4. Verify ticket created
    ticket = IssueTicket.objects.filter(title='Severe Water Pipeline Leak in 2nd Floor Corridor').first()
    assert ticket is not None, "Ticket was not persisted in database!"
    assert ticket.ticket_id.startswith("CF-"), f"Invalid ticket ID format: {ticket.ticket_id}"
    print(f"✔ Ticket created with unique ID: {ticket.ticket_id}")

    # 5. Verify before image stored
    before_img = ticket.images.filter(image_type=IssueImage.TYPE_BEFORE).first()
    assert before_img is not None, "Before image evidence was not attached to ticket!"
    print(f"✔ Photographic evidence saved: {before_img.image.name}")

    # 6. Verify department auto-assignment
    assert ticket.assigned_department is not None, "Department was not auto-assigned!"
    assert ticket.assigned_department.code == 'DEPT-PLUMB', f"Expected DEPT-PLUMB, got {ticket.assigned_department.code}"
    print(f"✔ Department auto-assigned: {ticket.assigned_department.name}")

    # 7. Verify status history audit
    audit_entry = ticket.status_history.first()
    assert audit_entry is not None, "Audit history record missing!"
    assert audit_entry.new_status == IssueTicket.STATUS_SUBMITTED
    print("✔ Audit trail history logged.")

    # 8. Verify Student Dashboard displays this ticket
    dash_resp = client.get('/student/dashboard/')
    assert dash_resp.status_code == 200
    assert ticket.ticket_id in dash_resp.content.decode()
    print("✔ Student dashboard reflects reported ticket.")

    # 9. Verify My Issues view with search filter
    my_issues_resp = client.get(f'/issues/my/?q={ticket.ticket_id}')
    assert my_issues_resp.status_code == 200
    assert ticket.ticket_id in my_issues_resp.content.decode()
    print("✔ Search and filter in My Issues verified.")

    # 10. Simulate maintenance technician work: attach after-repair image & transition to Awaiting Verification
    after_img_file = create_dummy_image(color=(0, 255, 0), name="fixed_pipe.jpg")
    IssueImage.objects.create(
        ticket=ticket,
        image=after_img_file,
        image_type=IssueImage.TYPE_AFTER,
        uploaded_by=User.objects.filter(role=User.ROLE_MAINTENANCE).first(),
        caption="Replaced ruptured valve"
    )
    ticket.status = IssueTicket.STATUS_AWAITING_VERIFICATION
    ticket.save()
    print("✔ Simulated technician repair completion -> Status: Awaiting Verification.")

    # 11. Student views detail page -> verify verification card is visible
    detail_resp = client.get(f'/issues/{ticket.ticket_id}/')
    assert detail_resp.status_code == 200
    assert "Closed-Loop Resolution Verification Required" in detail_resp.content.decode()
    print("✔ Student verification interface displayed.")

    # 12. Student executes verification: Approve
    verify_resp = client.post(f'/issues/{ticket.ticket_id}/verify/', {
        'action': 'approve',
        'rating': '5',
        'comments': 'Inspected the pipe, leak has completely stopped. Excellent fast repair.'
    }, follow=True)
    assert verify_resp.status_code == 200

    ticket.refresh_from_db()
    assert ticket.status == IssueTicket.STATUS_RESOLVED, f"Expected Resolved, got {ticket.status}"
    assert ticket.verification_status == IssueTicket.VERIF_SUCCESS
    verif_record = ResolutionVerification.objects.filter(ticket=ticket).first()
    assert verif_record is not None and verif_record.is_approved is True
    assert verif_record.feedback_rating == 5
    print(f"✔ Closed-loop verification approved by student: Ticket {ticket.ticket_id} status = RESOLVED.")

    # 13. Test Unauthorized Access Protection (Section 10 Security)
    # Create another student
    other_student, _ = User.objects.get_or_create(
        username='student2',
        defaults={'email': 'student2@campus.edu', 'role': User.ROLE_STUDENT}
    )
    other_client = Client()
    other_client.force_login(other_student)
    unauth_resp = other_client.get(f'/issues/{ticket.ticket_id}/')
    assert unauth_resp.status_code == 403, f"Expected 403 Forbidden, got {unauth_resp.status_code}"
    print("✔ Section 10 Security: Student cannot view another student's ticket (403 Forbidden verified).")

    print("\nALL PHASE 5 & 6 STUDENT MODULE & TICKET WORKFLOW CHECKS PASSED! (100% PASS)")


if __name__ == '__main__':
    run_student_and_ticket_tests()
