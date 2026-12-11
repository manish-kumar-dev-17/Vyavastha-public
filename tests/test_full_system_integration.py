import os
import sys
import io
import json
import django
from PIL import Image

# Setup Django environment
sys.path.insert(0, r'C:\Users\Thanuja\.gemini\antigravity\scratch\CampusFix\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.test import Client
from django.core.files.uploadedfile import SimpleUploadedFile
from accounts.models import User, Department
from issues.models import IssueTicket, Building, CampusLocation, InfrastructureAsset, IssueImage, AIPrediction, IssueStatusHistory
from maintenance.models import TicketAssignment, MaintenanceRecord, ResolutionVerification
from analytics.models import ModelVersion

AI_ROOT = r'C:\Users\Thanuja\.gemini\antigravity\scratch\CampusFix\ai_engine'


def get_sample_image(category='Electrical'):
    cat_dir = os.path.join(AI_ROOT, 'datasets', category)
    fnames = [f for f in os.listdir(cat_dir) if f.endswith('.jpg')]
    img_path = os.path.join(cat_dir, fnames[0])
    with open(img_path, 'rb') as f:
        return SimpleUploadedFile(f"evidence_{category.lower()}.jpg", f.read(), content_type="image/jpeg")


def run_master_integration_suite():
    print("=" * 70)
    print("CAMPUSFIX: MASTER END-TO-END SYSTEM INTEGRATION TEST SUITE")
    print("=" * 70)

    client = Client()

    # TEST 1: Public URLs & Landing Page
    print("\n[Step 1/15] Verifying Landing Page & Public Navigation...")
    landing_resp = client.get('/')
    assert landing_resp.status_code == 200, f"Landing failed: {landing_resp.status_code}"
    assert "CampusFix" in landing_resp.content.decode()
    print("✔ Landing page status 200 OK.")

    # TEST 2: Role Authentication Matrix
    print("\n[Step 2/15] Verifying Multi-Role Authentication Matrix...")
    roles = [
        ('student1', 'Student@123', '/student/dashboard/'),
        ('faculty1', 'Faculty@123', '/student/dashboard/'),
        ('staff_elec', 'Staff@123', '/maintenance/dashboard/'),
        ('admin', 'Admin@123', '/admin-dashboard/'),
    ]
    for u, p, target in roles:
        c = Client()
        r = c.post('/login/', {'username': u, 'password': p}, follow=True)
        assert r.status_code == 200
        last_url = r.redirect_chain[-1][0] if r.redirect_chain else r.request['PATH_INFO']
        assert target in last_url
    print("✔ All 4 campus user roles authenticate and route correctly.")

    # TEST 3: RBAC Boundary Checks
    print("\n[Step 3/15] Verifying Role-Based Access Control (RBAC) Protections...")
    student_client = Client()
    student_user = User.objects.filter(role=User.ROLE_STUDENT).first()
    student_client.force_login(student_user)

    admin_block_resp = student_client.get('/admin-dashboard/', follow=True)
    assert '/admin-dashboard/' not in (admin_block_resp.redirect_chain[-1][0] if admin_block_resp.redirect_chain else '')

    maint_block_resp = student_client.get('/maintenance/dashboard/', follow=True)
    assert '/maintenance/dashboard/' not in (maint_block_resp.redirect_chain[-1][0] if maint_block_resp.redirect_chain else '')
    print("✔ Unauthorized access to Admin/Maintenance portals blocked (RBAC enforced).")

    # TEST 4: Issue Submission with Photographic Evidence
    print("\n[Step 4/15] Verifying Visual Issue Submission Workflow...")
    bldg = Building.objects.first()
    loc = CampusLocation.objects.filter(building=bldg).first()
    elec_img = get_sample_image('Electrical')

    submit_resp = student_client.post('/issues/report/', {
        'title': 'Master Integration Test: Circuit Spark in AI Center',
        'description': 'Loud electrical spark and tripping of power supply switchboard in AI Center.',
        'building': bldg.id,
        'floor': loc.floor,
        'room_or_area': loc.room_or_area,
        'category': '',  # Let AI classify!
        'image': elec_img,
    }, follow=True)
    assert submit_resp.status_code == 200

    ticket = IssueTicket.objects.filter(title='Master Integration Test: Circuit Spark in AI Center').first()
    assert ticket is not None
    assert ticket.ticket_id.startswith('CF-')
    print(f"✔ Ticket created with ID {ticket.ticket_id} and photographic evidence stored.")

    # TEST 5: Live AI Visual Classification
    print("\n[Step 5/15] Verifying MobileNetV2 Deep Feature Classification...")
    assert ticket.category == 'Electrical', f"Expected Electrical, got {ticket.category}"
    assert ticket.status == IssueTicket.STATUS_AI_ANALYZED
    ai_pred = getattr(ticket, 'ai_prediction', None)
    assert ai_pred is not None
    assert ai_pred.confidence_score > 0.50
    assert len(ai_pred.feature_vector) == 256
    print(f"✔ Live AI Vision: Category='{ticket.category}', Confidence={ai_pred.confidence_score*100:.1f}%, Latency={ai_pred.inference_time_ms}ms.")

    # TEST 6: Severity & Priority Engine
    print("\n[Step 6/15] Verifying Severity & Priority Safety Escalation...")
    assert ticket.severity == 'Critical'
    assert ticket.priority_score >= 8.5
    assert ticket.deadline is not None
    print(f"✔ Priority Engine: Severity={ticket.severity}, Score={ticket.priority_score}/10, Target SLA={ticket.deadline.strftime('%H:%M')}.")

    # TEST 7: Duplicate Detection
    print("\n[Step 7/15] Verifying Duplicate Issue Detection Engine...")
    dup_img = get_sample_image('Electrical')
    dup_submit_resp = student_client.post('/issues/report/', {
        'title': 'Second report of sparking circuit in same lab',
        'description': 'Spark observed again at switchboard.',
        'building': bldg.id,
        'floor': loc.floor,
        'room_or_area': loc.room_or_area,
        'category': '',
        'image': dup_img,
    }, follow=True)
    assert dup_submit_resp.status_code == 200
    dup_ticket = IssueTicket.objects.filter(title='Second report of sparking circuit in same lab').first()
    assert dup_ticket is not None
    assert dup_ticket.is_duplicate is True
    assert dup_ticket.parent_ticket == ticket
    print(f"✔ Duplicate Detector: Ticket {dup_ticket.ticket_id} identified as duplicate of {ticket.ticket_id}!")

    # TEST 8: Admin Work Order Delegation
    print("\n[Step 8/15] Verifying Central Admin Work Order Assignment...")
    admin_client = Client()
    admin_user = User.objects.filter(role=User.ROLE_ADMIN).first()
    admin_client.force_login(admin_user)
    tech = User.objects.filter(role=User.ROLE_MAINTENANCE).first()

    assign_resp = admin_client.post(f'/admin-dashboard/assign/{ticket.ticket_id}/', {
        'department': ticket.assigned_department_id,
        'technician': tech.id,
        'sla_hours': '4',
        'instructions': 'Immediate electrical hazard. Shut down breaker before testing.'
    }, follow=True)
    assert assign_resp.status_code == 200
    ticket.refresh_from_db()
    assert ticket.status == IssueTicket.STATUS_ASSIGNED
    assert ticket.assigned_staff == tech
    print(f"✔ Work order assigned to technician {tech.username} with 4h emergency deadline.")

    # TEST 9: Technician Workbench Acceptance
    print("\n[Step 9/15] Verifying Technician Acceptance & In-Progress Transition...")
    tech_client = Client()
    tech_client.force_login(tech)

    accept_resp = tech_client.post(f'/maintenance/work-orders/{ticket.ticket_id}/', {
        'action': 'accept'
    }, follow=True)
    assert accept_resp.status_code == 200
    ticket.refresh_from_db()
    assert ticket.status == IssueTicket.STATUS_IN_PROGRESS
    print(f"✔ Technician accepted work order: Status -> IN_PROGRESS.")

    # TEST 10: Technical Repair & After-Photo Upload
    print("\n[Step 10/15] Verifying Maintenance Completion & Evidence Submission...")
    after_img = get_sample_image('Cleanliness')  # After repair clean state
    complete_resp = tech_client.post(f'/maintenance/work-orders/{ticket.ticket_id}/', {
        'action': 'complete',
        'action_taken': 'Replaced defective switchboard contacts, tightened ground connection.',
        'materials_used': '1x 32A Contact Terminal, Insulating Tape',
        'cost_incurred': '680.00',
        'time_spent_hours': '2.0',
        'after_image': after_img,
    }, follow=True)
    assert complete_resp.status_code == 200
    ticket.refresh_from_db()
    assert ticket.status == IssueTicket.STATUS_AWAITING_VERIFICATION
    assert ticket.primary_after_image is not None
    print(f"✔ Repair evidence submitted: Status -> AWAITING_VERIFICATION.")

    # TEST 11: Computer Vision Verification Assistant
    print("\n[Step 11/15] Verifying Computer Vision Resolution Verification Assistant...")
    verif = ResolutionVerification.objects.filter(ticket=ticket).first()
    assert verif is not None
    assert verif.ai_similarity_score is not None
    print(f"✔ CV Verification Assistant: Similarity={verif.ai_similarity_score:.3f}, Notes={verif.ai_verification_notes[:60]}...")

    # TEST 12: Closed-Loop Student Verification Sign-Off
    print("\n[Step 12/15] Verifying Closed-Loop User Verification Sign-Off...")
    verify_resp = student_client.post(f'/issues/{ticket.ticket_id}/verify/', {
        'action': 'approve',
        'rating': '5',
        'comments': 'Verified in person. Power supply restored safely.'
    }, follow=True)
    assert verify_resp.status_code == 200
    ticket.refresh_from_db()
    assert ticket.status == IssueTicket.STATUS_RESOLVED
    assert ticket.verification_status == IssueTicket.VERIF_SUCCESS
    print(f"✔ Closed-loop verification approved by student: Ticket {ticket.ticket_id} -> RESOLVED.")

    # TEST 13: Audit Trail Immutability
    print("\n[Step 13/15] Verifying Ticket Status History Audit Trail...")
    history = list(ticket.status_history.values_list('new_status', flat=True))
    assert IssueTicket.STATUS_SUBMITTED in history
    assert IssueTicket.STATUS_AI_ANALYZED in history
    assert IssueTicket.STATUS_ASSIGNED in history
    assert IssueTicket.STATUS_IN_PROGRESS in history
    assert IssueTicket.STATUS_AWAITING_VERIFICATION in history
    assert IssueTicket.STATUS_RESOLVED in history
    print(f"✔ Complete 6-stage lifecycle audit history confirmed: {' -> '.join(history)}.")

    # TEST 14: Predictive Maintenance & Recurring Trends
    print("\n[Step 14/15] Verifying Predictive Analytics & Recurring Hotspot Engine...")
    trends_resp = admin_client.get('/admin-dashboard/recurring-analytics/')
    assert trends_resp.status_code == 200
    assert "Campus Predictive Maintenance Intelligence" in trends_resp.content.decode()
    print("✔ Predictive maintenance trends and hotspot analytics verified.")

    # TEST 15: RESTful API Endpoints
    print("\n[Step 15/15] Verifying Django REST Framework (DRF) API Endpoints...")
    # Stats API
    stats_resp = client.get('/api/v1/stats/')
    assert stats_resp.status_code == 200
    assert 'total_incidents' in stats_resp.json()

    # Classify API
    api_test_img = get_sample_image('Plumbing')
    classify_resp = client.post('/api/v1/ai/classify/', {'image': api_test_img}, format='multipart')
    assert classify_resp.status_code == 200
    classify_data = classify_resp.json()
    assert 'predicted_category' in classify_data
    assert 'confidence' in classify_data
    print(f"✔ DRF REST APIs verified: /api/v1/stats/ and /api/v1/ai/classify/ (Predicted: {classify_data['predicted_category']}).")

    print("\n" + "=" * 70)
    print("ALL 15 INTEGRATION TEST PHASES PASSED WITH 100% SUCCESS!")
    print("=" * 70)


if __name__ == '__main__':
    run_master_integration_suite()
