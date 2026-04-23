"""Event horizon / Schwarzschild radius calculator."""
from typing import Dict, List


def compute_event_horizon(
    module: str,
    graph: Dict[str, List[str]],
    visible_mass: Dict[str, int],
):
    rev = {m: [] for m in graph}
    for src, dsts in graph.items():
        for d in dsts:
            if d in rev:
                rev[d].append(src)

    external_refs = len(rev.get(module, []))
    exports = len(graph.get(module, []))
    rs = external_refs / (exports + 1e-6)
    safe = rs < 1.0

    return {
        "module": module,
        "schwarzschild_radius": round(rs, 3),
        "safe": safe,
        "external_refs": external_refs,
        "exports": exports,
    }
