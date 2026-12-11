import math
import re
import numpy as np
from PIL import Image, ExifTags

import sys
import os
AI_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_ROOT not in sys.path:
    sys.path.insert(0, AI_ROOT)
from preprocessing.preprocessor import load_and_preprocess_image


# Outside-college / non-academic-building area trigger keywords
OUTSIDE_BUILDING_KEYWORDS = [
    r'\bcanteen\b', r'\bcantten\b', r'\bcafeteria\b', r'\bfood\s*court\b',
    r'\btea\s*stall\b', r'\bjuice\s*shop\b', r'\bbakery\b', r'\bmess\b',
    r'\boutside\b', r'\boutdoor\b', r'\boutdoors\b', r'\bout\s*of\s*campus\b',
    r'\bmain\s*gate\b', r'\bgate\b', r'\bparking\b', r'\bbike\s*stand\b',
    r'\bplayground\b', r'\bplay\s*ground\b', r'\bsports\s*ground\b',
    r'\bcricket\b', r'\bfootball\b', r'\bbasketball\b', r'\bgarden\b',
    r'\blawn\b', r'\bcourtyard\b', r'\byard\b', r'\bopen\s*air\b',
    r'\bbus\s*stop\b', r'\bbus\s*bay\b', r'\broad\b', r'\bfootpath\b',
    r'\bpavement\b', r'\bgazebo\b', r'\bstreet\b'
]

# Phrases indicating explicitly inside a building (override keyword ambiguity if needed)
INSIDE_BUILDING_OVERRIDES = [
    r'\binside\s*(the\s*)?(college|building|block|classroom|lab|corridor|hall)\b'
]


def _haversine_meters(lat1, lon1, lat2, lon2):
    """Computes great-circle distance in meters between two GPS points."""
    r = 6371000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    return 2.0 * r * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def _dms_to_decimal(dms, ref):
    """Converts EXIF DMS tuple + N/S/E/W ref to signed decimal degrees."""
    def _val(x):
        return float(x[0]) / float(x[1]) if isinstance(x, tuple) else float(x)
    degrees = _val(dms[0])
    minutes = _val(dms[1])
    seconds = _val(dms[2])
    decimal = degrees + (minutes / 60.0) + (seconds / 3600.0)
    if ref in ['S', 'W']:
        decimal = -decimal
    return decimal


def extract_exif_gps(image_input):
    """Extracts (latitude, longitude) from image EXIF metadata if available."""
    try:
        if isinstance(image_input, Image.Image):
            img = image_input
        elif hasattr(image_input, 'seek'):
            image_input.seek(0)
            img = Image.open(image_input)
            image_input.seek(0)
        else:
            img = Image.open(image_input)

        exif_raw = img.getexif()
        if not exif_raw:
            return None

        gps_ifd = exif_raw.get_ifd(0x8825)  # GPSInfo IFD tag
        if not gps_ifd:
            return None

        gps_data = {}
        for tag_id, val in gps_ifd.items():
            tag_name = ExifTags.GPSTAGS.get(tag_id, tag_id)
            gps_data[tag_name] = val

        if 'GPSLatitude' in gps_data and 'GPSLongitude' in gps_data:
            lat = _dms_to_decimal(gps_data['GPSLatitude'], gps_data.get('GPSLatitudeRef', 'N'))
            lon = _dms_to_decimal(gps_data['GPSLongitude'], gps_data.get('GPSLongitudeRef', 'E'))
            return (round(lat, 6), round(lon, 6))
    except Exception:
        return None
    return None


def detect_outdoor_scene(image_input):
    """
    Lightweight Computer Vision scene check using Pillow/NumPy.
    Detects strong outdoor sky or vegetation/foliage regions while avoiding
    false positives on indoor infrastructure photos.
    """
    try:
        img = load_and_preprocess_image(image_input)
        arr = np.asarray(img, dtype=np.float32) / 255.0
        hsv = np.asarray(img.convert('HSV'), dtype=np.float32) / 255.0

        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        sat = hsv[:, :, 1]
        val = hsv[:, :, 2]

        # Top 40% of image: natural blue sky check (saturated cool blue, bright)
        top_h = int(arr.shape[0] * 0.40)
        r_top, g_top, b_top = r[:top_h, :], g[:top_h, :], b[:top_h, :]
        sat_top, val_top = sat[:top_h, :], val[:top_h, :]

        sky_mask = (
            (b_top - r_top >= 0.11) &
            (b_top >= g_top - 0.02) &
            (sat_top >= 0.20) &
            (val_top >= 0.50)
        )
        sky_ratio = float(np.mean(sky_mask))

        # Full image: green grass / tree foliage check (natural outdoor green)
        foliage_mask = (
            (g - r >= 0.06) &
            (g - b >= 0.05) &
            (sat >= 0.22) &
            (val >= 0.18) &
            (val <= 0.88)
        )
        foliage_ratio = float(np.mean(foliage_mask))

        is_outdoor = (
            sky_ratio >= 0.22 or
            foliage_ratio >= 0.15 or
            (sky_ratio >= 0.10 and foliage_ratio >= 0.08)
        )
        return {
            'is_outdoor': bool(is_outdoor),
            'sky_ratio': round(sky_ratio, 3),
            'foliage_ratio': round(foliage_ratio, 3),
        }
    except Exception:
        return {'is_outdoor': False, 'sky_ratio': 0.0, 'foliage_ratio': 0.0}


