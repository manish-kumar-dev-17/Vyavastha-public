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
from issues.models import IssueTicket, Building, CampusLocation, InfrastructureAsset, IssueImage
from maintenance.models import ResolutionVerification

AI_ROOT = PROJECT_ROOT / 'ai_engine'
sys.path.insert(0, str(AI_ROOT))
from preprocessing.preprocessor import extract_visual_features
from inference.duplicate_detector import find_possible_duplicates, compute_cosine_similarity
from inference.verification_assistant import analyze_resolution_evidence
from inference.recurring_analytics import analyze_campus_failure_trends


def create_test_img(color=(50, 100, 200), name="test_ai.jpg"):
    img = Image.new('RGB', (100, 100), color=color)
    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    return SimpleUploadedFile(name, buf.getvalue(), content_type='image/jpeg')


def run_advanced_ai_tests():
    print("========== RUNNING PHASE 11, 12, 13: ADVANCED AI & PREDICTIVE ANALYTICS ==========")

    # 1. TEST MODEL 3: DUPLICATE DETECTION
    print("\n--- 1. Testing Model 3: Duplicate Issue Detection (Cosine Similarity) ---")
    student = User.objects.filter(role=User.ROLE_STUDENT).first()
    building = Building.objects.first()
    location = CampusLocation.objects.filter(building=building).first()

    # Image 1
    sample_img_1 = os.path.join(AI_ROOT, 'datasets', 'Plumbing', 'plumbing_001.jpg')
    with open(sample_img_1, 'rb') as f:
        img_file_1 = SimpleUploadedFile("leak_primary.jpg", f.read(), content_type="image/jpeg")

    client = Client()
    client.force_login(student)

    # Report primary ticket
    resp1 = client.post('/issues/report/', {
        'title': 'Leaking Washbasin Pipe in Restroom',
        'description': 'Heavy water dropping from washbasin pipe under the sink.',
        'building': building.id,
        'floor': location.floor,
        'room_or_area': location.room_or_area,
        'category': 'Plumbing',
        'image': img_file_1,
    }, follow=True)
    assert resp1.status_code == 200
    primary_ticket = IssueTicket.objects.filter(title='Leaking Washbasin Pipe in Restroom').first()
    assert primary_ticket is not None
    print(f"✔ Primary ticket logged: {primary_ticket.ticket_id}")

    # Report duplicate ticket at the same location with same/similar image
    sample_img_dup = os.path.join(AI_ROOT, 'datasets', 'Plumbing', 'plumbing_002.jpg')
    with open(sample_img_dup, 'rb') as f:
        img_file_dup = SimpleUploadedFile("leak_secondary.jpg", f.read(), content_type="image/jpeg")

    resp2 = client.post('/issues/report/', {
        'title': 'Another report of water leak in same restroom',
        'description': 'Sink is dripping water continuously on floor.',
        'building': building.id,
        'floor': location.floor,
        'room_or_area': location.room_or_area,
        'category': 'Plumbing',
        'image': img_file_dup,
    }, follow=True)
    assert resp2.status_code == 200
    duplicate_ticket = IssueTicket.objects.filter(title='Another report of water leak in same restroom').first()
    assert duplicate_ticket is not None

    # Verify duplicate detection flagged
    duplicate_ticket.refresh_from_db()
    assert duplicate_ticket.is_duplicate is True, "Duplicate flag was not set!"
    assert duplicate_ticket.parent_ticket == primary_ticket, f"Expected parent {primary_ticket.ticket_id}, got {duplicate_ticket.parent_ticket}"
    print(f"✔ Model 3 Duplicate Detection: Ticket {duplicate_ticket.ticket_id} automatically flagged as duplicate of {primary_ticket.ticket_id} (Score: {duplicate_ticket.ai_prediction.duplicate_risk_score:.2f})!")

    # Verify duplicate banner in detail view
    det_resp = client.get(f'/issues/{duplicate_ticket.ticket_id}/')
    assert "Possible Duplicate Issue Detected by AI" in det_resp.content.decode()
    print("✔ Duplicate warning banner displayed on ticket detail interface.")

    # 2. TEST MODEL 4: RESOLUTION VERIFICATION ASSISTANT
    print("\n--- 2. Testing Model 4: Resolution Verification Assistant ---")
    before_img_path = sample_img_1
    after_img_path = os.path.join(AI_ROOT, 'datasets', 'Cleanliness', 'cleanliness_001.jpg')

    # A. Suspicious identical test
    suspicious_check = analyze_resolution_evidence(before_img_path, before_img_path)
    assert suspicious_check['is_suspicious_identical'] is True
    print("✔ Model 4 Fraud/Duplicate Guard: Detected identical re-uploaded before photo as suspicious.")

    # B. Legitimate repair evidence test
    verif_res = analyze_resolution_evidence(before_img_path, after_img_path)
    assert verif_res['is_valid_evidence'] is True
    assert verif_res['structural_change_score'] > 0
    assert len(verif_res['observations']) >= 2
    print(f"✔ Model 4 Verification Assistant: Structural change score = {verif_res['structural_change_score']}%, Calibrated confidence = {verif_res['confidence_score']*100:.1f}%.")

    # 3. TEST MODEL 5: RECURRING ISSUE ANALYTICS & PREDICTIVE MAINTENANCE
    print("\n--- 3. Testing Model 5: Recurring Trends & Predictive Analytics ---")
    trends = analyze_campus_failure_trends()
    assert len(trends['building_stats']) > 0, "Building stats empty!"
    assert len(trends['dept_performance']) > 0, "Department performance empty!"
    assert len(trends['recommendations']) > 0, "Predictive recommendations empty!"

    top_building = trends['building_stats'][0]
    print(f"✔ Building Recurring Density: Top hotspot is {top_building['building'].name} with {top_building['total_incidents']} incidents.")
    print(f"✔ Automated Preventative Directives Generated: {len(trends['recommendations'])} actionable directives.")
    for r in trends['recommendations'][:2]:
        print(f"   [{r['level']}] {r['title']}: {r['recommendation']}")

    # 4. Test Admin Recurring Analytics Web Dashboard
    admin_user = User.objects.filter(role=User.ROLE_ADMIN).first()
    admin_client = Client()
    admin_client.force_login(admin_user)

    web_resp = admin_client.get('/admin-dashboard/recurring-analytics/')
    assert web_resp.status_code == 200, f"Recurring analytics page failed: {web_resp.status_code}"
    web_content = web_resp.content.decode()
    assert "Campus Predictive Maintenance Intelligence" in web_content
    assert "Automated Preventative Maintenance Directives" in web_content
    assert "Building Incident Density Hotspots" in web_content
    print("✔ Admin Predictive Maintenance Web Dashboard loaded (Status: 200 OK).")

    print("\nALL PHASE 11, 12, 13 ADVANCED AI & PREDICTIVE CHECKS PASSED! (100% PASS)")


if __name__ == '__main__':
    run_advanced_ai_tests()
