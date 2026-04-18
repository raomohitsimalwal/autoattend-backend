import numpy as np
from typing import Optional, Tuple

THRESHOLD = 0.55


def euclidean(a: list, b: list) -> float:
    return float(np.linalg.norm(
        np.array(a, dtype=np.float64) - np.array(b, dtype=np.float64)
    ))


def find_match(query: list, students: list) -> Tuple[Optional[dict], float]:
    best: Optional[dict] = None
    best_dist = float("inf")
    for s in students:
        desc = s.get("face_descriptor")
        if not desc or len(desc) != 128:
            continue
        d = euclidean(query, desc)
        if d < best_dist:
            best_dist, best = d, s
    if best and best_dist < THRESHOLD:
        return best, best_dist
    return None, best_dist
