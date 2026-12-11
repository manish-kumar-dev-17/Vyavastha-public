import re
from datetime import timedelta
from django.utils import timezone


# Critical hazard trigger words requiring immediate safety escalation
CRITICAL_SAFETY_KEYWORDS = [
    r'\bspark\b', r'\bsparks\b', r'\bshock\b', r'\belectrocution\b', r'\bfire\b',
    r'\bsmoke\b', r'\bshort\s*circuit\b', r'\bcollapse\b', r'\bgas\b', r'\bflame\b',
    r'\bexposed\s*wire\b', r'\bhigh\s*voltage\b', r'\bblast\b', r'\bexplosion\b'
]

HIGH_HAZARD_KEYWORDS = [
    r'\bflood\b', r'\bflooding\b', r'\bleak\b', r'\bleaking\b', r'\boverflow\b',
    r'\bbroken\s*glass\b', r'\bslippery\b', r'\bblackout\b', r'\bfissure\b',
    r'\bdeep\s*crack\b', r'\bceiling\s*fall\b'
]


CATEGORY_BASE_WEIGHTS = {
    'Electrical': 7.5,
    'Water Leakage': 7.0,
    'Infrastructure Damage': 6.5,
    'Plumbing': 5.5,
    'Furniture': 4.0,
    'Cleanliness': 3.0,
    'Other/Unknown': 4.5,
}

LOCATION_WEIGHTS = {
    'LAB': 1.8,
    'AUDITORIUM': 1.4,
    'LIBRARY': 1.2,
    'CLASSROOM': 1.0,
    'RESTROOM': 0.9,
    'CANTEEN': 0.8,
    'OFFICE': 0.7,
    'CORRIDOR': 0.5,
    'OUTDOOR': 0.3,
    'OTHER': 0.5,
}


def calculate_severity_and_priority(
    category,
    description="",
    location_type="CLASSROOM",
    asset=None,
    recurrence_count=0,
    confidence=1.0
):
    """
    Transparent multi-factor priority and safety escalation engine.
    Calculates numerical priority (1.0 to 10.0), severity category, and SLA deadline.
    """
    desc_lower = (description or "").lower()
    risk_factors = []

    # 1. Base Score from Category
    base_score = CATEGORY_BASE_WEIGHTS.get(category, 4.5)

    # 2. Safety Risk Keyword Escalation (Overrides everything if life-safety hazard detected)
    is_critical_hazard = False
    for pattern in CRITICAL_SAFETY_KEYWORDS:
        if re.search(pattern, desc_lower):
            is_critical_hazard = True
            risk_factors.append(f"Critical Safety Trigger: matched '{pattern}'")
            break

    is_high_hazard = False
    if not is_critical_hazard:
        for pattern in HIGH_HAZARD_KEYWORDS:
            if re.search(pattern, desc_lower):
                is_high_hazard = True
                risk_factors.append(f"High Hazard Alert: matched '{pattern}'")
                break

    # 3. Location Criticality
    loc_bonus = LOCATION_WEIGHTS.get(location_type, 0.5)
    if loc_bonus >= 1.0:
        risk_factors.append(f"High-Density Academic Area ({location_type})")

    # 4. Asset Criticality
    asset_bonus = 0.0
    if asset:
        asset_name = asset.name.lower()
        if any(w in asset_name for w in ['panel', 'switch', 'transformer', 'ups', 'cooler']):
            asset_bonus = 1.2
            risk_factors.append(f"Critical Infrastructure Asset ({asset.asset_id})")
        else:
            asset_bonus = 0.5

    # 5. Recurrence Penalty (repeated failures at same location)
    recurrence_bonus = min(float(recurrence_count) * 0.6, 2.0)
    if recurrence_count > 0:
        risk_factors.append(f"Recurrent Failure (previous incidents: {recurrence_count})")

    # Calculate final composite score
    composite_score = base_score + loc_bonus + asset_bonus + recurrence_bonus

    if is_critical_hazard:
        composite_score = max(composite_score, 9.2)
    elif is_high_hazard:
        composite_score = max(composite_score, 7.5)

    # Clamp between 1.0 and 10.0
    final_score = round(max(1.0, min(10.0, composite_score)), 1)

    # Map to Severity Classification and SLA Target
    if final_score >= 8.5 or is_critical_hazard:
        severity = 'Critical'
        sla_hours = 4
    elif final_score >= 6.5:
        severity = 'High'
        sla_hours = 12
    elif final_score >= 4.5:
        severity = 'Medium'
        sla_hours = 24
    else:
        severity = 'Low'
        sla_hours = 48

    deadline = timezone.now() + timedelta(hours=sla_hours)

    return {
        'severity': severity,
        'priority_score': final_score,
        'sla_hours': sla_hours,
        'deadline': deadline,
        'risk_factors': risk_factors,
    }
