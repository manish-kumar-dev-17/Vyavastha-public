import numpy as np


def compute_cosine_similarity(vec1, vec2):
    """
    Computes cosine similarity between two feature vectors: dot(u, v) / (||u|| * ||v||).
    """
    u = np.array(vec1, dtype=np.float32)
    v = np.array(vec2, dtype=np.float32)

    norm_u = np.linalg.norm(u)
    norm_v = np.linalg.norm(v)

    if norm_u == 0 or norm_v == 0:
        return 0.0

    return float(np.dot(u, v) / (norm_u * norm_v))


def find_possible_duplicates(new_features, new_ticket, open_tickets_queryset, threshold=0.72):
    """
    Compares newly uploaded issue features against open tickets in the campus database.
    Weights image similarity with physical location, building, and category matching.
    """
    candidates = []

    for open_ticket in open_tickets_queryset:
        # Skip comparing with self
        if open_ticket.id == new_ticket.id:
            continue

        # Must match category if both are classified
        if (
            open_ticket.category not in ('', 'Other/Unknown') and
            new_ticket.category not in ('', 'Other/Unknown') and
            open_ticket.category != new_ticket.category
        ):
            continue

        # Must be same physical room/location (or same tracked asset) to avoid cross-room false duplicates
        same_asset = bool(new_ticket.asset_id and open_ticket.asset_id == new_ticket.asset_id)
        if (
            not same_asset and
            new_ticket.location_id and
            open_ticket.location_id and
            open_ticket.location_id != new_ticket.location_id
        ):
            continue

        # Get existing feature vector from AIPrediction if available
        ai_pred = getattr(open_ticket, 'ai_prediction', None)
        if not ai_pred or not ai_pred.feature_vector:
            continue

        raw_sim = compute_cosine_similarity(new_features, ai_pred.feature_vector)

        # Spatial and Domain weight adjustments
        location_bonus = 0.0
        reasons = []

        # 1. Exact physical location match
        if new_ticket.location_id and open_ticket.location_id == new_ticket.location_id:
            location_bonus += 0.15
            reasons.append("Identical Room / Physical Location")
        elif new_ticket.building_id and open_ticket.building_id == new_ticket.building_id:
            location_bonus += 0.05
            reasons.append("Same Campus Building")

        # 2. Same Infrastructure Asset
        if same_asset:
            location_bonus += 0.20
            reasons.append(f"Same Tracked Asset ({new_ticket.asset.asset_id})")

        # 3. Same Category
        if open_ticket.category == new_ticket.category:
            location_bonus += 0.08
            reasons.append(f"Identical Category ({new_ticket.category})")

        composite_score = round(min(1.0, raw_sim + location_bonus), 4)

        if composite_score >= threshold:
            candidates.append({
                'ticket': open_ticket,
                'composite_similarity': composite_score,
                'raw_image_similarity': round(raw_sim, 4),
                'match_reasons': reasons
            })

    # Sort descending by composite similarity
    candidates.sort(key=lambda x: x['composite_similarity'], reverse=True)
    return candidates
