import os
import sys
import numpy as np
from PIL import Image, ImageFilter

AI_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AI_ROOT)
from preprocessing.preprocessor import load_and_preprocess_image, extract_visual_features
from inference.duplicate_detector import compute_cosine_similarity


def analyze_resolution_evidence(before_image_input, after_image_input):
    """
    Computer Vision repair verification assistance module.
    Compares original issue photograph with after-repair resolution photograph.
    Evaluates:
    - Evidence legitimacy (detects fraudulent duplicate uploads)
    - Structural edge and surface shift
    - Defect region clearing
    """
    # 1. Load standard 224x224 RGB images
    img_before = load_and_preprocess_image(before_image_input)
    img_after = load_and_preprocess_image(after_image_input)

    # 2. Extract 256-dimensional feature embeddings
    feat_before = extract_visual_features(img_before)
    feat_after = extract_visual_features(img_after)

    raw_similarity = compute_cosine_similarity(feat_before, feat_after)

    # 3. Detect Identical / Fake Uploads
    if raw_similarity >= 0.985:
        return {
            'is_valid_evidence': False,
            'is_suspicious_identical': True,
            'similarity_score': round(raw_similarity, 4),
            'structural_change_score': 0.0,
            'confidence_score': 0.15,
            'status': 'SUSPICIOUS_IDENTICAL_PHOTO',
            'observations': [
                "WARNING: Before and after photographs are virtually identical (similarity > 98%).",
                "The repair evidence may be duplicate. Physical inspection required."
            ]
        }

    # 4. Pixel-wise structural and luminance analysis
    arr_before = np.asarray(img_before.convert('L'), dtype=np.float32) / 255.0
    arr_after = np.asarray(img_after.convert('L'), dtype=np.float32) / 255.0

    abs_diff = np.abs(arr_after - arr_before)
    mean_pixel_change = float(np.mean(abs_diff))

    # 5. High-Frequency Edge Defect Analysis (Laplacian Filter)
    lap_before = np.asarray(img_before.convert('L').filter(ImageFilter.FIND_EDGES), dtype=np.float32) / 255.0
    lap_after = np.asarray(img_after.convert('L').filter(ImageFilter.FIND_EDGES), dtype=np.float32) / 255.0

    edge_energy_before = float(np.mean(lap_before))
    edge_energy_after = float(np.mean(lap_after))

    observations = []

    # Calibrate structural change score (0 to 100)
    change_score = round(min(100.0, mean_pixel_change * 250.0), 1)

    if edge_energy_after < edge_energy_before:
        edge_diff_pct = round((edge_energy_before - edge_energy_after) / (edge_energy_before + 1e-6) * 100, 1)
        observations.append(f"High-frequency surface irregularities reduced by {edge_diff_pct}%.")

    if mean_pixel_change > 0.08:
        observations.append("Significant physical surface transformation detected between before and after images.")
    else:
        observations.append("Moderate localized repair evidence identified.")

    observations.append(f"Visual embedding cosine distance: {round(1.0 - raw_similarity, 3)}.")
    observations.append("Manual student and admin sign-off required to confirm operational repair.")

    # Calibrated confidence (0.50 to 0.95)
    calibrated_confidence = round(min(0.95, max(0.55, (1.0 - raw_similarity) * 0.8 + 0.4)), 2)

    return {
        'is_valid_evidence': True,
        'is_suspicious_identical': False,
        'similarity_score': round(raw_similarity, 4),
        'structural_change_score': change_score,
        'confidence_score': calibrated_confidence,
        'status': 'EVIDENCE_VERIFIED_SUITABLE',
        'observations': observations
    }
