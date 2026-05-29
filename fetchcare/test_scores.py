import io
import torch
import numpy as np
import torchvision.transforms as transforms
from PIL import Image

from ai_features.mood_detector import detect_mood, _analyze_image_features, _compute_mood_scores

def eval_image(name, brightness, warmth, saturation, edge, contrast, r, g, b):
    # Mock features directly to see how the scoring function responds to pure features
    features = {
        'brightness': brightness,
        'warmth': warmth,
        'saturation': saturation,
        'edge_intensity': edge,
        'contrast': contrast,
        'r_dominance': r,
        'g_dominance': g,
        'b_dominance': b,
    }
    
    scores = _compute_mood_scores(features)
    
    # Sort and calculate percentages
    sorted_moods = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    total = sum(s for _, s in sorted_moods)
    
    print(f"\n--- {name} ---")
    for mood, score in sorted_moods:
        pct = (score / total) * 100 if total > 0 else 0
        print(f"{mood}: {pct:.1f}% ({score:.3f})")

# Typical daytime photo (bright, warmish, average edges)
eval_image("Typical Bright Photo", 0.6, 0.6, 0.4, 0.3, 0.4, 0.4, 0.3, 0.3)

# Typical indoor photo (medium bright, yellowish, low edges)
eval_image("Indoor Normal", 0.4, 0.7, 0.3, 0.2, 0.3, 0.5, 0.3, 0.2)

# Very active photo (sharp edges, high contrast, colorful)
eval_image("Active Action", 0.5, 0.5, 0.6, 0.7, 0.6, 0.33, 0.33, 0.33)

# Dark photo (low brightness, cool colors)
eval_image("Dark Cool", 0.2, 0.3, 0.2, 0.2, 0.2, 0.2, 0.3, 0.5)

# Very green photo (outdoor park)
eval_image("Outdoor Green", 0.6, 0.5, 0.5, 0.4, 0.4, 0.2, 0.6, 0.2)

# Very red photo
eval_image("Indoor Red", 0.5, 0.8, 0.5, 0.3, 0.5, 0.6, 0.2, 0.2)
