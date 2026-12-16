import os
import sys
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
from issues.models import IssueTicket, Building, CampusLocation, AIPrediction

AI_ROOT = PROJECT_ROOT / 'ai_engine'
sys.path.insert(0, str(AI_ROOT))
from preprocessing.preprocessor import extract_visual_features, load_and_preprocess_image
from inference.classifier import predict_category
from inference.severity_engine import calculate_severity_and_priority


def run_ai_engine_tests():
    print("========== RUNNING PHASE 7 & 8: AI VISUAL CLASSIFIER & SEVERITY ENGINE ==========")

    # 1. Test Feature Extractor
    sample_img_path = os.path.join(AI_ROOT, 'datasets', 'Electrical', 'electrical_000.jpg')
    assert os.path.exists(sample_img_path), f"Sample image missing at {sample_img_path}"
    features = extract_visual_features(sample_img_path)
    assert len(features) == 256, f"Expected 256 features, got {len(features)}"
    norm = float(round(float((features**2).sum()), 2))
    assert norm == 1.0, f"Expected unit norm 1.0, got {norm}"
    print(f"✔ Visual Feature Extractor verified: 256-dimensional unit embedding.")

    # 2. Test Model 1 Classifier Inference
    inference_res = predict_category(sample_img_path)
    assert 'predicted_category' in inference_res
    assert 'confidence' in inference_res
    assert 'top_predictions' in inference_res
    assert inference_res['confidence'] > 0.50
    print(f"✔ Live Visual Classifier Inference: Predicted '{inference_res['predicted_category']}' with {inference_res['confidence']*100:.1f}% confidence (Latency: {inference_res['latency_ms']} ms).")

    # 3. Test Model 2 Severity & Priority Engine
    # Critical Hazard Test
    crit_result = calculate_severity_and_priority(
        category='Electrical',
        description='Dangerous spark and fire smoke coming from main switchboard breaker.',
        location_type='LAB'
    )
    assert crit_result['severity'] == 'Critical', f"Expected Critical, got {crit_result['severity']}"
    assert crit_result['sla_hours'] == 4, f"Expected 4h SLA, got {crit_result['sla_hours']}"
    assert crit_result['priority_score'] >= 8.5
    print(f"✔ Severity Engine (Critical Safety Hazard): Priority = {crit_result['priority_score']}/10, Severity = Critical, SLA = 4h.")

    # Low Hazard Test
    low_result = calculate_severity_and_priority(
        category='Cleanliness',
        description='Dry leaf litter scattered near corridor doorway.',
        location_type='OUTDOOR'
    )
    assert low_result['severity'] in ['Low', 'Medium']
    print(f"✔ Severity Engine (Standard Maintenance): Priority = {low_result['priority_score']}/10, Severity = {low_result['severity']}, SLA = {low_result['sla_hours']}h.")

    # 4. Test End-to-End Integration in Django Issue Reporting
    client = Client()
    student = User.objects.filter(role=User.ROLE_STUDENT).first()
    client.force_login(student)

    building = Building.objects.first()

    with open(sample_img_path, 'rb') as f:
        uploaded_img = SimpleUploadedFile("electrical_issue.jpg", f.read(), content_type="image/jpeg")

    post_data = {
        'title': 'High Voltage Spark in CS Lab Power Distribution',
        'description': 'Continuous spark and electrical humming from the laboratory distribution box.',
        'building': building.id,
        'floor': 1,
        'room_or_area': 'CS Lab 101',
        'category': '',  # Leave blank for AI auto-classification!
        'image': uploaded_img,
    }

    report_resp = client.post('/issues/report/', post_data, follow=True)
    assert report_resp.status_code == 200

    new_ticket = IssueTicket.objects.filter(title='High Voltage Spark in CS Lab Power Distribution').first()
    assert new_ticket is not None
    assert new_ticket.category == 'Electrical', f"AI auto-classification failed: got {new_ticket.category}"
    assert new_ticket.status == IssueTicket.STATUS_AI_ANALYZED, f"Expected AI Analyzed, got {new_ticket.status}"
    assert new_ticket.severity == 'Critical', f"Expected Critical severity, got {new_ticket.severity}"
    assert new_ticket.assigned_department.code == 'DEPT-ELEC', f"Expected DEPT-ELEC, got {new_ticket.assigned_department}"

    # Check AIPrediction in DB
    ai_record = AIPrediction.objects.filter(ticket=new_ticket).first()
    assert ai_record is not None, "AIPrediction DB record missing!"
    assert ai_record.predicted_category == 'Electrical'
    assert len(ai_record.feature_vector) == 256
    print(f"✔ End-to-End Django Integration: Ticket {new_ticket.ticket_id} automatically classified as '{new_ticket.category}' with {new_ticket.severity} severity & delegated to {new_ticket.assigned_department.name}!")

    print("\nALL PHASE 7 & 8 AI/ML ENGINE CHECKS PASSED SUCCESSFULLY! (100% PASS)")


if __name__ == '__main__':
    run_ai_engine_tests()
