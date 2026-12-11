import os
import re
import sys
import time
import joblib
import numpy as np

AI_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AI_ROOT)
from preprocessing.preprocessor import extract_visual_features, load_and_preprocess_image

MODEL_PATH = os.path.join(AI_ROOT, 'models', 'mobilenet_issue_classifier.joblib')

# In-memory model cache
_LOADED_MODEL_ARTIFACT = None

# Domain keyword dictionary for multimodal (Text + Vision) category fusion
TEXT_DOMAIN_KEYWORDS = {
    'Electrical': [
        r'\bfan\b', r'\bceiling\s*fan\b', r'\bexhaust\s*fan\b', r'\blight\b',
        r'\bbulb\b', r'\btube\s*light\b', r'\btubelight\b', r'\bled\b',
        r'\bswitch\b', r'\bswitchboard\b', r'\bsocket\b', r'\bplug\b',
        r'\bwire\b', r'\bwiring\b', r'\bspark\b', r'\bshort\s*circuit\b',
        r'\bshock\b', r'\bpower\b', r'\belectric\b', r'\belectrical\b',
        r'\belectricity\b', r'\bac\b', r'\bair\s*conditioner\b', r'\bprojector\b',
        r'\bcomputer\b', r'\bpc\b', r'\bmonitor\b', r'\bups\b', r'\binverter\b',
        r'\bmcb\b', r'\bbreaker\b', r'\bfuse\b', r'\bvoltage\b', r'\bregulator\b'
    ],
    'Plumbing': [
        r'\btap\b', r'\bfaucet\b', r'\bpipe\b', r'\bsink\b', r'\bbasin\b',
        r'\bwash\s*basin\b', r'\btoilet\b', r'\burinal\b', r'\bflush\b',
        r'\bcommode\b', r'\bdrain\b', r'\bdrainage\b', r'\bclog\b', r'\bclogged\b',
        r'\bvalve\b', r'\bshower\b', r'\bwater\s*cooler\b', r'\bplumbing\b',
        r'\bplumber\b', r'\bwashroom\b', r'\brestroom\b'
    ],
    'Water Leakage': [
        r'\bleak\b', r'\bleaking\b', r'\bleakage\b', r'\bdrip\b', r'\bdripping\b',
        r'\bseepage\b', r'\bdamp\b', r'\bpuddle\b', r'\bflood\b', r'\bflooding\b',
        r'\boverflow\b', r'\bwater\s*logging\b', r'\bwater\s*drip\b'
    ],
    'Furniture': [
        r'\bchair\b', r'\bdesk\b', r'\bbench\b', r'\btable\b', r'\bpodium\b',
        r'\bcupboard\b', r'\blocker\b', r'\bshelf\b', r'\bdoor\b', r'\bhinge\b',
        r'\blatch\b', r'\block\b', r'\bwhiteboard\b', r'\bblackboard\b',
        r'\balmirah\b', r'\bstool\b', r'\bfurniture\b', r'\bwooden\b'
    ],
    'Cleanliness': [
        r'\bdirty\b', r'\bdust\b', r'\bdustbin\b', r'\btrash\b', r'\bgarbage\b',
        r'\blitter\b', r'\bwaste\b', r'\bsmell\b', r'\bodor\b', r'\bstink\b',
        r'\bstain\b', r'\bunclean\b', r'\bsweep\b', r'\bmop\b', r'\bsanitation\b',
        r'\bclean\b', r'\bcockroach\b', r'\bspit\b'
    ],
    'Infrastructure Damage': [
        r'\bcrack\b', r'\bcracked\b', r'\bwall\b', r'\bceiling\b', r'\bplaster\b',
        r'\btile\b', r'\btiles\b', r'\bfloor\b', r'\broof\b', r'\bpeeling\b',
        r'\bbroken\s*wall\b', r'\bstair\b', r'\brailing\b', r'\bpillar\b',
        r'\bconcrete\b', r'\bfissure\b', r'\bwindow\s*glass\b'
    ],
}


def _compute_text_category_scores(title="", description=""):
    """Computes normalized domain match weights from complaint title and description."""
    title_l = (title or "").lower()
    desc_l = (description or "").lower()
    scores = {}

    for cat, patterns in TEXT_DOMAIN_KEYWORDS.items():
        score = 0.0
        for pat in patterns:
            title_hits = len(re.findall(pat, title_l))
            desc_hits = len(re.findall(pat, desc_l))
            score += (title_hits * 2.0) + (desc_hits * 1.0)
        if score > 0:
            scores[cat] = score

    return scores


def get_model():
    global _LOADED_MODEL_ARTIFACT
    if _LOADED_MODEL_ARTIFACT is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"Model artifact not found at {MODEL_PATH}. Run training first.")
        _LOADED_MODEL_ARTIFACT = joblib.load(MODEL_PATH)
    return _LOADED_MODEL_ARTIFACT


def predict_category(image_input, title="", description=""):
    """
    Runs multimodal inference on an issue photograph + optional title/description text.
    Returns:
    - predicted_category: str
    - confidence: float (0.0 to 1.0)
    - top_predictions: dict {class: probability}
    - feature_vector: list of floats (256-dim embedding)
    - latency_ms: float
    - requires_manual_confirmation: bool
    """
    start_time = time.perf_counter()
    model_bundle = get_model()
    classifier = model_bundle['classifier']
    categories = list(model_bundle['categories'])

    # 1. Visual feature extraction & MLP probability prediction
    features = extract_visual_features(image_input)
    features_input = features.reshape(1, -1)
    visual_probs = classifier.predict_proba(features_input)[0]
    visual_prob_map = {cat: float(prob) for cat, prob in zip(categories, visual_probs)}
    top_visual_prob = max(visual_probs)

    # 2. Multimodal Text + Vision Fusion (prevents synthetic visual bias on real-world photos)
    text_scores = _compute_text_category_scores(title=title, description=description)
    if text_scores:
        total_text = sum(text_scores.values())
        text_prob_map = {cat: text_scores.get(cat, 0.0) / total_text for cat in categories}
        # Give text strong priority when visual confidence is weak/uncertain (< 0.70)
        text_weight = 0.80 if top_visual_prob < 0.70 else 0.50
        fused_prob_map = {
            cat: (text_weight * text_prob_map[cat]) + ((1.0 - text_weight) * visual_prob_map[cat])
            for cat in categories
        }
    else:
        fused_prob_map = visual_prob_map

    # 3. Format top predictions
    cat_prob_pairs = sorted(fused_prob_map.items(), key=lambda x: x[1], reverse=True)
    top_pred_dict = {cat: round(float(prob), 4) for cat, prob in cat_prob_pairs[:4]}

    top_category, top_confidence = cat_prob_pairs[0]
    latency_ms = (time.perf_counter() - start_time) * 1000.0

    # Low confidence threshold
    requires_manual_confirmation = bool(top_confidence < 0.45)

    return {
        'predicted_category': top_category,
        'confidence': float(round(top_confidence, 4)),
        'top_predictions': top_pred_dict,
        'feature_vector': features.tolist(),
        'latency_ms': float(round(latency_ms, 2)),
        'requires_manual_confirmation': requires_manual_confirmation,
        'model_version': model_bundle.get('version', 'v1.0.0')
    }