def _format_distance(meters):
    if meters >= 1000:
        return f"{meters / 1000.0:.2f} km ({meters:.0f}m)"
    return f"{meters:.0f}m"


def validate_inside_college_building(
    image_input=None,
    title="",
    description="",
    room_or_area="",
    building=None,
    user_lat=None,
    user_lng=None,
    max_campus_radius_meters=300.0
):
    """
    Validates that a reported complaint originates inside the college building.
    Combines:
    1. Live Browser Device GPS geofence check against Building coordinates (when user_lat/user_lng supplied).
    2. Photo EXIF GPS geofence check against Building coordinates (when EXIF GPS exists).
    3. Outside-building area/description keyword recognition (e.g., canteen, gate, parking, ground).
    4. Computer Vision outdoor scene (sky + foliage) recognition.
    """
    reasons = []
    combined_text = f"{room_or_area or ''} {title or ''} {description or ''}".lower()

    # 1. Live Device / Browser GPS Geofencing
    device_gps = None
    distance_m = None
    try:
        if user_lat not in (None, '') and user_lng not in (None, ''):
            d_lat = float(user_lat)
            d_lng = float(user_lng)
            device_gps = (round(d_lat, 6), round(d_lng, 6))
            if building and building.latitude is not None and building.longitude is not None:
                distance_m = round(
                    _haversine_meters(
                        d_lat, d_lng,
                        float(building.latitude), float(building.longitude)
                    ),
                    1
                )
                if distance_m > max_campus_radius_meters:
                    reasons.append(
                        f"Your current device location is {_format_distance(distance_m)} away from {building.name} (allowed radius: {int(max_campus_radius_meters)}m)."
                    )
    except (TypeError, ValueError):
        pass

    # 2. Text / Area Keyword Recognition (e.g., canteen, gate, parking, outdoor ground)
    matched_keywords = []
    for pattern in OUTSIDE_BUILDING_KEYWORDS:
        m = re.search(pattern, combined_text)
        if m:
            matched_keywords.append(m.group(0))

    if matched_keywords:
        reasons.append(
            f"Detected outside-building area reference ('{matched_keywords[0]}')."
        )

    # 3. Photo EXIF GPS Geofencing
    exif_gps = None
    if image_input is not None:
        exif_gps = extract_exif_gps(image_input)
        if exif_gps and building and building.latitude is not None and building.longitude is not None:
            exif_dist = round(
                _haversine_meters(
                    exif_gps[0], exif_gps[1],
                    float(building.latitude), float(building.longitude)
                ),
                1
            )
            distance_m = exif_dist if distance_m is None else max(distance_m, exif_dist)
            if exif_dist > max_campus_radius_meters:
                reasons.append(
                    f"Photo GPS location is {_format_distance(exif_dist)} away from {building.name} (allowed radius: {int(max_campus_radius_meters)}m)."
                )

    # 4. Computer Vision Outdoor Scene Check
    cv_scene = {'is_outdoor': False, 'sky_ratio': 0.0, 'foliage_ratio': 0.0}
    if image_input is not None:
        cv_scene = detect_outdoor_scene(image_input)
        if cv_scene['is_outdoor']:
            reasons.append(
                f"Uploaded photograph appears to be taken outdoors (sky: {cv_scene['sky_ratio']*100:.0f}%, greenery: {cv_scene['foliage_ratio']*100:.0f}%)."
            )

    is_allowed = len(reasons) == 0
    return {
        'is_allowed': is_allowed,
        'message': (
            "Please upload the complaint inside the college building only."
            if not is_allowed else "Location verified inside college building."
        ),
        'reasons': reasons,
        'device_gps': device_gps,
        'exif_gps': exif_gps,
        'distance_meters': distance_m,
        'cv_scene': cv_scene,
    }
