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
from maintenance.models import TicketAssignment, MaintenanceRecord


def create_dummy_image(color=(0, 255, 100), name="after_repair.jpg"):
    img = Image.new('RGB', (100, 100), color=color)
    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    return SimpleUploadedFile(name, buf.getvalue(), content_type='image/jpeg')


def run_maintenance_and_admin_tests():
    print("========== RUNNING PHASE 9 & 10: MAINTENANCE & ADMIN PORTALS ==========")

    # 1. Test Admin Dashboard Access & Chart Data
    admin_client = Client()
    admin_user = User.objects.filter(role=User.ROLE_ADMIN).first()
    admin_client.force_login(admin_user)

    admin_resp = admin_client.get('/admin-dashboard/')
    assert admin_resp.status_code == 200, f"Admin dashboard failed: {admin_resp.status_code}"
    content = admin_resp.content.decode()
    assert "Campus Infrastructure Intelligence Dashboard" in content
    assert "categoryChart" in content and "severityChart" in content
    print("✔ Admin Operations Cockpit loaded with live KPIs & Chart.js configurations.")

    # 2. Test Admin Assigning Ticket to Technician
    ticket = IssueTicket.objects.first()
    assert ticket is not None, "No ticket available to test assignment!"

    tech_user = User.objects.filter(username='staff_elec').first()
    assert tech_user is not None, "Technician user missing!"

    dept = Department.objects.filter(code='DEPT-ELEC').first()

    assign_resp = admin_client.post(f'/admin-dashboard/assign/{ticket.ticket_id}/', {
        'department': dept.id if dept else '',
        'technician': tech_user.id,
        'sla_hours': '12',
        'instructions': 'Inspect terminal connections and test breaker under load.'
    }, follow=True)
    assert assign_resp.status_code == 200

    ticket.refresh_from_db()
    assert ticket.assigned_staff == tech_user, "Assigned technician was not saved!"
    assert ticket.status == IssueTicket.STATUS_ASSIGNED, f"Expected Assigned, got {ticket.status}"
    assignment_record = TicketAssignment.objects.filter(ticket=ticket).first()
    assert assignment_record is not None
    print(f"✔ Admin ticket delegation verified: {ticket.ticket_id} assigned to {tech_user.username} with 12h SLA.")

    # 3. Test Technician Work Order Workflow
    tech_client = Client()
    tech_client.force_login(tech_user)

    # A. Technician checks dashboard
    maint_dash_resp = tech_client.get('/maintenance/dashboard/')
    assert maint_dash_resp.status_code == 200
    assert ticket.ticket_id in maint_dash_resp.content.decode()
    print("✔ Technician workbench lists newly delegated work order.")

    # B. Technician Accepts Work Order
    accept_resp = tech_client.post(f'/maintenance/work-orders/{ticket.ticket_id}/', {
        'action': 'accept'
    }, follow=True)
    assert accept_resp.status_code == 200

    ticket.refresh_from_db()
    assert ticket.status == IssueTicket.STATUS_IN_PROGRESS, f"Expected In Progress, got {ticket.status}"
    print(f"✔ Work order accepted: Status -> IN_PROGRESS.")

    # C. Technician Completes Maintenance with Photographic Proof
    after_photo = create_dummy_image(name="breaker_replaced.jpg")
    complete_resp = tech_client.post(f'/maintenance/work-orders/{ticket.ticket_id}/', {
        'action': 'complete',
        'action_taken': 'Replaced overheated 16A circuit breaker with Schneider Electric unit.',
        'materials_used': '1x Schneider 16A MCB, 1m heat-resistant sleeve',
        'cost_incurred': '450.00',
        'time_spent_hours': '1.5',
        'notes': 'Load test passed with 12A continuous draw.',
        'after_image': after_photo,
    }, follow=True)
    assert complete_resp.status_code == 200

    ticket.refresh_from_db()
    assert ticket.status == IssueTicket.STATUS_AWAITING_VERIFICATION, f"Expected Awaiting Verification, got {ticket.status}"

    # Verify after image attached
    after_img = ticket.images.filter(image_type=IssueImage.TYPE_AFTER).first()
    assert after_img is not None, "After-repair photo evidence not found!"

    # Verify MaintenanceRecord in DB
    maint_record = MaintenanceRecord.objects.filter(ticket=ticket).first()
    assert maint_record is not None
    assert maint_record.cost_incurred == 450.00
    print(f"✔ Maintenance work completed: Photographic proof attached, MaintenanceRecord saved (₹450.00, 1.5 hrs), Status -> AWAITING_VERIFICATION.")

    # D. Technician checks history
    hist_resp = tech_client.get('/maintenance/history/')
    assert hist_resp.status_code == 200
    assert ticket.ticket_id in hist_resp.content.decode()
    print("✔ Technician completed work history log verified.")

    # 4. Test Admin CSV Export
    csv_resp = admin_client.get('/admin-dashboard/export/csv/')
    assert csv_resp.status_code == 200
    assert 'text/csv' in csv_resp['Content-Type']
    csv_data = csv_resp.content.decode()
    assert 'Ticket ID,Title,Reporter' in csv_data
    assert ticket.ticket_id in csv_data
    print("✔ Admin CSV report export verified.")

    # 5. Test Admin AI Settings Panel
    ai_settings_resp = admin_client.get('/admin-dashboard/ai-settings/')
    assert ai_settings_resp.status_code == 200
    assert "AI Model Versions" in ai_settings_resp.content.decode()
    print("✔ Admin AI Model Registry & Settings panel verified.")

    print("\nALL PHASE 9 & 10 MAINTENANCE & ADMIN CHECKS PASSED SUCCESSFULLY! (100% PASS)")


if __name__ == '__main__':
    run_maintenance_and_admin_tests()
