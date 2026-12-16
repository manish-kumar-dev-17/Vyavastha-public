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


def run_landing_tests():
    print("========== RUNNING PHASE 4: LANDING PAGE & UI VERIFICATION ==========")
    client = Client()

    response = client.get('/')
    assert response.status_code == 200, f"Landing page failed to load: {response.status_code}"
    content = response.content.decode()

    # 1. Brand identity and tagline
    assert "VYAVASHTA" in content, "Brand title VYAVASHTA not found!"
    assert "Report It. Track It." in content, "Official tagline not found in landing hero!"
    print("✔ Brand identity and official tagline verified.")

    # 2. Closed-Loop 4-step workflow
    assert "The Closed-Loop Infrastructure Lifecycle" in content, "Workflow section missing!"
    assert "Report It" in content and "Fix It" in content and "Verify It" in content, "Lifecycle steps missing!"
    print("✔ Closed-loop 4-step workflow verified.")

    # 3. AI & Computer Vision Capabilities
    assert "MobileNetV2 Vision" in content, "MobileNetV2 feature card missing!"
    assert "Duplicate Detection" in content, "Duplicate detection feature card missing!"
    assert "Dynamic Severity Engine" in content, "Severity engine feature card missing!"
    assert "Verification Assistant" in content, "Resolution verification feature card missing!"
    print("✔ AI/Computer Vision capability showcase verified.")

    # 4. Facility Categories
    categories = ["Plumbing", "Electrical", "Furniture", "Cleanliness", "Civil Damage", "Water Leakage"]
    for cat in categories:
        assert cat in content, f"Category '{cat}' missing from landing page showcase!"
    print("✔ All 6 facility infrastructure categories verified.")

    # 5. Role-specific stakeholder benefits
    assert "Students" in content and "Faculty" in content and "Maintenance Staff" in content and "Administrators" in content, "Stakeholder roles missing!"
    print("✔ Multi-stakeholder benefit panels verified.")

    # 6. CTAs and navigation links
    assert "/login/" in content and "/register/" in content, "Auth CTA links missing!"
    print("✔ Call-to-action buttons (Sign In / Register) verified.")

    print("\nALL PHASE 4 LANDING PAGE & UI CHECKS PASSED SUCCESSFULLY! (100% PASS)")


if __name__ == '__main__':
    run_landing_tests()
