"""Baryonic acoustic oscillations detector."""
import ast
import statistics
from typing import Dict, List


def get_node_types(source: str) -> List[int]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return [0]
    return [type(node).__name__ for node in ast.walk(tree)]


def two_point_correlation(node_type_sequence: List[str], max_s: int = 32):
    n = len(node_type_sequence)
    if n < 2:
        return []
    xi = []
    type_set = list(set(node_type_sequence))
    counts = {t: node_type_sequence.count(t) for t in type_set}
    prob = sum(counts.values()) / (n * len(type_set)) if type_set else 0.0

    for s in range(1, min(max_s, n)):
        pairs = 0
        matches = 0
        for i in range(n - s):
            pairs += 1
            if node_type_sequence[i] == node_type_sequence[i + s]:
                matches += 1
        if pairs and prob:
            val = (matches / pairs - prob ** 2) / (prob ** 2)
        else:
            val = 0.0
        xi.append(val)
    return xi


def detect_bao(modules: List[str], files: Dict[str, str], expected_peak: float = 12.0):
    all_types = []
    for m in modules:
        all_types.extend(get_node_types(files.get(m, "")))

    xi = two_point_correlation(all_types)
    if not xi:
        return {"xi": [], "measured_peak": 0.0, "expected_peak": expected_peak, "deviation_sigma": 0.0}

    # Find peak
    peak_idx = xi.index(max(xi)) if xi else 0
    measured = peak_idx + 1
    deviation = abs(measured - expected_peak) / (expected_peak * 0.1 + 1e-6)

    return {
        "xi": [round(v, 3) for v in xi[:16]],
        "measured_peak": float(measured),
        "expected_peak": expected_peak,
        "deviation_sigma": round(deviation, 2),
    }
